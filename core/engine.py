import ctypes
import shlex
import subprocess
import sys
import threading
import time
from ctypes import wintypes
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Callable, List, Optional

from core.config import AppConfig


class EngineState(str, Enum):
    DISCONNECTED = "disconnected"
    CONNECTED = "connected"
    PAUSED = "paused"


class _JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_int64),
        ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", wintypes.DWORD),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", wintypes.DWORD),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", wintypes.DWORD),
        ("SchedulingClass", wintypes.DWORD),
    ]


class _IO_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_uint64),
        ("WriteOperationCount", ctypes.c_uint64),
        ("OtherOperationCount", ctypes.c_uint64),
        ("ReadTransferCount", ctypes.c_uint64),
        ("WriteTransferCount", ctypes.c_uint64),
        ("OtherTransferCount", ctypes.c_uint64),
    ]


class _JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", _JOBOBJECT_BASIC_LIMIT_INFORMATION),
        ("IoInfo", _IO_COUNTERS),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


def trim_process_memory() -> None:
    """Kullanılmayan bellek sayfalarını Windows'a iade ederek RAM kullanımını düşürür."""
    if sys.platform != "win32":
        return
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetCurrentProcess()
        kernel32.SetProcessWorkingSetSizeEx(handle, ctypes.c_size_t(-1), ctypes.c_size_t(-1), 0)
    except Exception:
        pass


def _create_kill_on_close_job() -> Optional[int]:
    """Alt süreci SpectreDPI görevi altına bağlayan Windows Job Object oluşturur."""
    if sys.platform != "win32":
        return None
    try:
        kernel32 = ctypes.windll.kernel32
        kernel32.CreateJobObjectW.restype = wintypes.HANDLE
        job = kernel32.CreateJobObjectW(None, None)
        if not job:
            return None

        info = _JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        ok = kernel32.SetInformationJobObject(
            job,
            9,  # JobObjectExtendedLimitInformation
            ctypes.byref(info),
            ctypes.sizeof(info),
        )
        if not ok:
            kernel32.CloseHandle(job)
            return None
        return int(job)
    except Exception:
        return None


def _assign_pid_to_job(job_handle: Optional[int], pid: int) -> None:
    if sys.platform != "win32" or not job_handle or not pid:
        return
    try:
        kernel32 = ctypes.windll.kernel32
        proc_handle = kernel32.OpenProcess(0x0101, False, pid)
        if proc_handle:
            kernel32.AssignProcessToJobObject(wintypes.HANDLE(job_handle), proc_handle)
            kernel32.CloseHandle(proc_handle)
    except Exception:
        pass


