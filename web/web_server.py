import hmac
import json
import secrets
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional
from urllib.parse import urlparse

from core.config import AppConfig
from core.engine import DpiEngine

MAX_BODY_BYTES = 4096

HTML_DASHBOARD_TEMPLATE = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>(Spectre)DPI — Uzaktan Kontrol</title>
<style>
  :root { --bg: #0b111a; --card: #131c28; --border: #233044; --text: #f1f5f9; --muted: #94a3b8; --accent: #38bdf8; --green: #10b981; --amber: #f59e0b; }
  * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
  body { margin: 0; background: var(--bg); color: var(--text); display: flex; justify-content: center; padding: 24px 16px; }
  .wrap { width: 100%; max-width: 480px; }
  .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
  .brand { font-size: 14px; font-weight: 700; letter-spacing: 0.4px; }
  .badge { background: var(--card); border: 1px solid var(--border); padding: 4px 10px; border-radius: 12px; font-size: 12px; color: var(--muted); }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 26px 20px; text-align: center; margin-bottom: 14px; }
  .power-btn { width: 152px; height: 152px; border-radius: 50%; border: 3px solid #475569; background: #1e293b; color: var(--text); font-size: 15px; font-weight: 700; cursor: pointer; transition: all 0.25s ease; display: inline-flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; }
  .power-btn:hover { transform: scale(1.04); }
  .power-btn.connected { border-color: var(--green); background: #064e3b; box-shadow: 0 0 28px rgba(16,185,129,0.45); }
  .power-btn.paused { border-color: var(--amber); background: #78350f; box-shadow: 0 0 24px rgba(245,158,11,0.4); }
  .icon { font-size: 32px; line-height: 1; }
  h2 { margin: 16px 0 4px; font-size: 20px; }
  p.sub { margin: 0; color: var(--muted); font-size: 13px; }
  .row { display: flex; gap: 8px; justify-content: center; margin-top: 18px; flex-wrap: wrap; }
  button.sec { background: #1e293b; color: var(--text); border: 1px solid var(--border); padding: 9px 14px; border-radius: 10px; cursor: pointer; font-size: 13px; }
  button.sec:hover { border-color: var(--accent); }
  .logs { background: #080d14; border: 1px solid var(--border); border-radius: 12px; padding: 12px; height: 160px; overflow-y: auto; text-align: left; font-family: Consolas, monospace; font-size: 11.5px; color: #cbd5e1; white-space: pre-wrap; }
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <span class="brand">(Spectre)DPI</span>
    <span class="badge" id="coreVer">Web Panel</span>
  </div>
  <div class="card">
    <button class="power-btn" id="powerBtn" onclick="togglePower()">
      <span class="icon">⏻</span>
      <span id="powerLabel">ÇALIŞTIR</span>
    </button>
    <h2 id="statusTitle">Yükleniyor...</h2>
    <p class="sub" id="statusDetail">—</p>
    <div class="row" id="pauseRow" style="display:none;">
      <button class="sec" onclick="pauseDpi(5)">5 Dk Duraklat</button>
      <button class="sec" onclick="pauseDpi(15)">15 Dk Duraklat</button>
      <button class="sec" onclick="pauseDpi(60)">1 Saat Duraklat</button>
    </div>
    <div class="row" id="resumeRow" style="display:none;">
      <button class="sec" style="border-color:var(--accent);" onclick="apiPost('/api/connect')">Şimdi Çalıştır</button>
    </div>
  </div>
  <div class="card" style="padding:14px; text-align:left;">
    <div style="font-size:12px; color:var(--muted); margin-bottom:6px;">Aktif Profil: <strong id="presetName" style="color:var(--text);">—</strong></div>
    <div class="logs" id="logBox"></div>
  </div>
</div>
<script>
const API_TOKEN = "__SPECTRE_TOKEN__";
let currentState = 'disconnected';
async function apiPost(url, body = {}) {
  await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Spectre-Token': API_TOKEN },
    body: JSON.stringify(body)
  });
  refresh();
}
function togglePower() {
  apiPost(currentState === 'connected' ? '/api/stop' : '/api/connect');
}
function pauseDpi(mins) {
  apiPost('/api/pause', { minutes: mins });
}
function fmtSec(s) {
  const h = String(Math.floor(s / 3600)).padStart(2, '0');
  const m = String(Math.floor((s % 3600) / 60)).padStart(2, '0');
  const sec = String(s % 60).padStart(2, '0');
  return `${h}:${m}:${sec}`;
}
async function refresh() {
  try {
    const res = await fetch('/api/status', { headers: { 'X-Spectre-Token': API_TOKEN } });
    const d = await res.json();
    currentState = d.state;
    const btn = document.getElementById('powerBtn');
    btn.className = 'power-btn ' + (d.state !== 'disconnected' ? d.state : '');
    document.getElementById('coreVer').textContent = d.core_version || '—';
    document.getElementById('presetName').textContent = d.preset;
    document.getElementById('pauseRow').style.display = d.state === 'connected' ? 'flex' : 'none';
    document.getElementById('resumeRow').style.display = d.state === 'paused' ? 'flex' : 'none';
    if (d.state === 'connected') {
      document.getElementById('powerLabel').textContent = 'DURDUR';
      document.getElementById('statusTitle').textContent = 'Çalışıyor';
      document.getElementById('statusDetail').textContent = 'DPI paket filtreleme aktif.';
    } else if (d.state === 'paused') {
      document.getElementById('powerLabel').textContent = 'DURAKLATILDI';
      document.getElementById('statusTitle').textContent = 'Geçici Duraklatıldı';
      document.getElementById('statusDetail').textContent = d.remaining_seconds > 0
        ? 'Kalan süre: ' + fmtSec(d.remaining_seconds)
        : 'Manuel açılana kadar duraklatıldı.';
    } else {
      document.getElementById('powerLabel').textContent = 'ÇALIŞTIR';
      document.getElementById('statusTitle').textContent = 'DPI Kapalı';
      document.getElementById('statusDetail').textContent = 'DPI paket filtreleme şu an kapalı.';
    }
    const lb = document.getElementById('logBox');
    lb.textContent = (d.logs || []).join('\\n');
    lb.scrollTop = lb.scrollHeight;
  } catch (e) {}
}
refresh();
setInterval(refresh, 1000);
</script>
</body>
</html>
"""


class _ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


class WebControlServer:
    def __init__(self, engine: DpiEngine, config: AppConfig) -> None:
        self.engine = engine
        self.config = config
        self._server: Optional[_ReusableThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None
        self._session_token: str = secrets.token_hex(24)
        self.is_running: bool = False
        self.bound_url: str = ""

    def start(self, port: int, allow_lan: bool) -> tuple[bool, str]:
        self.stop()
        host = "0.0.0.0" if allow_lan else "127.0.0.1"
        engine = self.engine
        config = self.config
        session_token = self._session_token
        html_bytes = HTML_DASHBOARD_TEMPLATE.replace("__SPECTRE_TOKEN__", session_token).encode("utf-8")

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                pass

            def _send_security_headers(self) -> None:
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("X-Frame-Options", "DENY")
                self.send_header("Cache-Control", "no-store")

            def _is_authorized(self) -> bool:
                provided = self.headers.get("X-Spectre-Token", "")
                return bool(provided) and hmac.compare_digest(provided, session_token)

            def _send_json(self, payload: dict, status: int = 200) -> None:
                raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self._send_security_headers()
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                path = urlparse(self.path).path
                if path == "/":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(html_bytes)))
                    self._send_security_headers()
                    self.end_headers()
                    self.wfile.write(html_bytes)
                elif path == "/api/status":
                    if not self._is_authorized():
                        self._send_json({"error": "Unauthorized"}, 403)
                        return
                    self._send_json({
                        "state": engine.state.value,
                        "remaining_seconds": engine.remaining_pause_seconds,
                        "core_version": config.installed_core_version,
                        "preset": config.selected_preset_name,
                        "logs": engine.get_recent_logs(60),
                    })
                else:
                    self._send_json({"error": "Not found"}, 404)

            def do_POST(self):
                if not self._is_authorized():
                    self._send_json({"error": "Forbidden"}, 403)
                    return

                path = urlparse(self.path).path
                try:
                    length = int(self.headers.get("Content-Length", 0))
                except ValueError:
                    self._send_json({"error": "Invalid Content-Length"}, 400)
                    return

                if length < 0 or length > MAX_BODY_BYTES:
                    self._send_json({"error": "Payload too large"}, 413)
                    return

                body = {}
                if length > 0:
                    try:
                        body = json.loads(self.rfile.read(length).decode("utf-8"))
                        if not isinstance(body, dict):
                            body = {}
                    except Exception:
                        self._send_json({"error": "Invalid JSON"}, 400)
                        return

                if path == "/api/connect":
                    ok, msg = engine.start(config)
                    self._send_json({"ok": ok, "message": msg}, 200 if ok else 400)
                elif path == "/api/stop":
                    engine.stop()
                    self._send_json({"ok": True})
                elif path == "/api/pause":
                    try:
                        mins = int(body.get("minutes", 0))
                    except (TypeError, ValueError):
                        mins = 0
                    mins = max(0, min(mins, 1440))
                    engine.pause(mins if mins > 0 else None)
                    self._send_json({"ok": True})
                else:
                    self._send_json({"error": "Not found"}, 404)

        try:
            self._server = _ReusableThreadingHTTPServer((host, port), Handler)
            self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
            self._thread.start()
            self.is_running = True
            display_host = get_local_ip() if allow_lan else "localhost"
            self.bound_url = f"http://{display_host}:{port}"
            return True, self.bound_url
        except Exception as exc:
            self.is_running = False
            self.bound_url = ""
            return False, f"Port {port} açılamadı: {exc}"

    def stop(self) -> None:
        if self._server:
            try:
                self._server.shutdown()
                self._server.server_close()
            except Exception:
                pass
            self._server = None
        self.is_running = False
        self.bound_url = ""