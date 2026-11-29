import json
import os
import platform
import re
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlparse

MAX_ARCHIVE_BYTES = 50 * 1024 * 1024  # 50 MB güvenlik sınırı
_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def validate_core_directory(folder_path: str) -> tuple[bool, str]:
    if not folder_path or not os.path.isdir(folder_path):
        return False, "Klasör bulunamadı."

    is_64 = platform.machine().endswith("64")
    required = ["goodbyedpi.exe", "WinDivert.dll", "WinDivert64.sys" if is_64 else "WinDivert32.sys"]
    missing = [f for f in required if not os.path.isfile(os.path.join(folder_path, f))]

    if missing:
        return False, f"Eksik dosyalar: {', '.join(missing)}"
    return True, "Tüm çekirdek dosyalar doğrulandı."


def _normalize_repo_slug(repo_input: str) -> str:
    clean = repo_input.strip().rstrip("/")
    for prefix in ("https://github.com/", "http://github.com/"):
        if clean.lower().startswith(prefix):
            clean = clean[len(prefix):]
    parts = [p for p in clean.split("/") if p]
    if len(parts) < 2:
        return ""
    slug = f"{parts[0]}/{parts[1]}"
    return slug if _SLUG_RE.match(slug) else ""


def _is_trusted_github_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    return host == "github.com" or host.endswith(".github.com") or host.endswith(".githubusercontent.com")


def download_latest_from_github(
    repo_input: str,
    target_folder: str,
    on_status: Optional[Callable[[str], None]] = None,
) -> tuple[bool, str]:
    repo = _normalize_repo_slug(repo_input)
    if not repo:
        return False, "Geçersiz GitHub depo adresi (Örn: cagritaskn/GoodbyeDPI-Turkey)."

    tmp_zip_path: Optional[str] = None
    try:
        if on_status:
            on_status(f"GitHub API sorgulanıyor ({repo})...")

        api_url = f"https://api.github.com/repos/{repo}/releases/latest"
        req = urllib.request.Request(api_url, headers={"User-Agent": "SpectreDPI-Client/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read(2 * 1024 * 1024).decode("utf-8"))

        tag_name = str(data.get("tag_name", "unknown"))
        zip_url = None
        for asset in data.get("assets", []):
            name = asset.get("name", "")
            candidate_url = asset.get("browser_download_url", "")
            if name.lower().endswith(".zip") and _is_trusted_github_url(candidate_url):
                zip_url = candidate_url
                break

        if not zip_url:
            return False, "Release içinde doğrulanmış .zip arşivi bulunamadı."

        if on_status:
            on_status(f"Sürüm {tag_name} indiriliyor...")

        with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp_file:
            tmp_zip_path = tmp_file.name

        dl_req = urllib.request.Request(zip_url, headers={"User-Agent": "SpectreDPI-Client/1.0"})
        total_read = 0
        with urllib.request.urlopen(dl_req, timeout=60) as dl_resp, open(tmp_zip_path, "wb") as out_f:
            while True:
                chunk = dl_resp.read(65536)
                if not chunk:
                    break
                total_read += len(chunk)
                if total_read > MAX_ARCHIVE_BYTES:
                    return False, "Arşiv boyutu güvenlik sınırını (50 MB) aşıyor."
                out_f.write(chunk)

        if on_status:
            on_status("Çekirdek dosyalar ayıklanıyor...")

        target_dir = Path(target_folder).resolve()
        target_dir.mkdir(parents=True, exist_ok=True)
        is_64 = platform.machine().endswith("64")
        wanted = {"goodbyedpi.exe", "windivert.dll", "windivert64.sys", "windivert32.sys"}

        with zipfile.ZipFile(tmp_zip_path, "r") as zf:
            for member in zf.infolist():
                if member.is_dir() or member.file_size > MAX_ARCHIVE_BYTES:
                    continue
                fname = os.path.basename(member.filename)
                if fname.lower() not in wanted:
                    continue

                norm_path = member.filename.replace("\\", "/").lower()
                if "/x86/" in norm_path and is_64:
                    continue
                if "/x86_64/" in norm_path and not is_64:
                    continue

                dest = (target_dir / fname).resolve()
                if dest.parent != target_dir:
                    continue

                with zf.open(member) as src, open(dest, "wb") as dst:
                    dst.write(src.read())

        ok, msg = validate_core_directory(str(target_dir))
        if ok:
            return True, tag_name
        return False, f"Arşiv ayıklandı ancak doğrulama başarısız: {msg}"

    except Exception as exc:
        return False, f"İndirme hatası: {exc}"
    finally:
        if tmp_zip_path and os.path.exists(tmp_zip_path):
            try:
                os.remove(tmp_zip_path)
            except Exception:
                pass