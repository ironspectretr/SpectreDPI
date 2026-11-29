import ctypes
import sys

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QBrush, QColor, QCursor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from core.config import get_resource_dir
from core.engine import EngineState


def _is_windows_shell_tray_ready() -> bool:
    """Windows görev çubuğu (Explorer) gerçekten hazır olmadan tepsi simgesinin kaybolmasını önler."""
    if sys.platform != "win32":
        return True
    try:
        return bool(ctypes.windll.user32.FindWindowW("Shell_TrayWnd", None))
    except Exception:
        return True


class TrayController(QObject):
    show_requested = Signal()
    connect_requested = Signal()
    pause_5_requested = Signal()
    pause_15_requested = Signal()
    disconnect_requested = Signal()
    exit_requested = Signal()

    def __init__(self, language: str = "tr", theme: str = "dark", parent=None) -> None:
        super().__init__(parent)
        self._lang = language if language in ("tr", "en") else "tr"
        self._theme = theme if theme in ("dark", "light") else "dark"
        self._state = EngineState.DISCONNECTED
        self._retry_count = 0
        self._hidden_explicitly = False

        self._tray = QSystemTrayIcon(self)
        self._tray.setIcon(self._load_state_icon(EngineState.DISCONNECTED))

        # Tek tık menüsü ile çift tıklama çakışmasını önleyen kısa zamanlayıcı
        self._click_timer = QTimer(self)
        self._click_timer.setSingleShot(True)
        self._click_timer.setInterval(220)
        self._click_timer.timeout.connect(self._popup_menu)

        self._menu = QMenu()

        self._act_show = QAction("", self._menu)
        self._act_show.triggered.connect(self.show_requested.emit)

        self._act_connect = QAction("", self._menu)
        self._act_connect.triggered.connect(self.connect_requested.emit)

        self._act_pause_5 = QAction("", self._menu)
        self._act_pause_5.triggered.connect(self.pause_5_requested.emit)

        self._act_pause_15 = QAction("", self._menu)
        self._act_pause_15.triggered.connect(self.pause_15_requested.emit)

        self._act_stop = QAction("", self._menu)
        self._act_stop.triggered.connect(self.disconnect_requested.emit)

        self._act_exit = QAction("", self._menu)
        self._act_exit.triggered.connect(self.exit_requested.emit)

        self._menu.addAction(self._act_show)
        self._menu.addSeparator()
        self._menu.addAction(self._act_connect)
        self._menu.addAction(self._act_pause_5)
        self._menu.addAction(self._act_pause_15)
        self._menu.addAction(self._act_stop)
        self._menu.addSeparator()
        self._menu.addAction(self._act_exit)

        self._tray.setContextMenu(self._menu)
        self._tray.activated.connect(self._on_activated)
        self.set_theme(self._theme)
        self.set_language(self._lang)

        # Olay döngüsü başladıktan sonra Explorer hazır olunca simgeyi göster
        self._ensure_timer = QTimer(self)
        self._ensure_timer.setInterval(1500)
        self._ensure_timer.timeout.connect(self._ensure_tray_visible)
        QTimer.singleShot(0, self._ensure_tray_visible)

        # Windows başlangıcında Explorer ilk kaydı yutarsa simgeyi güvenle yenile
        if "--minimized" in sys.argv:
            QTimer.singleShot(5000, self._reassert_tray_icon)

    def _ensure_tray_visible(self) -> None:
        if self._hidden_explicitly:
            self._ensure_timer.stop()
            return

        if _is_windows_shell_tray_ready() and QSystemTrayIcon.isSystemTrayAvailable():
            self._tray.setIcon(self._load_state_icon(self._state))
            if not self._tray.isVisible():
                self._tray.show()
            if self._tray.isVisible():
                self._ensure_timer.stop()
                return

        self._retry_count += 1
        if self._retry_count < 60 and not self._ensure_timer.isActive():
            self._ensure_timer.start()
        elif self._retry_count >= 60:
            self._ensure_timer.stop()

    def _reassert_tray_icon(self) -> None:
        if self._hidden_explicitly or not _is_windows_shell_tray_ready():
            return
        self._tray.hide()
        self._tray.setIcon(self._load_state_icon(self._state))
        self._tray.show()

    def _popup_menu(self) -> None:
        self._menu.popup(QCursor.pos())

    def set_theme(self, theme: str) -> None:
        self._theme = theme if theme in ("dark", "light") else "dark"
        if self._theme == "light":
            self._menu.setStyleSheet("""
                QMenu {
                    background-color: #F8FAFC;
                    color: #0F172A;
                    border: 1px solid rgba(2, 132, 199, 0.30);
                    border-radius: 10px;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 7px 20px;
                    border-radius: 6px;
                    font-family: 'Segoe UI';
                    font-size: 12.5px;
                }
                QMenu::item:selected {
                    background-color: rgba(14, 165, 233, 0.16);
                    color: #0369A1;
                }
                QMenu::separator {
                    height: 1px;
                    background: rgba(15, 23, 42, 0.08);
                    margin: 4px 10px;
                }
            """)
        else:
            self._menu.setStyleSheet("""
                QMenu {
                    background-color: #111827;
                    color: #F1F5F9;
                    border: 1px solid rgba(56, 189, 248, 0.28);
                    border-radius: 10px;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 7px 20px;
                    border-radius: 6px;
                    font-family: 'Segoe UI';
                    font-size: 12.5px;
                }
                QMenu::item:selected {
                    background-color: rgba(56, 189, 248, 0.18);
                    color: #FFFFFF;
                }
                QMenu::separator {
                    height: 1px;
                    background: rgba(255, 255, 255, 0.08);
                    margin: 4px 10px;
                }
            """)

    def set_language(self, language: str) -> None:
        self._lang = language if language in ("tr", "en") else "tr"
        if self._lang == "en":
            self._act_show.setText("Open SpectreDPI")
            self._act_connect.setText("Run")
            self._act_pause_5.setText("Pause for 5 Minutes")
            self._act_pause_15.setText("Pause for 15 Minutes")
            self._act_stop.setText("Stop")
            self._act_exit.setText("Exit Completely")
        else:
            self._act_show.setText("SpectreDPI'ı Aç")
            self._act_connect.setText("Çalıştır")
            self._act_pause_5.setText("5 Dakika Duraklat")
            self._act_pause_15.setText("15 Dakika Duraklat")
            self._act_stop.setText("Durdur")
            self._act_exit.setText("Tamamen Çıkış Yap")
        self._refresh_tooltip()

    def _refresh_tooltip(self) -> None:
        if self._lang == "en":
            tips = {
                EngineState.CONNECTED: "SpectreDPI — Running",
                EngineState.PAUSED: "SpectreDPI — Paused",
                EngineState.DISCONNECTED: "SpectreDPI — Stopped",
            }
        else:
            tips = {
                EngineState.CONNECTED: "SpectreDPI — Çalışıyor",
                EngineState.PAUSED: "SpectreDPI — Geçici Duraklatıldı",
                EngineState.DISCONNECTED: "SpectreDPI — Kapalı",
            }
        self._tray.setToolTip(tips.get(self._state, "SpectreDPI"))

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._click_timer.stop()
            self._menu.close()
            self.show_requested.emit()
        elif reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._click_timer.start()

    @classmethod
    def _load_state_icon(cls, state: EngineState) -> QIcon:
        assets_dir = get_resource_dir() / "assets"
        file_map = {
            EngineState.CONNECTED: ("WorkingLogoTray.png", QColor("#10B981")),
            EngineState.PAUSED: ("WaitLogoTray.png", QColor("#F59E0B")),
            EngineState.DISCONNECTED: ("DisableLogoTray.png", QColor("#64748B")),
        }
        filename, fallback_color = file_map.get(state, ("DisableLogoTray.png", QColor("#64748B")))
        icon_path = assets_dir / filename
        if icon_path.exists():
            pm = QPixmap(str(icon_path))
            if not pm.isNull():
                return QIcon(pm)
        return cls._build_fallback_icon(fallback_color)

    @staticmethod
    def _build_fallback_icon(dot_color: QColor) -> QIcon:
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(QColor("#090E18")))
        painter.setPen(QPen(dot_color, 2.5))
        painter.drawEllipse(3, 3, 26, 26)
        painter.setBrush(QBrush(dot_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(10, 10, 12, 12)
        painter.end()
        return QIcon(pixmap)

    def update_state(self, state: EngineState) -> None:
        self._state = state
        self._tray.setIcon(self._load_state_icon(state))
        self._refresh_tooltip()

    def notify_minimized(self) -> None:
        msg = (
            "SpectreDPI was minimized to the system tray. Right-click the tray icon to exit."
            if self._lang == "en"
            else "SpectreDPI sistem tepsisine küçültüldü. Tamamen kapatmak için simgeye sağ tıklayın."
        )
        self._tray.showMessage(
            "SpectreDPI",
            msg,
            QSystemTrayIcon.MessageIcon.Information,
            2200,
        )

    def hide(self) -> None:
        self._hidden_explicitly = True
        self._ensure_timer.stop()
        self._click_timer.stop()
        self._tray.hide()