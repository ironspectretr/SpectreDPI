import ctypes
import sys

from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

from core.config import AppConfig
from core.engine import DpiEngine
from core.startup_manager import sync_startup_path
from ui.main_window import GlassStyle, MainWindow
from ui.tray import TrayController
from web.web_server import WebControlServer

INSTANCE_SERVER_NAME = "SpectreDPI_SingleInstance_Socket_v2"


def notify_running_instance() -> bool:
    """Çalışan bir SpectreDPI örneği varsa penceresini açtırır ve OK onayı almadan kapanmaz."""
    socket = QLocalSocket()
    socket.connectToServer(INSTANCE_SERVER_NAME)
    if not socket.waitForConnected(350):
        return False
    socket.write(b"SHOW")
    socket.flush()
    socket.waitForBytesWritten(300)
    if socket.waitForReadyRead(600):
        reply = bytes(socket.readAll())
        socket.disconnectFromServer()
        return b"OK" in reply
    socket.disconnectFromServer()
    return False


def main() -> int:
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SpectreDPI.Client.App")

    start_minimized = "--minimized" in sys.argv
    config = AppConfig.load()

    app = QApplication(sys.argv)
    app.setStyle(GlassStyle(is_dark=(config.theme != "light")))
    app.setQuitOnLastWindowClosed(False)

    if notify_running_instance():
        return 0

    if not start_minimized:
        sync_startup_path()

    QLocalServer.removeServer(INSTANCE_SERVER_NAME)
    instance_server = QLocalServer()
    instance_server.listen(INSTANCE_SERVER_NAME)

    engine = DpiEngine()
    web_server = WebControlServer(engine, config)

    if config.web_enabled:
        web_server.start(config.web_port, config.web_allow_lan)

    window = MainWindow(config, engine, web_server)
    app.commitDataRequest.connect(lambda _mgr: window.explicit_exit())
    tray = TrayController(config.language, config.theme, window)
    window.tray_controller = tray

    window.language_changed.connect(tray.set_language)
    window.theme_changed.connect(tray.set_theme)

    window._bridge.state_changed.connect(tray.update_state)

    tray.show_requested.connect(window.restore_from_tray)
    tray.connect_requested.connect(window._start_engine_from_ui)
    tray.pause_5_requested.connect(lambda: engine.pause(5))
    tray.pause_15_requested.connect(lambda: engine.pause(15))
    tray.disconnect_requested.connect(engine.stop)
    tray.exit_requested.connect(window.explicit_exit)

    def on_second_instance() -> None:
        conn = instance_server.nextPendingConnection()
        if conn:
            conn.waitForReadyRead(150)
            conn.readAll()
            conn.write(b"OK")
            conn.flush()
            conn.waitForBytesWritten(200)
            conn.close()
        window.restore_from_tray()

    instance_server.newConnection.connect(on_second_instance)

    if not start_minimized:
        window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())