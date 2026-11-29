import os
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

from core.config import get_executable_path, is_compiled_app

TASK_NAME = "SpectreDPI_AutoStart"


def _run_schtasks(args: list[str]) -> int:
    creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    try:
        res = subprocess.run(
            ["schtasks.exe", *args],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
            timeout=10,
        )
        return res.returncode
    except Exception:
        return -1


def _resolve_launch_parts() -> tuple[str, str, str]:
    """(komut_exe, argumanlar, calisma_dizini) üçlüsünü döndürür."""
    if is_compiled_app():
        exe_path = get_executable_path()
        return str(exe_path), "--minimized", str(exe_path.parent)

    py_exe = get_executable_path()
    pyw_exe = py_exe.with_name("pythonw.exe")
    runner = pyw_exe if pyw_exe.exists() else py_exe
    main_script = (Path(__file__).resolve().parent.parent / "main.py").resolve()
    return str(runner), f'"{main_script}" --minimized', str(main_script.parent)


def _current_user_sid() -> str:
    """Microsoft hesabı veya alan adı uyuşmazlığını önlemek için mevcut kullanıcının SID değerini alır."""
    creation_flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    try:
        out = subprocess.check_output(
            ["whoami.exe", "/user", "/fo", "csv", "/nh"],
            text=True,
            creationflags=creation_flags,
            timeout=5,
        ).strip()
        parts = [p.strip().strip('"') for p in out.split(",")]
        if len(parts) >= 2 and parts[1].startswith("S-1-"):
            return parts[1]
    except Exception:
        pass

    domain = os.environ.get("USERDOMAIN", "").strip()
    user = os.environ.get("USERNAME", "").strip()
    return f"{domain}\\{user}" if (domain and user) else user


def _build_task_xml(command: str, arguments: str, work_dir: str) -> str:
    user_sid = _current_user_sid()
    principal_user = f"      <UserId>{escape(user_sid)}</UserId>\n" if user_sid else ""
    safe_cmd = f'"{command}"' if " " in command else command
    return (
        '<?xml version="1.0" encoding="UTF-16"?>\n'
        '<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">\n'
        "  <RegistrationInfo>\n"
        "    <Description>SpectreDPI silent logon startup task</Description>\n"
        "  </RegistrationInfo>\n"
        "  <Triggers>\n"
        "    <LogonTrigger>\n"
        "      <Enabled>true</Enabled>\n"
        "      <Delay>PT8S</Delay>\n"
        "    </LogonTrigger>\n"
        "  </Triggers>\n"
        "  <Principals>\n"
        '    <Principal id="Author">\n'
        f"{principal_user}"
        "      <LogonType>InteractiveToken</LogonType>\n"
        "      <RunLevel>HighestAvailable</RunLevel>\n"
        "    </Principal>\n"
        "  </Principals>\n"
        "  <Settings>\n"
        "    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>\n"
        "    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>\n"
        "    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>\n"
        "    <AllowHardTerminate>false</AllowHardTerminate>\n"
        "    <StartWhenAvailable>true</StartWhenAvailable>\n"
        "    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>\n"
        "    <AllowStartOnDemand>true</AllowStartOnDemand>\n"
        "    <Enabled>true</Enabled>\n"
        "    <Hidden>false</Hidden>\n"
        "    <RunOnlyIfIdle>false</RunOnlyIfIdle>\n"
        "    <WakeToRun>false</WakeToRun>\n"
        "    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>\n"
        "    <Priority>7</Priority>\n"
        "  </Settings>\n"
        '  <Actions Context="Author">\n'
        "    <Exec>\n"
        f"      <Command>{escape(safe_cmd)}</Command>\n"
        f"      <Arguments>{escape(arguments)}</Arguments>\n"
        f"      <WorkingDirectory>{escape(work_dir)}</WorkingDirectory>\n"
        "    </Exec>\n"
        "  </Actions>\n"
        "</Task>\n"
    )


def is_startup_enabled() -> bool:
    return _run_schtasks(["/Query", "/TN", TASK_NAME]) == 0


def set_startup(enable: bool) -> bool:
    if not enable:
        _run_schtasks(["/Delete", "/TN", TASK_NAME, "/F"])
        return False

    command, arguments, work_dir = _resolve_launch_parts()
    xml_content = _build_task_xml(command, arguments, work_dir)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xml", mode="wb") as tf:
            tmp_path = tf.name
            tf.write(xml_content.encode("utf-16"))
        return _run_schtasks(["/Create", "/TN", TASK_NAME, "/XML", tmp_path, "/F"]) == 0
    except Exception:
        return False
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


def sync_startup_path() -> None:
    """Otomatik başlatma açıksa ve uygulama taşındıysa veya eski şemadaysa görevi günceller."""
    if is_startup_enabled():
        set_startup(True)