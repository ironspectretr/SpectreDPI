import ctypes
import json
import locale
import os
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


def get_executable_path() -> Path:
    """Nuitka standalone modunda sys.executable yerine çalışan gerçek .exe yolunu Windows'tan alır."""
    if sys.platform == "win32":
        try:
            buf = ctypes.create_unicode_buffer(32768)
            length = ctypes.windll.kernel32.GetModuleFileNameW(None, buf, len(buf))
            if length > 0:
                return Path(buf.value).resolve()
        except Exception:
            pass
    return Path(sys.executable).resolve()


def is_compiled_app() -> bool:
    """Nuitka (--standalone / --onefile) veya PyInstaller derlemesini güvenilir biçimde algılar."""
    if getattr(sys, "frozen", False) or "__compiled__" in globals():
        return True
    exe_name = get_executable_path().name.lower()
    return exe_name not in ("python.exe", "pythonw.exe", "python3.exe")


def detect_windows_language() -> str:
    """Windows sistem arayüz dilini otomatik algılar ('tr' veya 'en')."""
    try:
        if sys.platform == "win32":
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            if (lang_id & 0xFF) == 0x1F:
                return "tr"
            return "en"
    except Exception:
        pass

    try:
        loc = (locale.getlocale()[0] or "").lower()
        if loc.startswith("tr"):
            return "tr"
    except Exception:
        pass
    return "en"


def get_app_dir() -> Path:
    """Tüm ayarların ve çekirdek dosyaların tutulduğu %LOCALAPPDATA%\\(Spectre)DPI dizinini döndürür."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        base = Path(local_app_data)
    else:
        base = Path.home() / "AppData" / "Local"
    app_dir = base / "(Spectre)DPI"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_resource_dir() -> Path:
    """Standalone/onefile içine gömülen assets/ klasörünü veya proje kökünü döndürür."""
    if is_compiled_app():
        exe_dir = get_executable_path().parent
        if (exe_dir / "assets").is_dir():
            return exe_dir
    return Path(__file__).resolve().parent.parent


def _migrate_legacy_local_files(target_dir: Path) -> None:
    """Önceki sürümde proje/exe yanında oluşan data ve bin klasörlerini AppData'ya taşır."""
    if is_compiled_app():
        legacy_root = get_executable_path().parent
    else:
        legacy_root = Path(__file__).resolve().parent.parent

    if legacy_root.resolve() == target_dir.resolve():
        return

    legacy_cfg = legacy_root / "data" / "config.json"
    new_cfg = target_dir / "config.json"
    if legacy_cfg.exists() and not new_cfg.exists():
        try:
            shutil.copy2(legacy_cfg, new_cfg)
        except Exception:
            pass

    legacy_bl = legacy_root / "data" / "blacklist.txt"
    new_bl = target_dir / "blacklist.txt"
    if legacy_bl.exists() and not new_bl.exists():
        try:
            shutil.copy2(legacy_bl, new_bl)
        except Exception:
            pass

    legacy_bin = legacy_root / "bin"
    new_bin = target_dir / "bin"
    if legacy_bin.is_dir() and not new_bin.exists():
        try:
            shutil.copytree(legacy_bin, new_bin)
        except Exception:
            pass


@dataclass
class AppConfig:
    language: str = ""
    theme: str = "dark"  # "dark" veya "light"
    core_directory: str = ""
    installed_core_version: str = ""
    github_repo: str = "cagritaskn/GoodbyeDPI-Turkey"
    selected_preset_name: str = "Standart Mod (-5 + TTL 5)"
    custom_arguments: str = (
        "-5 --set-ttl 5 --dns-addr 77.88.8.8 --dns-port 1253 "
        "--dnsv6-addr 2a02:6b8::feed:0ff --dnsv6-port 1253"
    )
    filter_mode: str = "all"  # "all" veya "blacklist"
    blacklist_file_path: str = ""
    auto_connect_on_launch: bool = False
    last_dpi_active: bool = False
    minimize_to_tray_on_close: bool = True

    # Tarayıcı Uzaktan Erişim Ayarları
    web_enabled: bool = False
    web_port: int = 8080
    web_allow_lan: bool = False

    def __post_init__(self) -> None:
        base = get_app_dir()
        if self.language not in ("tr", "en"):
            self.language = detect_windows_language()
        if self.theme not in ("dark", "light"):
            self.theme = "dark"
        if not self.core_directory:
            self.core_directory = str(base / "bin")

        # Eski sürümden kalan ...\data\blacklist.txt yolunu AppData'ya yönlendir
        if not self.blacklist_file_path or Path(self.blacklist_file_path).parent.name.lower() == "data":
            self.blacklist_file_path = str(base / "blacklist.txt")

        if not (1024 <= int(self.web_port) <= 65535):
            self.web_port = 8080

    @classmethod
    def config_path(cls) -> Path:
        return get_app_dir() / "config.json"

    @classmethod
    def load(cls) -> "AppConfig":
        app_dir = get_app_dir()
        _migrate_legacy_local_files(app_dir)
        path = cls.config_path()

        if not path.exists():
            cfg = cls()
            cfg.ensure_default_blacklist()
            cfg.save()
            return cfg

        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            valid_keys = cls.__dataclass_fields__.keys()
            filtered = {k: v for k, v in raw.items() if k in valid_keys}
            old_bl_path = filtered.get("blacklist_file_path")
            cfg = cls(**filtered)
            cfg.ensure_default_blacklist()
            if old_bl_path != cfg.blacklist_file_path:
                cfg.save()
            return cfg
        except Exception:
            cfg = cls()
            cfg.ensure_default_blacklist()
            return cfg

    def save(self) -> None:
        path = self.config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(asdict(self), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp_path, path)

    def ensure_default_blacklist(self) -> None:
        bl_path = Path(self.blacklist_file_path)
        bl_path.parent.mkdir(parents=True, exist_ok=True)
        if not bl_path.exists():
            default_domains = [
                "discord.com",
                "discord.gg",
                "discordapp.com",
                "discordapp.net",
                "discord.media",
                "roblox.com",
                "rbxcdn.com",
            ]
            bl_path.write_text("\n".join(default_domains) + "\n", encoding="utf-8")