class DpiEngine:
    def __init__(self) -> None:
        self._process: Optional[subprocess.Popen] = None
        self._job_handle: Optional[int] = _create_kill_on_close_job()
        self._lock = threading.Lock()
        self._state = EngineState.DISCONNECTED
        self._resume_at_ts: float = 0.0
        self._last_config: Optional[AppConfig] = None
        self._stop_timer_event = threading.Event()
        self._logs: List[str] = []

        self.on_state_changed: Optional[Callable[[EngineState], None]] = None
        self.on_log: Optional[Callable[[str], None]] = None
        self.on_pause_tick: Optional[Callable[[int], None]] = None

    @property
    def state(self) -> EngineState:
        return self._state

    @property
    def remaining_pause_seconds(self) -> int:
        if self._state != EngineState.PAUSED or self._resume_at_ts <= 0:
            return 0
        rem = int(self._resume_at_ts - time.time())
        return max(0, rem)

    def get_recent_logs(self, limit: int = 80) -> List[str]:
        return self._logs[-limit:]

    def clear_logs(self) -> None:
        self._logs.clear()

    def _emit_log(self, message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{stamp}] {message}"
        self._logs.append(line)
        if len(self._logs) > 250:
            self._logs = self._logs[-250:]
        if self.on_log:
            self.on_log(line)

    def _set_state(self, new_state: EngineState) -> None:
        self._state = new_state
        if self.on_state_changed:
            self.on_state_changed(new_state)

    def start(self, config: Optional[AppConfig] = None) -> tuple[bool, str]:
        with self._lock:
            if config is not None:
                self._last_config = config
            cfg = self._last_config
            if cfg is None:
                return False, "Yapılandırma bulunamadı."

            self._stop_timer_event.set()
            self._resume_at_ts = 0.0

            if self._state == EngineState.CONNECTED and self._process and self._process.poll() is None:
                return True, "Zaten çalışıyor."

            exe_path = Path(cfg.core_directory) / "goodbyedpi.exe"
            if not exe_path.exists():
                msg = f"HATA: goodbyedpi.exe bulunamadı ({exe_path})"
                self._emit_log(msg)
                return False, msg

            try:
                args = shlex.split(cfg.custom_arguments.strip(), posix=False)
            except ValueError as exc:
                msg = f"Geçersiz komut satırı argümanı (eşleşmeyen tırnak): {exc}"
                self._emit_log(msg)
                return False, msg

            has_bl_arg = any(a.lower() == "--blacklist" for a in args)
            if cfg.filter_mode == "blacklist" and not has_bl_arg and Path(cfg.blacklist_file_path).exists():
                args.extend(["--blacklist", cfg.blacklist_file_path])

            self._cleanup_driver_only()

            cmd = [str(exe_path), *args]
            try:
                creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
                self._process = subprocess.Popen(
                    cmd,
                    cwd=cfg.core_directory,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    creationflags=creation_flags,
                )
                _assign_pid_to_job(self._job_handle, self._process.pid)
                threading.Thread(target=self._watch_process, args=(self._process,), daemon=True).start()
                self._set_state(EngineState.CONNECTED)
                if not cfg.last_dpi_active:
                    cfg.last_dpi_active = True
                    cfg.save()
                self._emit_log(f"Çalıştırıldı: goodbyedpi.exe {' '.join(args)}")
                return True, "Çalışıyor"
            except Exception as exc:
                msg = f"Başlatma hatası: {exc}"
                self._emit_log(msg)
                self._set_state(EngineState.DISCONNECTED)
                return False, msg

    def _watch_process(self, proc: subprocess.Popen) -> None:
        try:
            if proc.stdout:
                for raw_line in proc.stdout:
                    line = raw_line.strip()
                    if line:
                        self._emit_log(line)
        except Exception:
            pass
        finally:
            rc = proc.wait()
            with self._lock:
                if self._process is proc and self._state == EngineState.CONNECTED:
                    self._process = None
                    self._set_state(EngineState.DISCONNECTED)
                    self._emit_log(f"GoodbyeDPI süreci sonlandı (kod: {rc}).")

    def stop(self, persist_off: bool = True) -> None:
        with self._lock:
            self._stop_timer_event.set()
            self._resume_at_ts = 0.0
            self._terminate_process_and_driver()
            self._set_state(EngineState.DISCONNECTED)
            if persist_off and self._last_config and self._last_config.last_dpi_active:
                self._last_config.last_dpi_active = False
                self._last_config.save()
            self._emit_log("DPI ve WinDivert sürücüsü durduruldu.")

    def close(self) -> None:
        self.stop(persist_off=False)
        if sys.platform == "win32" and self._job_handle:
            try:
                ctypes.windll.kernel32.CloseHandle(wintypes.HANDLE(self._job_handle))
            except Exception:
                pass
            self._job_handle = None

    def pause(self, minutes: Optional[int]) -> None:
        with self._lock:
            self._stop_timer_event.set()
            self._terminate_process_and_driver()
            self._set_state(EngineState.PAUSED)

            if minutes and minutes > 0:
                self._resume_at_ts = time.time() + (minutes * 60)
                self._stop_timer_event = threading.Event()
                threading.Thread(
                    target=self._pause_countdown_worker,
                    args=(self._stop_timer_event,),
                    daemon=True,
                ).start()
                self._emit_log(f"DPI {minutes} dakika duraklatıldı.")
            else:
                self._resume_at_ts = 0.0
                self._emit_log("DPI manuel olarak açılana kadar duraklatıldı.")

    def _pause_countdown_worker(self, cancel_event: threading.Event) -> None:
        while not cancel_event.wait(1.0):
            rem = self.remaining_pause_seconds
            if rem <= 0:
                self._emit_log("Duraklatma süresi doldu, DPI yeniden başlatılıyor...")
                self.start()
                return
            if self.on_pause_tick:
                self.on_pause_tick(rem)

    def _terminate_process_and_driver(self) -> None:
        proc = self._process
        self._process = None
        if proc and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
        self._cleanup_driver_only()

    @staticmethod
    def _cleanup_driver_only() -> None:
        creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
        for cmd in (["sc.exe", "stop", "WinDivert"], ["sc.exe", "delete", "WinDivert"]):
            try:
                subprocess.run(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=creation_flags,
                    timeout=3,
                )
            except Exception:
                pass