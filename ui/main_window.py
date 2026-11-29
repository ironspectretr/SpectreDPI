import ctypes
import os
import sys
import webbrowser
from pathlib import Path
from typing import Optional

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QObject,
    QPoint,
    QPropertyAnimation,
    QRectF,
    Qt,
    QThread,
    QTimer,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import (
    QColor,
    QCursor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QProxyStyle,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from core.config import AppConfig, get_app_dir, get_executable_path, get_resource_dir, is_compiled_app
from core.engine import DpiEngine, EngineState, trim_process_memory
from core.release_manager import download_latest_from_github, validate_core_directory
from core.startup_manager import is_startup_enabled, set_startup
from web.web_server import WebControlServer

TEXTS = {
    "tr": {
        "core_label": "Çekirdek:",
        "not_installed": "Yüklü değil",
        "local_folder": "Lokal Klasör",
        "custom_preset": "Özel Profil",
        "admin_warn": "WinDivert sürücüsü için yönetici yetkisi gerekiyor.",
        "run_as_admin": "Yönetici Olarak Aç",
        "tab_home": "Genel",
        "tab_lists": "Listeler",
        "tab_core": "Çekirdek",
        "tab_settings": "Ayarlar",
        "btn_connect": "ÇALIŞTIR",
        "btn_disconnect": "DURDUR",
        "btn_paused": "DURAKLATILDI",
        "btn_not_installed": "YÜKLÜ DEĞİL",
        "st_off_title": "DPI Kapalı",
        "st_off_desc": "DPI paket filtreleme şu an kapalı.",
        "st_missing_title": "Çekirdek Yüklü Değil",
        "st_missing_desc": "Çalıştırmak için önce Çekirdek sekmesinden dosyaları indirin.",
        "st_on_title": "Çalışıyor",
        "st_on_desc": "DPI paket filtreleme aktif.",
        "st_pause_title": "Geçici Olarak Duraklatıldı",
        "st_pause_manual": "Siz tekrar çalıştırana kadar duraklatıldı.",
        "st_pause_timer": "Otomatik yeniden başlatmaya kalan süre: {time}",
        "pause_15": "15 Dk Duraklat",
        "pause_60": "1 Saat Duraklat",
        "pause_manual": "Manuel Açana Kadar",
        "resume_now": "Duraklatmayı İptal Et ve Çalıştır",
        "meta_profile": "Profil:",
        "meta_scope": "Kapsam:",
        "scope_all": "Tüm İnternet Trafiği",
        "scope_blacklist": "Yalnızca Blacklist Alan Adları",
        "lists_title": "Parametre Profilleri ve Alan Adı Listeleri",
        "lists_preset_lbl": "Hazır Parametre Profili",
        "lists_args_lbl": "Komut Satırı Argümanları",
        "rb_all": "Tüm Trafiğe Uygula",
        "rb_bl": "Yalnızca Blacklist Alan Adlarına Uygula",
        "gov_short_note": "Not: Tüm trafik modunda bazı web siteleri, resmi kurum portalları (.gov vb.) ve çevrimiçi servisler hata verebilir.",
        "btn_import": ".txt İçe Aktar",
        "btn_save_lists": "Profili ve Listeyi Kaydet",
        "core_title": "GoodbyeDPI Çekirdek ve Sürüm Yöneticisi",
        "core_desc": "Türkiye veya Global sürümünü GitHub Releases üzerinden doğrudan indirebilir ya da mevcut bir klasörü bağlayabilirsiniz.",
        "core_source_lbl": "Çekirdek Kaynağı (GitHub Releases)",
        "src_tr": "Türkiye Sürümü (cagritaskn/GoodbyeDPI-Turkey)",
        "src_global": "Global / Orijinal Sürüm (ValdikSS/GoodbyeDPI)",
        "src_custom": "Özel GitHub Deposu (Kullanıcı/Repo)",
        "btn_download": "İndir",
        "core_dir_lbl": "Aktif Çekirdek Klasörü",
        "btn_browse": "Klasör Seç",
        "core_ready": "Hazır: Tüm çekirdek dosyaları doğrulandı ({path})",
        "core_not_found": "Çekirdek henüz indirilmedi. Yukarıdan bir kaynak seçip indirin veya lokal klasör gösterin.",
        "core_missing_files": "Eksik çekirdek dosyaları ({detail}). GitHub'dan indirin veya klasör seçin.",
        "gov_warning": "Uyarı: DPI paket filtreleme tüm trafikte aktifken bazı web siteleri, resmi kurum/kuruluş portalları (.gov vb.) veya çevrimiçi servisler bağlantı hatası verebilir ya da düzgün çalışmayabilir. Bu tür durumlarda Listeler sekmesinden yalnızca seçili alan adları (Blacklist) modunu kullanın veya DPI'ı geçici olarak duraklatın.",
        "settings_title": "Uygulama Ayarları, Web Erişimi ve Günlük",
        "lang_label": "Arayüz Dili",
        "lang_curr": "Türkçe",
        "lang_alt": "İngilizce",
        "theme_label": "Arayüz Teması",
        "theme_dark": "Koyu Cam",
        "theme_light": "Açık Cam",
        "chk_startup": "Windows başlangıcında sessiz başlat (UAC sormadan tepside açılır)",
        "chk_autoconnect": "SpectreDPI açıldığında DPI'ı otomatik başlat",
        "chk_tray": "Pencere kapatıldığında (X) sistem tepsisine küçült",
        "chk_web": "Tarayıcı kontrol panelini (HTTP Port) aç",
        "port_label": "Port:",
        "chk_lan": "Yerel ağdan (telefon/tablet) erişime izin ver",
        "btn_open_web": "Tarayıcıda Aç",
        "web_off": "Durum: Kapalı",
        "web_on": "Aktif Adres (Kopyalamak için tıkla): {url}",
        "log_title": "Canlı Motor Günlüğü",
        "btn_clear": "Temizle",
        "alert_close": "Kapat",
        "alert_ok": "Tamam",
        "al_core_missing_t": "Çekirdek Eksik",
        "al_core_missing_m": "GoodbyeDPI çekirdek dosyaları bulunamadı. Lütfen önce Çekirdek sekmesinden indirin.",
        "al_start_err_t": "Başlatma Hatası",
        "al_imported_t": "Liste İçe Aktarıldı",
        "al_saved_t": "Ayarlar Kaydedildi",
        "al_saved_m": "Parametreler ve alan adı listesi güncellendi.",
        "al_dl_ok_t": "Çekirdek İndirildi",
        "al_dl_ok_m": "GoodbyeDPI {ver} sürümü kuruldu ve doğrulandı.",
        "al_dl_err_t": "İndirme Hatası",
        "al_dir_warn_t": "Eksik Dosyalar",
        "al_dir_ok_t": "Klasör Bağlandı",
        "al_dir_ok_m": "Çekirdek dosyaları doğrulandı.",
        "al_web_err_t": "Web Sunucusu Hatası",
        "al_copied_t": "Adres Kopyalandı",
        "al_copied_m": "{url} panoya kopyalandı.",
        "al_startup_err_t": "Başlangıç İzni",
        "al_startup_err_m": "Otomatik başlatma görevi oluşturmak için uygulamayı yönetici olarak açın.",
        "dlg_bl_title": "Blacklist Dosyası Seç",
        "dlg_bl_filter": "Metin Dosyaları (*.txt);;Tüm Dosyalar (*.*)",
        "dlg_dir_title": "goodbyedpi.exe ve WinDivert dosyalarının bulunduğu klasörü seçin",
    },
    "en": {
        "core_label": "Core:",
        "not_installed": "Not installed",
        "local_folder": "Local Folder",
        "custom_preset": "Custom Profile",
        "admin_warn": "Administrator privileges are required for the WinDivert driver.",
        "run_as_admin": "Run as Administrator",
        "tab_home": "Overview",
        "tab_lists": "Lists",
        "tab_core": "Core",
        "tab_settings": "Settings",
        "btn_connect": "RUN",
        "btn_disconnect": "STOP",
        "btn_paused": "PAUSED",
        "btn_not_installed": "NOT INSTALLED",
        "st_off_title": "DPI Disabled",
        "st_off_desc": "DPI packet filtering is currently off.",
        "st_missing_title": "Core Not Installed",
        "st_missing_desc": "Download core files from the Core tab before running.",
        "st_on_title": "Running",
        "st_on_desc": "DPI packet filtering is active.",
        "st_pause_title": "Temporarily Paused",
        "st_pause_manual": "Paused until you run it again.",
        "st_pause_timer": "Time remaining until auto-resume: {time}",
        "pause_15": "Pause 15m",
        "pause_60": "Pause 1h",
        "pause_manual": "Until Resumed",
        "resume_now": "Cancel Pause and Run Now",
        "meta_profile": "Profile:",
        "meta_scope": "Scope:",
        "scope_all": "All Internet Traffic",
        "scope_blacklist": "Blacklist Domains Only",
        "lists_title": "Parameter Profiles & Domain Lists",
        "lists_preset_lbl": "Preset Parameter Profile",
        "lists_args_lbl": "Command-Line Arguments",
        "rb_all": "Apply to All Traffic",
        "rb_bl": "Apply to Blacklist Domains Only",
        "gov_short_note": "Note: In all-traffic mode, certain websites, government portals (.gov, etc.), and online services may encounter errors.",
        "btn_import": "Import .txt",
        "btn_save_lists": "Save Profile & List",
        "core_title": "GoodbyeDPI Core & Release Manager",
        "core_desc": "Download the Turkey or Global release directly from GitHub Releases, or link an existing local folder.",
        "core_source_lbl": "Core Source (GitHub Releases)",
        "src_tr": "Turkey Edition (cagritaskn/GoodbyeDPI-Turkey)",
        "src_global": "Global / Original Edition (ValdikSS/GoodbyeDPI)",
        "src_custom": "Custom GitHub Repository (Owner/Repo)",
        "btn_download": "Download",
        "core_dir_lbl": "Active Core Directory",
        "btn_browse": "Select Folder",
        "core_ready": "Ready: All core files verified ({path})",
        "core_not_found": "Core is not installed yet. Select a source above to download or pick a local folder.",
        "core_missing_files": "Missing core files ({detail}). Download from GitHub or select a folder.",
        "gov_warning": "Notice: While DPI packet filtering is active for all traffic, certain websites, government or institutional portals (.gov, etc.), and online services may fail to load or experience errors. In such cases, switch to Blacklist mode in the Lists tab or temporarily pause DPI.",
        "settings_title": "Application Settings, Web Access & Logs",
        "lang_label": "Interface Language",
        "lang_curr": "English",
        "lang_alt": "Turkish",
        "theme_label": "Interface Theme",
        "theme_dark": "Dark Glass",
        "theme_light": "Light Glass",
        "chk_startup": "Start silently with Windows (opens in tray without UAC prompt)",
        "chk_autoconnect": "Auto-run DPI when SpectreDPI launches",
        "chk_tray": "Minimize to system tray when window is closed (X)",
        "chk_web": "Enable browser control panel (HTTP Port)",
        "port_label": "Port:",
        "chk_lan": "Allow local network (phone/tablet) access",
        "btn_open_web": "Open in Browser",
        "web_off": "Status: Disabled",
        "web_on": "Active URL (Click to copy): {url}",
        "log_title": "Live Engine Log",
        "btn_clear": "Clear",
        "alert_close": "Close",
        "alert_ok": "OK",
        "al_core_missing_t": "Core Missing",
        "al_core_missing_m": "GoodbyeDPI core binaries were not found. Please download from the Core tab first.",
        "al_start_err_t": "Launch Error",
        "al_imported_t": "List Imported",
        "al_saved_t": "Settings Saved",
        "al_saved_m": "Parameters and domain list have been updated.",
        "al_dl_ok_t": "Core Downloaded",
        "al_dl_ok_m": "GoodbyeDPI {ver} has been installed and verified.",
        "al_dl_err_t": "Download Error",
        "al_dir_warn_t": "Missing Files",
        "al_dir_ok_t": "Folder Connected",
        "al_dir_ok_m": "Core files verified.",
        "al_web_err_t": "Web Server Error",
        "al_copied_t": "URL Copied",
        "al_copied_m": "{url} copied to clipboard.",
        "al_startup_err_t": "Startup Permission",
        "al_startup_err_m": "Run the application as Administrator to register the Windows startup task.",
        "dlg_bl_title": "Select Blacklist File",
        "dlg_bl_filter": "Text Files (*.txt);;All Files (*.*)",
        "dlg_dir_title": "Select the folder containing goodbyedpi.exe and WinDivert files",
    },
}


class _DwmMargins(ctypes.Structure):
    _fields_ = [
        ("cxLeftWidth", ctypes.c_int),
        ("cxRightWidth", ctypes.c_int),
        ("cyTopHeight", ctypes.c_int),
        ("cyBottomHeight", ctypes.c_int),
    ]


def is_user_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def apply_windows_glass_backdrop(hwnd: int, is_dark: bool = True) -> None:
    """Çerçevesiz pencerede Windows 11 DWM Acrylic buzlu cam ve tema modunu etkinleştirir."""
    if sys.platform != "win32" or not hwnd:
        return
    try:
        dwmapi = ctypes.windll.dwmapi
        margins = _DwmMargins(-1, -1, -1, -1)
        dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(margins))

        dark_mode = ctypes.c_int(1 if is_dark else 0)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_mode), ctypes.sizeof(dark_mode))

        corner_pref = ctypes.c_int(2)
        dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner_pref), ctypes.sizeof(corner_pref))

        backdrop_type = ctypes.c_int(3)
        dwmapi.DwmSetWindowAttribute(hwnd, 38, ctypes.byref(backdrop_type), ctypes.sizeof(backdrop_type))
    except Exception:
        pass


def _lerp_color(c1: QColor, c2: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(
        int(c1.red() + (c2.red() - c1.red()) * t),
        int(c1.green() + (c2.green() - c1.green()) * t),
        int(c1.blue() + (c2.blue() - c1.blue()) * t),
        int(c1.alpha() + (c2.alpha() - c1.alpha()) * t),
    )


def _rounded_rect_path(rect: QRectF, tl: float, tr: float, br: float, bl: float) -> QPainterPath:
    path = QPainterPath()
    x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
    path.moveTo(x + tl, y)
    path.lineTo(x + w - tr, y)
    if tr > 0:
        path.arcTo(QRectF(x + w - 2 * tr, y, 2 * tr, 2 * tr), 90, -90)
    path.lineTo(x + w, y + h - br)
    if br > 0:
        path.arcTo(QRectF(x + w - 2 * br, y + h - 2 * br, 2 * br, 2 * br), 0, -90)
    path.lineTo(x + bl, y + h)
    if bl > 0:
        path.arcTo(QRectF(x, y + h - 2 * bl, 2 * bl, 2 * bl), 270, -90)
    path.lineTo(x, y + tl)
    if tl > 0:
        path.arcTo(QRectF(x, y, 2 * tl, 2 * tl), 180, -90)
    path.closeSubpath()
    return path


class GlassStyle(QProxyStyle):
    """Onay kutusu ve radyo butonlarındaki köşe çizgilerini kaldıran tema duyarlı çizici."""

    def __init__(self, is_dark: bool = True) -> None:
        super().__init__()
        self.is_dark = is_dark

    def drawPrimitive(self, element, option, painter, widget=None) -> None:
        if element == QStyle.PrimitiveElement.PE_IndicatorCheckBox:
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            r = QRectF(option.rect).adjusted(1.0, 1.0, -1.0, -1.0)
            checked = bool(option.state & QStyle.StateFlag.State_On)
            hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)

            path = QPainterPath()
            path.addRoundedRect(r, 4.5, 4.5)

            if checked:
                fill_col = QColor("#0EA5E9") if self.is_dark else QColor("#0284C7")
                painter.fillPath(path, fill_col)
                painter.setPen(QPen(QColor("#38BDF8"), 1.0))
                painter.drawPath(path)

                pen = QPen(
                    QColor("#FFFFFF"),
                    1.8,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                    Qt.PenJoinStyle.RoundJoin,
                )
                painter.setPen(pen)
                x0, y0, w, h = r.x(), r.y(), r.width(), r.height()
                painter.drawLine(
                    QPoint(int(x0 + w * 0.24), int(y0 + h * 0.52)),
                    QPoint(int(x0 + w * 0.43), int(y0 + h * 0.72)),
                )
                painter.drawLine(
                    QPoint(int(x0 + w * 0.43), int(y0 + h * 0.72)),
                    QPoint(int(x0 + w * 0.77), int(y0 + h * 0.30)),
                )
            else:
                if self.is_dark:
                    bg = QColor(255, 255, 255, 14 if hovered else 8)
                    border = QColor("#38BDF8") if hovered else QColor(148, 163, 184, 115)
                else:
                    bg = QColor(15, 23, 42, 16 if hovered else 8)
                    border = QColor("#0284C7") if hovered else QColor(71, 85, 105, 130)
                painter.fillPath(path, bg)
                painter.setPen(QPen(border, 1.2))
                painter.drawPath(path)
            painter.restore()
            return

        if element == QStyle.PrimitiveElement.PE_IndicatorRadioButton:
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            r = QRectF(option.rect).adjusted(1.0, 1.0, -1.0, -1.0)
            checked = bool(option.state & QStyle.StateFlag.State_On)
            hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)

            if checked:
                accent = QColor("#38BDF8") if self.is_dark else QColor("#0284C7")
                painter.setBrush(QColor(14, 165, 233, 45))
                painter.setPen(QPen(accent, 1.4))
                painter.drawEllipse(r)
                inner = r.adjusted(4.0, 4.0, -4.0, -4.0)
                painter.setBrush(accent)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(inner)
            else:
                if self.is_dark:
                    bg = QColor(255, 255, 255, 14 if hovered else 8)
                    border = QColor("#38BDF8") if hovered else QColor(148, 163, 184, 115)
                else:
                    bg = QColor(15, 23, 42, 16 if hovered else 8)
                    border = QColor("#0284C7") if hovered else QColor(71, 85, 105, 130)
                painter.setBrush(bg)
                painter.setPen(QPen(border, 1.2))
                painter.drawEllipse(r)
            painter.restore()
            return

        if element == QStyle.PrimitiveElement.PE_FrameFocusRect:
            return

        super().drawPrimitive(element, option, painter, widget)


class GlassComboBox(QComboBox):
    """Arayüz ve tema ile uyumlu özel ok ikonu çizen cam açılır menü."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._is_dark = True
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_dark_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        self.update()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx = self.width() - 16.0
        cy = self.height() / 2.0
        arrow_col = QColor(203, 213, 225, 190) if self._is_dark else QColor(51, 65, 85, 210)
        pen = QPen(arrow_col, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.drawLine(QPoint(int(cx - 4), int(cy - 2)), QPoint(int(cx), int(cy + 2)))
        painter.drawLine(QPoint(int(cx), int(cy + 2)), QPoint(int(cx + 4), int(cy - 2)))


class _MirroredOptionDrawer(QWidget):
    """Ana butonun alt iki köşesinden aynalanmış gibi uzayan tek seçenekli cam açılır katman."""

    option_clicked = Signal()

    def __init__(self, owner: "MirroredFlipSelect", parent: QWidget) -> None:
        super().__init__(parent)
        self._owner = owner
        self._hovered = False
        self._text = ""
        self._is_dark = True
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMouseTracking(True)

    def set_content(self, text: str, is_dark: bool) -> None:
        self._text = text
        self._is_dark = is_dark
        self.update()

    def enterEvent(self, event) -> None:
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.option_clicked.emit()
            event.accept()

    def paintEvent(self, event) -> None:
        if self.height() <= 2:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(0.5, 0.0, self.width() - 1.0, self.height() - 0.5)
        path = _rounded_rect_path(rect, 0.0, 0.0, 10.0, 10.0)

        if self._is_dark:
            bg = QColor(18, 29, 48, 248) if self._hovered else QColor(13, 21, 36, 244)
            border = QColor(56, 189, 248, 130)
            mirror_line = QColor(255, 255, 255, 24)
            fg = QColor("#FFFFFF") if self._hovered else QColor("#CBD5E1")
        else:
            bg = QColor(224, 242, 254, 250) if self._hovered else QColor(248, 250, 252, 248)
            border = QColor(2, 132, 199, 135)
            mirror_line = QColor(15, 23, 42, 22)
            fg = QColor("#0369A1") if self._hovered else QColor("#1E293B")

        painter.fillPath(path, bg)
        painter.setPen(QPen(border, 1.0))
        painter.drawPath(path)

        painter.setPen(QPen(mirror_line, 1.0))
        painter.drawLine(QPoint(8, 0), QPoint(self.width() - 8, 0))

        font = QFont("Segoe UI", 12, QFont.Weight.Medium)
        painter.setFont(font)
        painter.setPen(fg)
        text_rect = QRectF(12.0, 0.0, self.width() - 24.0, self.height())
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._text)


class MirroredFlipSelect(QWidget):
    """Tıklandığında alt iki yuvarlatılmış köşesinin altından yalnızca karşı seçeneği aynalayan seçici."""

    value_changed = Signal(str)

    def __init__(self, width: int = 136, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(width, 34)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._current_value = ""
        self._current_label = ""
        self._alt_value = ""
        self._alt_label = ""
        self._is_dark = True
        self._hovered = False
        self._is_open = False

        self._drawer: Optional[_MirroredOptionDrawer] = None
        self._anim: Optional[QVariantAnimation] = None

    def configure(self, current_val: str, current_lbl: str, alt_val: str, alt_lbl: str, is_dark: bool) -> None:
        self._current_value = current_val
        self._current_label = current_lbl
        self._alt_value = alt_val
        self._alt_label = alt_lbl
        self._is_dark = is_dark
        if self._drawer:
            self._drawer.set_content(self._alt_label, self._is_dark)
        self.update()

    def _ensure_drawer(self) -> _MirroredOptionDrawer:
        if self._drawer is None:
            host = self.window() or self.parentWidget()
            self._drawer = _MirroredOptionDrawer(self, host)
            self._drawer.hide()
            self._drawer.option_clicked.connect(self._on_alt_selected)
        return self._drawer

    def _on_alt_selected(self) -> None:
        chosen = self._alt_value
        self.close_drawer(animate=False)
        self.value_changed.emit(chosen)

    def open_drawer(self) -> None:
        if self._is_open:
            return
        drawer = self._ensure_drawer()
        host = drawer.parentWidget()
        if not host:
            return

        self._is_open = True
        self.update()

        top_left = self.mapTo(host, QPoint(0, self.height() - 1))
        drawer.set_content(self._alt_label, self._is_dark)
        drawer.setFixedWidth(self.width())
        drawer.setFixedHeight(0)
        drawer.move(top_left)
        drawer.show()
        drawer.raise_()

        QApplication.instance().installEventFilter(self)

        if self._anim:
            self._anim.stop()
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(175)
        self._anim.setStartValue(0)
        self._anim.setEndValue(self.height())
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(lambda v: drawer.setFixedHeight(int(v)))
        self._anim.start()

    def close_drawer(self, animate: bool = True) -> None:
        if not self._is_open:
            return
        self._is_open = False
        self.update()
        QApplication.instance().removeEventFilter(self)

        if not self._drawer:
            return

        if self._anim:
            self._anim.stop()

        if not animate:
            self._drawer.hide()
            self._drawer.setFixedHeight(0)
            return

        self._anim = QVariantAnimation(self)
        self._anim.setDuration(140)
        self._anim.setStartValue(self._drawer.height())
        self._anim.setEndValue(0)
        self._anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self._anim.valueChanged.connect(lambda v: self._drawer.setFixedHeight(int(v)))
        self._anim.finished.connect(self._drawer.hide)
        self._anim.start()

    def eventFilter(self, watched, event) -> bool:
        if self._is_open and event.type() == QEvent.Type.MouseButtonPress:
            gpos = event.globalPosition().toPoint()
            in_btn = self.rect().contains(self.mapFromGlobal(gpos))
            in_drawer = bool(self._drawer and self._drawer.isVisible() and self._drawer.rect().contains(self._drawer.mapFromGlobal(gpos)))
            if not in_btn and not in_drawer:
                self.close_drawer(animate=True)
        return super().eventFilter(watched, event)

    def enterEvent(self, event) -> None:
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            if self._is_open:
                self.close_drawer(animate=True)
            else:
                self.open_drawer()
            event.accept()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - (0.5 if self._is_open else 1.0))
        bottom_r = 0.0 if self._is_open else 10.0
        path = _rounded_rect_path(rect, 10.0, 10.0, bottom_r, bottom_r)

        if self._is_dark:
            if self._is_open:
                bg = QColor(13, 21, 36, 244)
                border = QColor(56, 189, 248, 130)
            elif self._hovered:
                bg = QColor(255, 255, 255, 22)
                border = QColor(56, 189, 248, 105)
            else:
                bg = QColor(255, 255, 255, 13)
                border = QColor(255, 255, 255, 22)
            fg = QColor("#F1F5F9")
            chev = QColor(203, 213, 225, 195)
        else:
            if self._is_open:
                bg = QColor(248, 250, 252, 248)
                border = QColor(2, 132, 199, 135)
            elif self._hovered:
                bg = QColor(15, 23, 42, 20)
                border = QColor(2, 132, 199, 110)
            else:
                bg = QColor(15, 23, 42, 12)
                border = QColor(15, 23, 42, 28)
            fg = QColor("#0F172A")
            chev = QColor(51, 65, 85, 210)

        painter.fillPath(path, bg)
        painter.setPen(QPen(border, 1.0))
        painter.drawPath(path)

        font = QFont("Segoe UI", 12, QFont.Weight.Medium)
        painter.setFont(font)
        painter.setPen(fg)
        text_rect = QRectF(12.0, 0.0, self.width() - 34.0, self.height())
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._current_label)

        cx = self.width() - 16.0
        cy = self.height() / 2.0
        pen = QPen(chev, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        if self._is_open:
            painter.drawLine(QPoint(int(cx - 4), int(cy + 2)), QPoint(int(cx), int(cy - 2)))
            painter.drawLine(QPoint(int(cx), int(cy - 2)), QPoint(int(cx + 4), int(cy + 2)))
        else:
            painter.drawLine(QPoint(int(cx - 4), int(cy - 2)), QPoint(int(cx), int(cy + 2)))
            painter.drawLine(QPoint(int(cx), int(cy + 2)), QPoint(int(cx + 4), int(cy - 2)))


class EngineBridge(QObject):
    state_changed = Signal(object)
    log_received = Signal(str)
    pause_tick = Signal(int)


class DownloadWorker(QThread):
    status_updated = Signal(str)
    finished_download = Signal(bool, str)

    def __init__(self, repo: str, target_dir: str) -> None:
        super().__init__()
        self._repo = repo
        self._target_dir = target_dir

    def run(self) -> None:
        ok, result = download_latest_from_github(
            self._repo,
            self._target_dir,
            on_status=self.status_updated.emit,
        )
        self.finished_download.emit(ok, result)


class HairlineDivider(QWidget):
    """Tema duyarlı saç teli inceliğinde ayırıcı ışık çizgisi."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._is_dark = True
        self.setFixedHeight(1)

    def set_dark_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, self.width(), 0)
        if self._is_dark:
            grad.setColorAt(0.0, QColor(255, 255, 255, 0))
            grad.setColorAt(0.2, QColor(255, 255, 255, 22))
            grad.setColorAt(0.8, QColor(255, 255, 255, 22))
            grad.setColorAt(1.0, QColor(255, 255, 255, 0))
        else:
            grad.setColorAt(0.0, QColor(15, 23, 42, 0))
            grad.setColorAt(0.2, QColor(15, 23, 42, 24))
            grad.setColorAt(0.8, QColor(15, 23, 42, 24))
            grad.setColorAt(1.0, QColor(15, 23, 42, 0))
        painter.fillRect(self.rect(), grad)


class TitleBarButton(QWidget):
    """Tema duyarlı, yumuşak hover geçişli özel vektör pencere kontrol butonu."""

    clicked = Signal()

    def __init__(self, kind: str, parent=None) -> None:
        super().__init__(parent)
        self._kind = kind
        self._is_dark = True
        self._hover_t = 0.0
        self._pressed = False
        self.setFixedSize(36, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._anim = QVariantAnimation(self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_anim)

    def set_dark_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        self.update()

    def _on_anim(self, val) -> None:
        self._hover_t = float(val)
        self.update()

    def enterEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover_t)
        self._anim.setEndValue(1.0)
        self._anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._pressed = False
        self._anim.stop()
        self._anim.setStartValue(self._hover_t)
        self._anim.setEndValue(0.0)
        self._anim.start()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self.update()
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            was_pressed = self._pressed
            self._pressed = False
            self.update()
            if was_pressed and self.rect().contains(event.position().toPoint()):
                self.clicked.emit()
            event.accept()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(1.0, 1.0, self.width() - 2.0, self.height() - 2.0)
        path = QPainterPath()
        path.addRoundedRect(rect, 8.0, 8.0)

        if self._kind == "close":
            rest_fg = QColor(203, 213, 225, 175) if self._is_dark else QColor(71, 85, 105, 195)
            bg = _lerp_color(QColor(239, 68, 68, 0), QColor(239, 68, 68, 215), self._hover_t)
            fg = _lerp_color(rest_fg, QColor(255, 255, 255, 255), self._hover_t)
        else:
            if self._is_dark:
                bg = _lerp_color(QColor(255, 255, 255, 0), QColor(255, 255, 255, 24), self._hover_t)
                fg = _lerp_color(QColor(203, 213, 225, 175), QColor(248, 250, 252, 255), self._hover_t)
            else:
                bg = _lerp_color(QColor(15, 23, 42, 0), QColor(15, 23, 42, 22), self._hover_t)
                fg = _lerp_color(QColor(71, 85, 105, 195), QColor(15, 23, 42, 255), self._hover_t)

        if self._pressed:
            bg.setAlpha(min(255, bg.alpha() + 30))

        painter.fillPath(path, bg)

        cx = self.width() / 2.0
        cy = self.height() / 2.0
        pen = QPen(fg, 1.45, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        if self._kind == "minimize":
            painter.drawLine(QPoint(int(cx - 5), int(cy)), QPoint(int(cx + 5), int(cy)))
        else:
            painter.drawLine(QPoint(int(cx - 4.5), int(cy - 4.5)), QPoint(int(cx + 4.5), int(cy + 4.5)))
            painter.drawLine(QPoint(int(cx + 4.5), int(cy - 4.5)), QPoint(int(cx - 4.5), int(cy + 4.5)))


class CustomTitleBar(QWidget):
    """Sol köşede çekirdek durumu, sağ köşede küçült/kapat bulunan sürüklenebilir özel üst çubuk."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedHeight(38)
        self._drag_offset: Optional[QPoint] = None

        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 6, 10, 2)
        lay.setSpacing(5)

        self.lbl_core_prefix = QLabel("Çekirdek:")
        self.lbl_version = QLabel("Yüklü değil")

        lay.addWidget(self.lbl_core_prefix)
        lay.addWidget(self.lbl_version)
        lay.addStretch()

        self.btn_minimize = TitleBarButton("minimize", self)
        self.btn_close = TitleBarButton("close", self)
        lay.addWidget(self.btn_minimize)
        lay.addWidget(self.btn_close)

    def set_dark_mode(self, is_dark: bool) -> None:
        if is_dark:
            self.lbl_core_prefix.setStyleSheet("color: rgba(203, 213, 225, 0.50); font-size: 11.5px;")
            self.lbl_version.setStyleSheet("color: rgba(226, 232, 240, 0.88); font-size: 11.5px; font-weight: 600;")
        else:
            self.lbl_core_prefix.setStyleSheet("color: rgba(71, 85, 105, 0.72); font-size: 11.5px;")
            self.lbl_version.setStyleSheet("color: #0F172A; font-size: 11.5px; font-weight: 600;")
        self.btn_minimize.set_dark_mode(is_dark)
        self.btn_close.set_dark_mode(is_dark)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            win = self.window()
            handle = win.windowHandle() if win else None
            if handle and handle.startSystemMove():
                event.accept()
                return
            if win:
                self._drag_offset = event.globalPosition().toPoint() - win.frameGeometry().topLeft()
                event.accept()

    def mouseMoveEvent(self, event) -> None:
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            win = self.window()
            if win:
                win.move(event.globalPosition().toPoint() - self._drag_offset)
                event.accept()

    def mouseReleaseEvent(self, event) -> None:
        self._drag_offset = None
        super().mouseReleaseEvent(event)


class GlassEdgeAlert(QWidget):
    """Pencere kenarlığına hizalı, tema duyarlı ve tam yükseklik hesaplamalı cam bildirim şeridi."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.hide()
        self._is_dark = True
        self._accent = QColor("#38BDF8")
        self._opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity)
        self._opacity.setOpacity(0.0)

        self._auto_timer = QTimer(self)
        self._auto_timer.setSingleShot(True)
        self._auto_timer.timeout.connect(self.dismiss)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 12, 14, 12)
        lay.setSpacing(12)

        self._dot = QFrame(self)
        self._dot.setFixedSize(9, 9)
        lay.addWidget(self._dot, 0, Qt.AlignmentFlag.AlignVCenter)

        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(3)

        self._lbl_title = QLabel("", self)
        self._lbl_msg = QLabel("", self)
        self._lbl_msg.setWordWrap(True)

        text_col.addWidget(self._lbl_title)
        text_col.addWidget(self._lbl_msg)
        lay.addLayout(text_col, 1)

        self._btn_ack = QPushButton("Tamam", self)
        self._btn_ack.setObjectName("SecondaryBtn")
        self._btn_ack.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_ack.clicked.connect(self.dismiss)
        lay.addWidget(self._btn_ack, 0, Qt.AlignmentFlag.AlignVCenter)
        self.set_dark_mode(True)

    def set_dark_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        if is_dark:
            self._lbl_title.setStyleSheet("font-size: 12.5px; font-weight: 700; color: #F8FAFC;")
            self._lbl_msg.setStyleSheet("font-size: 12px; color: rgba(226, 232, 240, 0.88);")
        else:
            self._lbl_title.setStyleSheet("font-size: 12.5px; font-weight: 700; color: #0F172A;")
            self._lbl_msg.setStyleSheet("font-size: 12px; color: #334155;")
        self.update()

    def show_alert(self, title: str, message: str, level: str = "info", btn_label: str = "Tamam") -> None:
        self._auto_timer.stop()

        palette = {
            "info": ("#38BDF8" if self._is_dark else "#0284C7", True),
            "success": ("#10B981", True),
            "warning": ("#F59E0B", False),
            "error": ("#EF4444", False),
        }
        hex_col, auto_hide = palette.get(level, ("#38BDF8", True))
        self._accent = QColor(hex_col)
        self._dot.setStyleSheet(f"background-color: {hex_col}; border-radius: 4px;")
        self._lbl_title.setText(title)
        self._lbl_msg.setText(message)
        self._btn_ack.setText(btn_label)

        self.show()
        self.raise_()
        self.reposition()

        target_pos = QPoint(10, 42)
        start_pos = QPoint(10, 14)
        self.move(start_pos)

        anim_pos = QPropertyAnimation(self, b"pos", self)
        anim_pos.setDuration(240)
        anim_pos.setStartValue(start_pos)
        anim_pos.setEndValue(target_pos)
        anim_pos.setEasingCurve(QEasingCurve.Type.OutCubic)

        anim_op = QPropertyAnimation(self._opacity, b"opacity", self)
        anim_op.setDuration(220)
        anim_op.setStartValue(0.0)
        anim_op.setEndValue(1.0)
        anim_op.setEasingCurve(QEasingCurve.Type.OutCubic)

        anim_pos.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        anim_op.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self.update()

        if auto_hide:
            self._auto_timer.start(3500)

    def dismiss(self) -> None:
        self._auto_timer.stop()
        if not self.isVisible():
            return

        anim_pos = QPropertyAnimation(self, b"pos", self)
        anim_pos.setDuration(190)
        anim_pos.setStartValue(self.pos())
        anim_pos.setEndValue(QPoint(10, 14))
        anim_pos.setEasingCurve(QEasingCurve.Type.InCubic)

        anim_op = QPropertyAnimation(self._opacity, b"opacity", self)
        anim_op.setDuration(180)
        anim_op.setStartValue(self._opacity.opacity())
        anim_op.setEndValue(0.0)
        anim_op.setEasingCurve(QEasingCurve.Type.InCubic)
        anim_op.finished.connect(self.hide)

        anim_pos.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        anim_op.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)

    def reposition(self) -> None:
        parent = self.parentWidget()
        if not parent:
            return
        w = max(280, parent.width() - 20)
        self.setFixedWidth(w)
        if self.layout():
            self.layout().activate()
        h = max(56, self.sizeHint().height())
        self.setFixedHeight(h)
        if self.isVisible():
            self.move(10, 42)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        path = QPainterPath()
        path.addRoundedRect(rect, 11.0, 11.0)

        bg = QColor(11, 17, 29, 246) if self._is_dark else QColor(248, 250, 252, 248)
        painter.fillPath(path, bg)

        tint = QColor(self._accent)
        tint.setAlpha(24 if self._is_dark else 20)
        painter.fillPath(path, tint)

        border_col = QColor(self._accent)
        border_col.setAlpha(140)
        painter.setPen(QPen(border_col, 1.1))
        painter.drawPath(path)


class GlassCanvas(QWidget):
    """Genel sekmesinde duruma duyarlı parlama, diğer sekmelerde düz ortalama cam rengi sunan tuval."""

    resized = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._is_dark = True
        self._state = EngineState.DISCONNECTED
        self._core_missing = False
        self._active_tab = 0
        self._curr_glow = QColor(56, 189, 248, 30)
        self._target_glow = QColor(56, 189, 248, 30)

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)

    def set_dark_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        self._update_target_glow()
        self.update()

    def set_ambient_state(self, state: EngineState) -> None:
        self._state = state
        self._update_target_glow()

    def set_core_missing(self, missing: bool) -> None:
        self._core_missing = missing
        self._update_target_glow()

    def set_active_tab(self, tab_index: int) -> None:
        self._active_tab = tab_index
        self._update_target_glow()

    def _update_target_glow(self) -> None:
        if self._active_tab != 0:
            self._target_glow = QColor(0, 0, 0, 0)
        elif self._state == EngineState.CONNECTED:
            self._target_glow = QColor(16, 185, 129, 48 if self._is_dark else 38)
        elif self._state == EngineState.PAUSED:
            self._target_glow = QColor(245, 158, 11, 40 if self._is_dark else 34)
        elif self._core_missing:
            self._target_glow = QColor(239, 68, 68, 42 if self._is_dark else 32)
        else:
            self._target_glow = QColor(56, 189, 248, 30 if self._is_dark else 26)

        if not self._timer.isActive():
            self._timer.start()

    def _tick(self) -> None:
        self._curr_glow = _lerp_color(self._curr_glow, self._target_glow, 0.10)
        self.update()
        if (
            abs(self._curr_glow.red() - self._target_glow.red()) <= 1
            and abs(self._curr_glow.green() - self._target_glow.green()) <= 1
            and abs(self._curr_glow.blue() - self._target_glow.blue()) <= 1
            and abs(self._curr_glow.alpha() - self._target_glow.alpha()) <= 1
        ):
            self._curr_glow = QColor(self._target_glow)
            self._timer.stop()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.resized.emit()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        base_bg = QColor(11, 17, 29, 214) if self._is_dark else QColor(242, 246, 252, 228)
        painter.fillRect(self.rect(), base_bg)

        if self._curr_glow.alpha() > 0:
            g1 = QRadialGradient(self.width() * 0.5, self.height() * 0.30, self.width() * 0.72)
            g1.setColorAt(0.0, self._curr_glow)
            edge1 = QColor(self._curr_glow)
            edge1.setAlpha(0)
            g1.setColorAt(1.0, edge1)
            painter.fillRect(self.rect(), g1)

        rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        border_path = QPainterPath()
        border_path.addRoundedRect(rect, 7.5, 7.5)
        border_col = QColor(255, 255, 255, 24) if self._is_dark else QColor(15, 23, 42, 26)
        painter.setPen(QPen(border_col, 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(border_path)


class RadarPowerButton(QWidget):
    """Koyu ve açık cam temalarına uyumlu, 120 FPS yay fizikli güç butonu."""

    clicked = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(288, 288)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._state = EngineState.DISCONNECTED
        self._core_missing = False
        self._is_dark = True
        self._hovered = False
        self._pressed = False
        self._lang = "tr"

        self._scale = 1.0
        self._velocity = 0.0
        self._target_scale = 1.0
        self._pulse_phase = 0.0

        self._curr_accent = QColor("#64748B")
        self._curr_top = QColor(255, 255, 255, 20)
        self._curr_bot = QColor(255, 255, 255, 6)
        self._target_accent = QColor("#64748B")
        self._target_top = QColor(255, 255, 255, 20)
        self._target_bot = QColor(255, 255, 255, 6)

        self._timer = QTimer(self)
        self._timer.setInterval(8)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

    def set_suspended(self, suspended: bool) -> None:
        if suspended:
            self._timer.stop()
        elif not self._timer.isActive():
            self._timer.start()

    def set_dark_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        self._apply_visual_target()
        if self.isVisible() and not self._timer.isActive():
            self._timer.start()
        self.update()

    def set_language(self, lang: str) -> None:
        self._lang = lang
        self.update()

    def set_engine_state(self, state: EngineState) -> None:
        self._state = state
        self._apply_visual_target()
        if self.isVisible() and not self._timer.isActive():
            self._timer.start()
        self.update()

    def set_core_missing(self, missing: bool) -> None:
        self._core_missing = missing
        self._apply_visual_target()
        if self.isVisible() and not self._timer.isActive():
            self._timer.start()
        self.update()

    def _apply_visual_target(self) -> None:
        if self._state == EngineState.CONNECTED:
            self._target_accent = QColor("#10B981")
            self._target_top = QColor(16, 185, 129, 88 if self._is_dark else 190)
            self._target_bot = QColor(6, 78, 59, 118 if self._is_dark else 215)
        elif self._state == EngineState.PAUSED:
            self._target_accent = QColor("#F59E0B")
            self._target_top = QColor(245, 158, 11, 84 if self._is_dark else 185)
            self._target_bot = QColor(120, 53, 15, 112 if self._is_dark else 210)
        elif self._core_missing:
            if self._hovered:
                self._target_accent = QColor("#F87171") if self._is_dark else QColor("#EF4444")
                self._target_top = QColor(239, 68, 68, 78 if self._is_dark else 185)
                self._target_bot = QColor(127, 29, 29, 105 if self._is_dark else 210)
            else:
                self._target_accent = QColor("#EF4444")
                self._target_top = QColor(239, 68, 68, 60 if self._is_dark else 168)
                self._target_bot = QColor(127, 29, 29, 88 if self._is_dark else 195)
        else:
            if self._hovered:
                self._target_accent = QColor("#38BDF8") if self._is_dark else QColor("#0284C7")
                self._target_top = QColor(56, 189, 248, 36) if self._is_dark else QColor(14, 165, 233, 34)
                self._target_bot = QColor(255, 255, 255, 8) if self._is_dark else QColor(14, 165, 233, 16)
            else:
                self._target_accent = QColor("#64748B")
                self._target_top = QColor(255, 255, 255, 20) if self._is_dark else QColor(15, 23, 42, 12)
                self._target_bot = QColor(255, 255, 255, 6) if self._is_dark else QColor(15, 23, 42, 24)

    def _on_tick(self) -> None:
        needs_repaint = False

        displacement = self._target_scale - self._scale
        if abs(displacement) > 0.0005 or abs(self._velocity) > 0.0005:
            stiffness = 0.14
            damping = 0.72
            self._velocity = (self._velocity + displacement * stiffness) * damping
            self._scale += self._velocity
            needs_repaint = True

        if self._curr_accent != self._target_accent or self._curr_top != self._target_top:
            self._curr_accent = _lerp_color(self._curr_accent, self._target_accent, 0.09)
            self._curr_top = _lerp_color(self._curr_top, self._target_top, 0.09)
            self._curr_bot = _lerp_color(self._curr_bot, self._target_bot, 0.09)
            needs_repaint = True

        if self._state in (EngineState.CONNECTED, EngineState.PAUSED):
            step = 0.0038 if self._state == EngineState.CONNECTED else 0.0022
            self._pulse_phase = (self._pulse_phase + step) % 1.0
            needs_repaint = True
        elif self._pulse_phase != 0.0:
            self._pulse_phase = 0.0
            needs_repaint = True

        if needs_repaint:
            self.update()
        else:
            self._timer.stop()

    def enterEvent(self, event) -> None:
        self._hovered = True
        self._target_scale = 1.05
        self._apply_visual_target()
        if not self._timer.isActive():
            self._timer.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hovered = False
        self._pressed = False
        self._target_scale = 1.0
        self._apply_visual_target()
        if not self._timer.isActive():
            self._timer.start()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self._target_scale = 0.93
            if not self._timer.isActive():
                self._timer.start()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            was_pressed = self._pressed
            self._pressed = False
            self._target_scale = 1.05 if self._hovered else 1.0
            if not self._timer.isActive():
                self._timer.start()
            if was_pressed and self.rect().contains(event.position().toPoint()):
                self.clicked.emit()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx = self.width() / 2.0
        cy = self.height() / 2.0
        t = TEXTS.get(self._lang, TEXTS["tr"])

        if self._state == EngineState.CONNECTED:
            label_text = t["btn_disconnect"]
        elif self._state == EngineState.PAUSED:
            label_text = t["btn_paused"]
        elif self._core_missing:
            label_text = t["btn_not_installed"]
        else:
            label_text = t["btn_connect"]

        if self._state in (EngineState.CONNECTED, EngineState.PAUSED):
            max_expand = 48.0 if self._state == EngineState.CONNECTED else 26.0
            for offset in (0.0, 0.5):
                p = (self._pulse_phase + offset) % 1.0
                eased = 1.0 - (1.0 - p) ** 3
                radius = 90.0 + eased * max_expand
                alpha = int((1.0 - eased) * 145)
                ring_color = QColor(self._curr_accent)
                ring_color.setAlpha(max(0, alpha))
                painter.setPen(QPen(ring_color, 2.0))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))

        glow_radius = 128.0 * self._scale
        glow = QRadialGradient(cx, cy, glow_radius)
        glow_center = QColor(self._curr_accent)
        is_highlighted = self._state != EngineState.DISCONNECTED or self._core_missing
        glow_center.setAlpha(74 if is_highlighted else (44 if self._hovered else 18))
        glow_edge = QColor(glow_center)
        glow_edge.setAlpha(0)
        glow.setColorAt(0.50, glow_center)
        glow.setColorAt(1.0, glow_edge)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(QRectF(cx - glow_radius, cy - glow_radius, glow_radius * 2, glow_radius * 2))

        outer_r = 95.0 * self._scale
        ring_pen_col = QColor(self._curr_accent)
        ring_pen_col.setAlpha(195 if is_highlighted or self._hovered else 85)
        painter.setPen(QPen(ring_pen_col, 2.2))
        painter.setBrush(QColor(255, 255, 255, 6) if self._is_dark else QColor(15, 23, 42, 6))
        painter.drawEllipse(QRectF(cx - outer_r, cy - outer_r, outer_r * 2, outer_r * 2))

        inner_r = 83.0 * self._scale
        grad = QLinearGradient(cx, cy - inner_r, cx, cy + inner_r)
        grad.setColorAt(0.0, self._curr_top)
        grad.setColorAt(1.0, self._curr_bot)
        inner_border = QColor(255, 255, 255, 28) if self._is_dark else QColor(15, 23, 42, 24)
        painter.setPen(QPen(inner_border, 1.0))
        painter.setBrush(grad)
        painter.drawEllipse(QRectF(cx - inner_r, cy - inner_r, inner_r * 2, inner_r * 2))

        use_dark_fg = (not self._is_dark) and (not is_highlighted)
        fg_col = QColor("#0F172A") if use_dark_fg else QColor("#F8FAFC")

        painter.setPen(QPen(fg_col, 3.1 * self._scale, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        arc_r = 18.5 * self._scale
        arc_cy = cy - 13.0 * self._scale
        arc_rect = QRectF(cx - arc_r, arc_cy - arc_r, arc_r * 2, arc_r * 2)
        painter.drawArc(arc_rect, 125 * 16, 290 * 16)
        painter.drawLine(
            int(cx),
            int(arc_cy - arc_r - 2.5 * self._scale),
            int(cx),
            int(arc_cy - 1 * self._scale),
        )

        font = QFont("Segoe UI", max(9, int(10.5 * self._scale)), QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(fg_col)
        text_rect = QRectF(cx - inner_r, cy + 15.0 * self._scale, inner_r * 2, 26.0 * self._scale)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, label_text)


class SlidingPageStack(QWidget):
    """Sekmeler arasında yatay kayma + yumuşak solma (slide + cross-fade) geçişi yapar."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._pages: list[QWidget] = []
        self._current_index = 0
        self._animating = False

    def add_page(self, page: QWidget) -> None:
        page.setParent(self)
        page.setVisible(len(self._pages) == 0)
        self._pages.append(page)

    def current_index(self) -> int:
        return self._current_index

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if not self._animating and 0 <= self._current_index < len(self._pages):
            self._pages[self._current_index].setGeometry(self.rect())

    def switch_to(self, target_index: int) -> None:
        if (
            self._animating
            or target_index == self._current_index
            or not (0 <= target_index < len(self._pages))
        ):
            return

        w = self.width()
        h = self.height()
        direction = 1 if target_index > self._current_index else -1
        shift = int(w * 0.25)

        old_page = self._pages[self._current_index]
        new_page = self._pages[target_index]

        old_effect = QGraphicsOpacityEffect(old_page)
        new_effect = QGraphicsOpacityEffect(new_page)
        old_page.setGraphicsEffect(old_effect)
        new_page.setGraphicsEffect(new_effect)
        old_effect.setOpacity(1.0)
        new_effect.setOpacity(0.0)

        old_page.setGeometry(0, 0, w, h)
        new_page.setGeometry(direction * shift, 0, w, h)
        new_page.show()
        new_page.raise_()

        self._animating = True
        self._current_index = target_index

        dur = 290
        curve = QEasingCurve.Type.OutQuart

        anim_old_pos = QPropertyAnimation(old_page, b"pos", self)
        anim_old_pos.setDuration(dur)
        anim_old_pos.setStartValue(QPoint(0, 0))
        anim_old_pos.setEndValue(QPoint(-direction * shift, 0))
        anim_old_pos.setEasingCurve(curve)

        anim_old_op = QPropertyAnimation(old_effect, b"opacity", self)
        anim_old_op.setDuration(int(dur * 0.65))
        anim_old_op.setStartValue(1.0)
        anim_old_op.setEndValue(0.0)
        anim_old_op.setEasingCurve(curve)

        anim_new_pos = QPropertyAnimation(new_page, b"pos", self)
        anim_new_pos.setDuration(dur)
        anim_new_pos.setStartValue(QPoint(direction * shift, 0))
        anim_new_pos.setEndValue(QPoint(0, 0))
        anim_new_pos.setEasingCurve(curve)

        anim_new_op = QPropertyAnimation(new_effect, b"opacity", self)
        anim_new_op.setDuration(dur)
        anim_new_op.setStartValue(0.0)
        anim_new_op.setEndValue(1.0)
        anim_new_op.setEasingCurve(curve)

        def on_done() -> None:
            old_page.hide()
            old_page.setGraphicsEffect(None)
            new_page.setGraphicsEffect(None)
            new_page.setGeometry(self.rect())
            self._animating = False

        anim_new_pos.finished.connect(on_done)
        anim_old_pos.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        anim_old_op.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        anim_new_pos.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        anim_new_op.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)


class FloatingBottomNav(QWidget):
    """Dış çerçevesi ve emojisi olmayan, yalnızca aktif sekmenin altında cam hap kaydıran navigasyon çubuğu."""

    tab_selected = Signal(int)

    def __init__(self, labels: list[str], parent=None) -> None:
        super().__init__(parent)
        self._current_index = 0
        self._buttons: list[QPushButton] = []

        self._indicator = QFrame(self)
        self._indicator.setObjectName("NavPillIndicator")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(6)

        for idx, text in enumerate(labels):
            btn = QPushButton(text, self)
            btn.setObjectName("DockTabBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(40)
            btn.clicked.connect(lambda _=False, i=idx: self._handle_click(i))
            layout.addWidget(btn, 1)
            self._buttons.append(btn)

        self._indicator.lower()
        self._refresh_button_styles()

    def set_labels(self, labels: list[str]) -> None:
        for btn, text in zip(self._buttons, labels):
            btn.setText(text)

    def _handle_click(self, index: int) -> None:
        if index != self._current_index:
            self.set_active_index(index, animate=True)
            self.tab_selected.emit(index)

    def set_active_index(self, index: int, animate: bool = True) -> None:
        self._current_index = index
        self._refresh_button_styles()
        target_rect = self._buttons[index].geometry()
        if not target_rect.isValid() or target_rect.width() <= 0:
            return

        if animate:
            anim = QPropertyAnimation(self._indicator, b"geometry", self)
            anim.setDuration(290)
            anim.setStartValue(self._indicator.geometry())
            anim.setEndValue(target_rect)
            anim.setEasingCurve(QEasingCurve.Type.OutBack)
            anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        else:
            self._indicator.setGeometry(target_rect)

    def _refresh_button_styles(self) -> None:
        for idx, btn in enumerate(self._buttons):
            btn.setProperty("active", idx == self._current_index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._buttons:
            self._indicator.setGeometry(self._buttons[self._current_index].geometry())


class MainWindow(QMainWindow):
    language_changed = Signal(str)
    theme_changed = Signal(str)

    def __init__(
        self,
        config: AppConfig,
        engine: DpiEngine,
        web_server: WebControlServer,
    ) -> None:
        super().__init__()
        self.config = config
        self.engine = engine
        self.web_server = web_server
        self._is_explicit_exit = False
        self._is_initializing = True
        self._download_worker: Optional[DownloadWorker] = None

        self.setWindowTitle("SpectreDPI")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        screen = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
        if screen is not None:
            avail = screen.availableGeometry()
            win_w = max(560, min(int(avail.width() * 0.30), 620))
            win_h = min(max(700, int(avail.height() * 0.70)), max(660, avail.height() - 24), 770)
            self.setFixedSize(win_w, win_h)
            self.move(
                avail.x() + (avail.width() - win_w) // 2,
                avail.y() + (avail.height() - win_h) // 2,
            )
        else:
            self.setFixedSize(565, 710)

        logo_path = get_resource_dir() / "assets" / "MainLogo.png"
        if logo_path.exists():
            self.setWindowIcon(QIcon(str(logo_path)))

        self._bridge = EngineBridge()
        self._bridge.state_changed.connect(self._on_engine_state_changed)
        self._bridge.log_received.connect(self._on_engine_log)
        self._bridge.pause_tick.connect(self._on_pause_tick)

        self.engine.on_state_changed = self._bridge.state_changed.emit
        self.engine.on_log = self._bridge.log_received.emit
        self.engine.on_pause_tick = self._bridge.pause_tick.emit

        self._build_ui()
        self._load_config_to_ui()
        self._apply_theme(self.config.theme)
        self._apply_language(self.config.language)
        self._refresh_core_status()
        self._refresh_web_status_label()

        self._is_initializing = False
        QTimer.singleShot(400, trim_process_memory)

        start_minimized = "--minimized" in sys.argv
        if self.config.auto_connect_on_launch or (start_minimized and self.config.last_dpi_active):
            QTimer.singleShot(
                1200 if start_minimized else 300,
                lambda: self._auto_start_engine(retries=3 if start_minimized else 0),
            )

    @property
    def _is_dark(self) -> bool:
        return self.config.theme != "light"

    def _tr(self, key: str) -> str:
        lang_dict = TEXTS.get(self.config.language, TEXTS["tr"])
        return lang_dict.get(key, key)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        apply_windows_glass_backdrop(int(self.winId()), self._is_dark)
        if hasattr(self, "power_btn"):
            self.power_btn.set_suspended(False)

    def hideEvent(self, event) -> None:
        super().hideEvent(event)
        if hasattr(self, "sel_language"):
            self.sel_language.close_drawer(animate=False)
            self.sel_theme.close_drawer(animate=False)
        if hasattr(self, "power_btn"):
            self.power_btn.set_suspended(True)
        trim_process_memory()

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.WindowStateChange:
            if self.windowState() & Qt.WindowState.WindowMaximized:
                self.setWindowState(Qt.WindowState.WindowNoState)
        super().changeEvent(event)

    def _apply_theme(self, theme: str) -> None:
        self.config.theme = theme if theme in ("dark", "light") else "dark"
        is_dark = self._is_dark

        style = QApplication.instance().style()
        if isinstance(style, GlassStyle):
            style.is_dark = is_dark

        if is_dark:
            self.setStyleSheet("""
                QMainWindow { background: transparent; }
                QLabel { color: #F1F5F9; font-family: 'Segoe UI'; background: transparent; }
                QFrame#NavPillIndicator {
                    background-color: rgba(56, 189, 248, 0.14);
                    border: 1px solid rgba(56, 189, 248, 0.35);
                    border-radius: 13px;
                }
                QPushButton#DockTabBtn {
                    background: transparent;
                    border: none;
                    color: rgba(203, 213, 225, 0.58);
                    font-family: 'Segoe UI';
                    font-size: 13px;
                    font-weight: 500;
                    border-radius: 13px;
                }
                QPushButton#DockTabBtn:hover { color: #F8FAFC; background-color: rgba(255, 255, 255, 0.04); }
                QPushButton#DockTabBtn[active="true"] { color: #FFFFFF; font-weight: 600; }
                QPushButton#PrimaryBtn {
                    background-color: rgba(14, 165, 233, 0.86);
                    color: #FFFFFF;
                    border: none;
                    border-radius: 10px;
                    padding: 8px 16px;
                    font-weight: 600;
                    font-size: 12.5px;
                }
                QPushButton#PrimaryBtn:hover { background-color: rgba(56, 189, 248, 0.96); }
                QPushButton#PrimaryBtn:disabled { background-color: rgba(255, 255, 255, 0.05); color: rgba(148, 163, 184, 0.45); }
                QPushButton#SecondaryBtn {
                    background-color: rgba(255, 255, 255, 0.05);
                    color: #CBD5E1;
                    border: 1px solid transparent;
                    border-radius: 10px;
                    padding: 7px 14px;
                    font-size: 12px;
                }
                QPushButton#SecondaryBtn:hover {
                    background-color: rgba(255, 255, 255, 0.10);
                    border-color: rgba(56, 189, 248, 0.38);
                    color: #FFFFFF;
                }
                QLineEdit, QPlainTextEdit, QSpinBox {
                    background-color: rgba(255, 255, 255, 0.05);
                    color: #F1F5F9;
                    border: 1px solid rgba(255, 255, 255, 0.07);
                    border-radius: 10px;
                    padding: 7px 12px;
                    font-size: 12.5px;
                }
                QLineEdit:hover, QPlainTextEdit:hover, QSpinBox:hover {
                    background-color: rgba(255, 255, 255, 0.08);
                    border-color: rgba(255, 255, 255, 0.16);
                }
                QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {
                    background-color: rgba(5, 8, 15, 0.62);
                    border-color: rgba(56, 189, 248, 0.55);
                }
                QComboBox {
                    background-color: rgba(255, 255, 255, 0.05);
                    color: #F1F5F9;
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 10px;
                    padding: 7px 30px 7px 12px;
                    font-size: 12.5px;
                }
                QComboBox:hover { background-color: rgba(255, 255, 255, 0.09); border-color: rgba(56, 189, 248, 0.42); }
                QComboBox:focus, QComboBox:on { background-color: rgba(8, 13, 24, 0.78); border-color: rgba(56, 189, 248, 0.62); }
                QComboBox::drop-down { border: none; background: transparent; width: 26px; }
                QComboBox::down-arrow { image: none; border: none; }
                QComboBox QAbstractItemView {
                    background-color: #0E1624;
                    color: #F1F5F9;
                    border: 1px solid rgba(56, 189, 248, 0.35);
                    border-radius: 10px;
                    padding: 4px;
                    outline: none;
                    selection-background-color: rgba(56, 189, 248, 0.22);
                    selection-color: #FFFFFF;
                }
                QComboBox QAbstractItemView::item { padding: 7px 10px; border-radius: 6px; min-height: 22px; }
                QCheckBox, QRadioButton { color: #E2E8F0; font-size: 12.5px; spacing: 10px; padding: 3px 0px; background: transparent; outline: none; }
                QScrollBar:vertical { background: transparent; width: 5px; margin: 4px 0; }
                QScrollBar::handle:vertical { background: rgba(255, 255, 255, 0.14); border-radius: 2px; min-height: 24px; }
                QScrollBar::handle:vertical:hover { background: rgba(56, 189, 248, 0.45); }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
            """)
            muted_css = "color: rgba(203, 213, 225, 0.60); font-size: 11.5px;"
            detail_css = "color: rgba(203, 213, 225, 0.62); font-size: 13px;"
            meta_k_css = "color: rgba(203, 213, 225, 0.48); font-size: 11.5px;"
            meta_v_css = "color: rgba(226, 232, 240, 0.88); font-size: 11.5px; font-weight: 600;"
            gov_short_css = "color: rgba(251, 191, 36, 0.86); font-size: 11px;"
            gov_box_css = (
                "color: rgba(253, 224, 71, 0.90); font-size: 11.5px; "
                "background-color: rgba(245, 158, 11, 0.09); border-radius: 10px; padding: 10px 12px;"
            )
            admin_css = "color: #FCD34D; font-size: 12px;"
        else:
            self.setStyleSheet("""
                QMainWindow { background: transparent; }
                QLabel { color: #0F172A; font-family: 'Segoe UI'; background: transparent; }
                QFrame#NavPillIndicator {
                    background-color: rgba(14, 165, 233, 0.16);
                    border: 1px solid rgba(2, 132, 199, 0.42);
                    border-radius: 13px;
                }
                QPushButton#DockTabBtn {
                    background: transparent;
                    border: none;
                    color: rgba(51, 65, 85, 0.68);
                    font-family: 'Segoe UI';
                    font-size: 13px;
                    font-weight: 500;
                    border-radius: 13px;
                }
                QPushButton#DockTabBtn:hover { color: #0F172A; background-color: rgba(15, 23, 42, 0.05); }
                QPushButton#DockTabBtn[active="true"] { color: #0369A1; font-weight: 600; }
                QPushButton#PrimaryBtn {
                    background-color: #0284C7;
                    color: #FFFFFF;
                    border: none;
                    border-radius: 10px;
                    padding: 8px 16px;
                    font-weight: 600;
                    font-size: 12.5px;
                }
                QPushButton#PrimaryBtn:hover { background-color: #0369A1; }
                QPushButton#PrimaryBtn:disabled { background-color: rgba(15, 23, 42, 0.08); color: rgba(100, 116, 139, 0.55); }
                QPushButton#SecondaryBtn {
                    background-color: rgba(15, 23, 42, 0.055);
                    color: #1E293B;
                    border: 1px solid transparent;
                    border-radius: 10px;
                    padding: 7px 14px;
                    font-size: 12px;
                }
                QPushButton#SecondaryBtn:hover {
                    background-color: rgba(14, 165, 233, 0.14);
                    border-color: rgba(2, 132, 199, 0.40);
                    color: #0F172A;
                }
                QLineEdit, QPlainTextEdit, QSpinBox {
                    background-color: rgba(15, 23, 42, 0.045);
                    color: #0F172A;
                    border: 1px solid rgba(15, 23, 42, 0.10);
                    border-radius: 10px;
                    padding: 7px 12px;
                    font-size: 12.5px;
                }
                QLineEdit:hover, QPlainTextEdit:hover, QSpinBox:hover {
                    background-color: rgba(15, 23, 42, 0.075);
                    border-color: rgba(15, 23, 42, 0.18);
                }
                QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {
                    background-color: rgba(255, 255, 255, 0.88);
                    border-color: rgba(2, 132, 199, 0.65);
                }
                QComboBox {
                    background-color: rgba(15, 23, 42, 0.045);
                    color: #0F172A;
                    border: 1px solid rgba(15, 23, 42, 0.10);
                    border-radius: 10px;
                    padding: 7px 30px 7px 12px;
                    font-size: 12.5px;
                }
                QComboBox:hover { background-color: rgba(15, 23, 42, 0.08); border-color: rgba(2, 132, 199, 0.45); }
                QComboBox:focus, QComboBox:on { background-color: rgba(255, 255, 255, 0.90); border-color: rgba(2, 132, 199, 0.65); }
                QComboBox::drop-down { border: none; background: transparent; width: 26px; }
                QComboBox::down-arrow { image: none; border: none; }
                QComboBox QAbstractItemView {
                    background-color: #F8FAFC;
                    color: #0F172A;
                    border: 1px solid rgba(2, 132, 199, 0.35);
                    border-radius: 10px;
                    padding: 4px;
                    outline: none;
                    selection-background-color: rgba(14, 165, 233, 0.18);
                    selection-color: #0369A1;
                }
                QComboBox QAbstractItemView::item { padding: 7px 10px; border-radius: 6px; min-height: 22px; }
                QCheckBox, QRadioButton { color: #1E293B; font-size: 12.5px; spacing: 10px; padding: 3px 0px; background: transparent; outline: none; }
                QScrollBar:vertical { background: transparent; width: 5px; margin: 4px 0; }
                QScrollBar::handle:vertical { background: rgba(15, 23, 42, 0.18); border-radius: 2px; min-height: 24px; }
                QScrollBar::handle:vertical:hover { background: rgba(2, 132, 199, 0.55); }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
            """)
            muted_css = "color: rgba(71, 85, 105, 0.82); font-size: 11.5px;"
            detail_css = "color: rgba(51, 65, 85, 0.82); font-size: 13px;"
            meta_k_css = "color: rgba(71, 85, 105, 0.72); font-size: 11.5px;"
            meta_v_css = "color: #0F172A; font-size: 11.5px; font-weight: 600;"
            gov_short_css = "color: #B45309; font-size: 11px;"
            gov_box_css = (
                "color: #92400E; font-size: 11.5px; "
                "background-color: rgba(245, 158, 11, 0.14); border-radius: 10px; padding: 10px 12px;"
            )
            admin_css = "color: #B45309; font-size: 12px; font-weight: 500;"

        self.canvas.set_dark_mode(is_dark)
        self.title_bar.set_dark_mode(is_dark)
        self.power_btn.set_dark_mode(is_dark)
        self.edge_alert.set_dark_mode(is_dark)
        self.cmb_presets.set_dark_mode(is_dark)
        self.cmb_github_source.set_dark_mode(is_dark)

        for div in self._dividers:
            div.set_dark_mode(is_dark)

        self.lbl_status_detail.setStyleSheet(detail_css)
        self.lbl_meta_profile_key.setStyleSheet(meta_k_css)
        self.lbl_summary_preset.setStyleSheet(meta_v_css)
        self.lbl_meta_scope_key.setStyleSheet(meta_k_css)
        self.lbl_summary_scope.setStyleSheet(meta_v_css)
        self.lbl_lists_preset.setStyleSheet(muted_css)
        self.lbl_lists_args.setStyleSheet(muted_css)
        self.lbl_gov_short.setStyleSheet(gov_short_css)
        self.lbl_core_desc.setStyleSheet(muted_css)
        self.lbl_core_repo.setStyleSheet("font-size: 12px; font-weight: 600;")
        self.lbl_core_dir.setStyleSheet("font-size: 12px; font-weight: 600;")
        self.lbl_gov_warning.setStyleSheet(gov_box_css)
        self.lbl_port.setStyleSheet(muted_css)
        self.lbl_log_title.setStyleSheet(muted_css)

        if hasattr(self, "lbl_admin_warn"):
            self.lbl_admin_warn.setStyleSheet(admin_css)

        self._refresh_mirrored_selectors()
        self._refresh_core_status()
        self._refresh_web_status_label()

        if self.isVisible():
            apply_windows_glass_backdrop(int(self.winId()), is_dark)

        self.theme_changed.emit(self.config.theme)

    def _refresh_mirrored_selectors(self) -> None:
        is_dark = self._is_dark
        self.sel_language.configure(
            current_val=self.config.language,
            current_lbl=self._tr("lang_curr"),
            alt_val="en" if self.config.language == "tr" else "tr",
            alt_lbl=self._tr("lang_alt"),
            is_dark=is_dark,
        )

        curr_theme = self.config.theme
        alt_theme = "light" if curr_theme == "dark" else "dark"
        curr_theme_lbl = self._tr("theme_dark") if curr_theme == "dark" else self._tr("theme_light")
        alt_theme_lbl = self._tr("theme_light") if curr_theme == "dark" else self._tr("theme_dark")
        self.sel_theme.configure(
            current_val=curr_theme,
            current_lbl=curr_theme_lbl,
            alt_val=alt_theme,
            alt_lbl=alt_theme_lbl,
            is_dark=is_dark,
        )

    def _build_ui(self) -> None:
        self._dividers: list[HairlineDivider] = []
        self.canvas = GlassCanvas()
        self.setCentralWidget(self.canvas)

        outer_layout = QVBoxLayout(self.canvas)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        self.title_bar = CustomTitleBar(self.canvas)
        self.title_bar.btn_minimize.clicked.connect(self.showMinimized)
        self.title_bar.btn_close.clicked.connect(self.close)
        self.lbl_header_version = self.title_bar.lbl_version
        outer_layout.addWidget(self.title_bar)

        body = QWidget(self.canvas)
        root = QVBoxLayout(body)
        root.setContentsMargins(20, 4, 20, 14)
        root.setSpacing(10)

        d_top = HairlineDivider()
        self._dividers.append(d_top)
        root.addWidget(d_top)

        self.page_stack = SlidingPageStack()
        self.page_stack.add_page(self._build_dashboard_page())
        self.page_stack.add_page(self._build_lists_page())
        self.page_stack.add_page(self._build_core_page())
        self.page_stack.add_page(self._build_settings_page())
        root.addWidget(self.page_stack, 1)

        if not is_user_admin():
            ab_lay = QHBoxLayout()
            ab_lay.setContentsMargins(0, 2, 0, 2)
            ab_lay.addStretch()
            self.lbl_admin_warn = QLabel(self._tr("admin_warn"))
            self.btn_elevate = QPushButton(self._tr("run_as_admin"))
            self.btn_elevate.setObjectName("SecondaryBtn")
            self.btn_elevate.clicked.connect(self._relaunch_as_admin)
            ab_lay.addWidget(self.lbl_admin_warn)
            ab_lay.addSpacing(10)
            ab_lay.addWidget(self.btn_elevate)
            ab_lay.addStretch()
            root.addLayout(ab_lay)

        d_bot = HairlineDivider()
        self._dividers.append(d_bot)
        root.addWidget(d_bot)

        self.bottom_nav = FloatingBottomNav([
            self._tr("tab_home"),
            self._tr("tab_lists"),
            self._tr("tab_core"),
            self._tr("tab_settings"),
        ])
        self.bottom_nav.tab_selected.connect(self._on_tab_selected)
        root.addWidget(self.bottom_nav)

        outer_layout.addWidget(body, 1)

        self.edge_alert = GlassEdgeAlert(self.canvas)
        self.canvas.resized.connect(self.edge_alert.reposition)

    def _on_tab_selected(self, index: int) -> None:
        self.sel_language.close_drawer(animate=False)
        self.sel_theme.close_drawer(animate=False)
        self.canvas.set_active_tab(index)
        self.page_stack.switch_to(index)

    def show_glass_alert(self, title: str, message: str, level: str = "info") -> None:
        btn_label = self._tr("alert_close") if level == "info" else self._tr("alert_ok")
        self.edge_alert.show_alert(title, message, level, btn_label=btn_label)

    # --- 0. SEKME: GENEL BAKIŞ ---
    def _build_dashboard_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 6, 0, 6)
        lay.setSpacing(6)
        lay.addStretch()

        self.power_btn = RadarPowerButton()
        self.power_btn.clicked.connect(self._toggle_connection)
        lay.addWidget(self.power_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.lbl_status_title = QLabel("")
        self.lbl_status_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_status_title.setStyleSheet("font-size: 21px; font-weight: 600; margin-top: 2px;")
        lay.addWidget(self.lbl_status_title)

        self.lbl_status_detail = QLabel("")
        self.lbl_status_detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.lbl_status_detail)

        self.pause_row = QWidget()
        pr_lay = QHBoxLayout(self.pause_row)
        pr_lay.setContentsMargins(0, 12, 0, 0)
        pr_lay.setSpacing(8)
        pr_lay.addStretch()

        self.btn_p15 = QPushButton("")
        self.btn_p15.setObjectName("SecondaryBtn")
        self.btn_p15.clicked.connect(lambda: self.engine.pause(15))

        self.btn_p60 = QPushButton("")
        self.btn_p60.setObjectName("SecondaryBtn")
        self.btn_p60.clicked.connect(lambda: self.engine.pause(60))

        self.btn_pman = QPushButton("")
        self.btn_pman.setObjectName("SecondaryBtn")
        self.btn_pman.clicked.connect(lambda: self.engine.pause(None))

        pr_lay.addWidget(self.btn_p15)
        pr_lay.addWidget(self.btn_p60)
        pr_lay.addWidget(self.btn_pman)
        pr_lay.addStretch()
        self.pause_row.hide()
        lay.addWidget(self.pause_row)

        self.btn_resume_now = QPushButton("")
        self.btn_resume_now.setObjectName("PrimaryBtn")
        self.btn_resume_now.clicked.connect(self._start_engine_from_ui)
        self.btn_resume_now.hide()
        lay.addSpacing(10)
        lay.addWidget(self.btn_resume_now, alignment=Qt.AlignmentFlag.AlignCenter)

        lay.addStretch()

        self.meta_widget = QWidget()
        meta_row = QHBoxLayout(self.meta_widget)
        meta_row.setContentsMargins(4, 0, 4, 2)

        self.lbl_meta_profile_key = QLabel("")
        self.lbl_summary_preset = QLabel(self.config.selected_preset_name)
        self.lbl_meta_scope_key = QLabel("")
        self.lbl_summary_scope = QLabel("")

        meta_row.addWidget(self.lbl_meta_profile_key)
        meta_row.addSpacing(4)
        meta_row.addWidget(self.lbl_summary_preset)
        meta_row.addStretch()
        meta_row.addWidget(self.lbl_meta_scope_key)
        meta_row.addSpacing(4)
        meta_row.addWidget(self.lbl_summary_scope)
        self.meta_widget.hide()
        lay.addWidget(self.meta_widget)
        return page

    # --- 1. SEKME: LISTELER & PROFİLLER ---
    def _build_lists_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(2, 6, 2, 6)
        lay.setSpacing(8)

        self.lbl_lists_title = QLabel("")
        self.lbl_lists_title.setStyleSheet("font-size: 16px; font-weight: 600;")
        lay.addWidget(self.lbl_lists_title)

        self.lbl_lists_preset = QLabel("")
        lay.addWidget(self.lbl_lists_preset)

        self.cmb_presets = GlassComboBox()
        self._presets = [
            (
                "Standart Mod (-5 + TTL 5)",
                "-5 --set-ttl 5 --dns-addr 77.88.8.8 --dns-port 1253 --dnsv6-addr 2a02:6b8::feed:0ff --dnsv6-port 1253",
            ),
            (
                "Alternatif Mod (-9)",
                "-9 --dns-addr 77.88.8.8 --dns-port 1253 --dnsv6-addr 2a02:6b8::feed:0ff --dnsv6-port 1253",
            ),
            ("Hafif Mod (TTL 5)", "--set-ttl 5"),
            ("Temel Mod (-5)", "-5"),
        ]
        for name, args in self._presets:
            self.cmb_presets.addItem(name, args)
        self.cmb_presets.currentIndexChanged.connect(self._on_preset_changed)
        lay.addWidget(self.cmb_presets)

        self.lbl_lists_args = QLabel("")
        lay.addWidget(self.lbl_lists_args)

        self.txt_arguments = QLineEdit()
        self.txt_arguments.setStyleSheet("font-family: Consolas, monospace;")
        self.txt_arguments.textEdited.connect(self._on_arguments_edited)
        lay.addWidget(self.txt_arguments)

        mode_row = QHBoxLayout()
        self.rb_all_traffic = QRadioButton("")
        self.rb_blacklist_only = QRadioButton("")
        self.rb_all_traffic.toggled.connect(self._on_filter_mode_changed)
        mode_row.addWidget(self.rb_all_traffic)
        mode_row.addWidget(self.rb_blacklist_only)
        mode_row.addStretch()
        lay.addLayout(mode_row)

        self.lbl_gov_short = QLabel("")
        self.lbl_gov_short.setWordWrap(True)
        lay.addWidget(self.lbl_gov_short)

        self.txt_blacklist = QPlainTextEdit()
        self.txt_blacklist.setStyleSheet("font-family: Consolas, monospace; font-size: 12.5px;")
        lay.addWidget(self.txt_blacklist, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_import = QPushButton("")
        self.btn_import.setObjectName("SecondaryBtn")
        self.btn_import.clicked.connect(self._import_blacklist_file)

        self.btn_save_lists = QPushButton("")
        self.btn_save_lists.setObjectName("PrimaryBtn")
        self.btn_save_lists.clicked.connect(self._save_lists_and_profile)

        btn_row.addWidget(self.btn_import)
        btn_row.addWidget(self.btn_save_lists)
        lay.addLayout(btn_row)
        return page

    # --- 2. SEKME: ÇEKİRDEK & GITHUB ---
    def _build_core_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(2, 6, 2, 6)
        lay.setSpacing(12)

        self.lbl_core_title = QLabel("")
        self.lbl_core_title.setStyleSheet("font-size: 16px; font-weight: 600;")
        lay.addWidget(self.lbl_core_title)

        self.lbl_core_desc = QLabel("")
        self.lbl_core_desc.setWordWrap(True)
        lay.addWidget(self.lbl_core_desc)

        d1 = HairlineDivider()
        self._dividers.append(d1)
        lay.addWidget(d1)

        self.lbl_core_repo = QLabel("")
        lay.addWidget(self.lbl_core_repo)

        gh_row = QHBoxLayout()
        self.cmb_github_source = GlassComboBox()
        self.cmb_github_source.addItem("", "cagritaskn/GoodbyeDPI-Turkey")
        self.cmb_github_source.addItem("", "ValdikSS/GoodbyeDPI")
        self.cmb_github_source.addItem("", "custom")
        self.cmb_github_source.currentIndexChanged.connect(self._on_github_source_changed)

        self.btn_download_gh = QPushButton("")
        self.btn_download_gh.setObjectName("PrimaryBtn")
        self.btn_download_gh.clicked.connect(self._download_from_github)
        gh_row.addWidget(self.cmb_github_source, 1)
        gh_row.addWidget(self.btn_download_gh)
        lay.addLayout(gh_row)

        self.txt_github_repo = QLineEdit()
        self.txt_github_repo.setPlaceholderText("owner/repo")
        self.txt_github_repo.hide()
        lay.addWidget(self.txt_github_repo)

        d2 = HairlineDivider()
        self._dividers.append(d2)
        lay.addWidget(d2)

        self.lbl_core_dir = QLabel("")
        lay.addWidget(self.lbl_core_dir)

        dir_row = QHBoxLayout()
        self.txt_core_dir = QLineEdit()
        self.txt_core_dir.setReadOnly(True)
        self.btn_browse = QPushButton("")
        self.btn_browse.setObjectName("SecondaryBtn")
        self.btn_browse.clicked.connect(self._browse_core_dir)
        dir_row.addWidget(self.txt_core_dir, 1)
        dir_row.addWidget(self.btn_browse)
        lay.addLayout(dir_row)

        d3 = HairlineDivider()
        self._dividers.append(d3)
        lay.addWidget(d3)

        self.lbl_core_status = QLabel("")
        self.lbl_core_status.setWordWrap(True)
        lay.addWidget(self.lbl_core_status)

        self.lbl_gov_warning = QLabel("")
        self.lbl_gov_warning.setWordWrap(True)
        lay.addWidget(self.lbl_gov_warning)

        lay.addStretch()
        return page

    # --- 3. SEKME: AYARLAR, WEB PORT & GÜNLÜK ---
    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(2, 4, 2, 4)
        lay.setSpacing(7)

        self.lbl_settings_title = QLabel("")
        self.lbl_settings_title.setStyleSheet("font-size: 16px; font-weight: 600;")
        lay.addWidget(self.lbl_settings_title)

        lang_row = QHBoxLayout()
        self.lbl_lang = QLabel("")
        self.lbl_lang.setStyleSheet("font-size: 12.5px;")
        self.sel_language = MirroredFlipSelect(width=136)
        self.sel_language.value_changed.connect(self._on_language_selected)
        lang_row.addWidget(self.lbl_lang)
        lang_row.addStretch()
        lang_row.addWidget(self.sel_language)
        lay.addLayout(lang_row)

        theme_row = QHBoxLayout()
        self.lbl_theme = QLabel("")
        self.lbl_theme.setStyleSheet("font-size: 12.5px;")
        self.sel_theme = MirroredFlipSelect(width=136)
        self.sel_theme.value_changed.connect(self._on_theme_selected)
        theme_row.addWidget(self.lbl_theme)
        theme_row.addStretch()
        theme_row.addWidget(self.sel_theme)
        lay.addLayout(theme_row)

        self.chk_startup = QCheckBox("")
        self.chk_startup.clicked.connect(self._on_startup_toggled)

        self.chk_auto_connect = QCheckBox("")
        self.chk_auto_connect.toggled.connect(self._on_general_options_changed)

        self.chk_minimize_tray = QCheckBox("")
        self.chk_minimize_tray.toggled.connect(self._on_general_options_changed)

        lay.addWidget(self.chk_startup)
        lay.addWidget(self.chk_auto_connect)
        lay.addWidget(self.chk_minimize_tray)

        d_s1 = HairlineDivider()
        self._dividers.append(d_s1)
        lay.addWidget(d_s1)

        top_web = QHBoxLayout()
        self.chk_web_enabled = QCheckBox("")
        self.chk_web_enabled.setStyleSheet("font-weight: 600;")
        self.chk_web_enabled.toggled.connect(self._on_web_settings_changed)

        self.lbl_port = QLabel("")
        self.spin_web_port = QSpinBox()
        self.spin_web_port.setRange(1024, 65535)
        self.spin_web_port.setValue(8080)
        self.spin_web_port.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.spin_web_port.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.spin_web_port.setFixedWidth(74)
        self.spin_web_port.valueChanged.connect(self._on_web_settings_changed)

        top_web.addWidget(self.chk_web_enabled)
        top_web.addStretch()
        top_web.addWidget(self.lbl_port)
        top_web.addSpacing(6)
        top_web.addWidget(self.spin_web_port)
        lay.addLayout(top_web)

        bot_web = QHBoxLayout()
        self.chk_web_lan = QCheckBox("")
        self.chk_web_lan.toggled.connect(self._on_web_settings_changed)
        self.btn_open_web = QPushButton("")
        self.btn_open_web.setObjectName("SecondaryBtn")
        self.btn_open_web.clicked.connect(self._open_web_panel)
        bot_web.addWidget(self.chk_web_lan)
        bot_web.addStretch()
        bot_web.addWidget(self.btn_open_web)
        lay.addLayout(bot_web)

        self.lbl_web_url = QLabel("")
        self.lbl_web_url.mousePressEvent = self._on_web_url_clicked
        lay.addWidget(self.lbl_web_url)

        d_s2 = HairlineDivider()
        self._dividers.append(d_s2)
        lay.addWidget(d_s2)

        log_hdr = QHBoxLayout()
        self.lbl_log_title = QLabel("")
        self.btn_clr = QPushButton("")
        self.btn_clr.setObjectName("SecondaryBtn")
        self.btn_clr.clicked.connect(self._clear_logs)
        log_hdr.addWidget(self.lbl_log_title)
        log_hdr.addStretch()
        log_hdr.addWidget(self.btn_clr)
        lay.addLayout(log_hdr)

        self.txt_logs = QPlainTextEdit()
        self.txt_logs.setReadOnly(True)
        self.txt_logs.setStyleSheet("font-family: Consolas, monospace; font-size: 11.5px;")
        lay.addWidget(self.txt_logs, 1)
        return page

    # --- DİL & TEMA GÜNCELLEME ---
    def _apply_language(self, lang: str) -> None:
        self.config.language = lang if lang in ("tr", "en") else "tr"
        self.power_btn.set_language(self.config.language)

        self.title_bar.lbl_core_prefix.setText(self._tr("core_label"))
        ver = self.config.installed_core_version
        if not ver or ver in ("Yüklü değil", "Not installed"):
            self.lbl_header_version.setText(self._tr("not_installed"))
        elif ver in ("Lokal Klasör", "Local Folder"):
            self.lbl_header_version.setText(self._tr("local_folder"))
        else:
            self.lbl_header_version.setText(ver)

        if hasattr(self, "lbl_admin_warn"):
            self.lbl_admin_warn.setText(self._tr("admin_warn"))
            self.btn_elevate.setText(self._tr("run_as_admin"))

        self.bottom_nav.set_labels([
            self._tr("tab_home"),
            self._tr("tab_lists"),
            self._tr("tab_core"),
            self._tr("tab_settings"),
        ])

        self.btn_p15.setText(self._tr("pause_15"))
        self.btn_p60.setText(self._tr("pause_60"))
        self.btn_pman.setText(self._tr("pause_manual"))
        self.btn_resume_now.setText(self._tr("resume_now"))
        self.lbl_meta_profile_key.setText(self._tr("meta_profile"))
        self.lbl_meta_scope_key.setText(self._tr("meta_scope"))
        self._update_scope_summary()

        if self.config.selected_preset_name in ("Özel Profil", "Custom Profile"):
            self.config.selected_preset_name = self._tr("custom_preset")
            self.lbl_summary_preset.setText(self.config.selected_preset_name)

        self.lbl_lists_title.setText(self._tr("lists_title"))
        self.lbl_lists_preset.setText(self._tr("lists_preset_lbl"))
        self.lbl_lists_args.setText(self._tr("lists_args_lbl"))
        self.rb_all_traffic.setText(self._tr("rb_all"))
        self.rb_blacklist_only.setText(self._tr("rb_bl"))
        self.lbl_gov_short.setText(self._tr("gov_short_note"))
        self.btn_import.setText(self._tr("btn_import"))
        self.btn_save_lists.setText(self._tr("btn_save_lists"))

        self.lbl_core_title.setText(self._tr("core_title"))
        self.lbl_core_desc.setText(self._tr("core_desc"))
        self.lbl_core_repo.setText(self._tr("core_source_lbl"))
        self.cmb_github_source.setItemText(0, self._tr("src_tr"))
        self.cmb_github_source.setItemText(1, self._tr("src_global"))
        self.cmb_github_source.setItemText(2, self._tr("src_custom"))
        self.btn_download_gh.setText(self._tr("btn_download"))
        self.lbl_core_dir.setText(self._tr("core_dir_lbl"))
        self.btn_browse.setText(self._tr("btn_browse"))
        self.lbl_gov_warning.setText(self._tr("gov_warning"))

        self.lbl_settings_title.setText(self._tr("settings_title"))
        self.lbl_lang.setText(self._tr("lang_label"))
        self.lbl_theme.setText(self._tr("theme_label"))
        self.chk_startup.setText(self._tr("chk_startup"))
        self.chk_auto_connect.setText(self._tr("chk_autoconnect"))
        self.chk_minimize_tray.setText(self._tr("chk_tray"))
        self.chk_web_enabled.setText(self._tr("chk_web"))
        self.lbl_port.setText(self._tr("port_label"))
        self.chk_web_lan.setText(self._tr("chk_lan"))
        self.btn_open_web.setText(self._tr("btn_open_web"))
        self.lbl_log_title.setText(self._tr("log_title"))
        self.btn_clr.setText(self._tr("btn_clear"))

        self._refresh_mirrored_selectors()
        self._refresh_core_status()
        self._refresh_web_status_label()
        self._on_engine_state_changed(self.engine.state)
        self.language_changed.emit(self.config.language)

    def _on_language_selected(self, lang: str) -> None:
        if lang == self.config.language:
            return
        self.config.language = lang
        self.config.save()
        self._apply_language(lang)

    def _on_theme_selected(self, theme: str) -> None:
        if theme == self.config.theme:
            return
        self.config.theme = theme
        self.config.save()
        self._apply_theme(theme)

    def _on_github_source_changed(self, index: int) -> None:
        val = self.cmb_github_source.itemData(index)
        if val == "custom":
            self.txt_github_repo.show()
        else:
            self.txt_github_repo.hide()
            self.txt_github_repo.setText(val)
            if not self._is_initializing:
                self.config.github_repo = val
                self.config.save()

    # --- DURUM VE OLAY YÖNETİMİ ---
    def _load_config_to_ui(self) -> None:
        repo = self.config.github_repo or "cagritaskn/GoodbyeDPI-Turkey"
        self.txt_github_repo.setText(repo)
        if repo == "cagritaskn/GoodbyeDPI-Turkey":
            self.cmb_github_source.setCurrentIndex(0)
            self.txt_github_repo.hide()
        elif repo == "ValdikSS/GoodbyeDPI":
            self.cmb_github_source.setCurrentIndex(1)
            self.txt_github_repo.hide()
        else:
            self.cmb_github_source.setCurrentIndex(2)
            self.txt_github_repo.show()

        self.txt_core_dir.setText(self.config.core_directory)
        self.txt_arguments.setText(self.config.custom_arguments)

        legacy_map = {
            "Türkiye (Genel / TürkNet)": "Standart Mod (-5 + TTL 5)",
            "Superonline / Alternatif Mod (-9)": "Alternatif Mod (-9)",
            "Hafif Mod (Yalnızca TTL 5)": "Hafif Mod (TTL 5)",
            "Standart Global (-5)": "Temel Mod (-5)",
        }
        if self.config.selected_preset_name in legacy_map:
            self.config.selected_preset_name = legacy_map[self.config.selected_preset_name]
            self.config.save()

        matched_index = -1
        for i in range(self.cmb_presets.count()):
            if self.cmb_presets.itemText(i) == self.config.selected_preset_name:
                matched_index = i
                break

        if matched_index >= 0:
            self.cmb_presets.setCurrentIndex(matched_index)
        self.lbl_summary_preset.setText(self.config.selected_preset_name)

        self.rb_all_traffic.setChecked(self.config.filter_mode != "blacklist")
        self.rb_blacklist_only.setChecked(self.config.filter_mode == "blacklist")
        self._update_scope_summary()

        bl_path = Path(self.config.blacklist_file_path)
        if bl_path.exists():
            self.txt_blacklist.setPlainText(bl_path.read_text(encoding="utf-8"))

        self.chk_startup.setChecked(is_startup_enabled())
        self.chk_auto_connect.setChecked(self.config.auto_connect_on_launch)
        self.chk_minimize_tray.setChecked(self.config.minimize_to_tray_on_close)

        self.chk_web_enabled.setChecked(self.config.web_enabled)
        self.spin_web_port.setValue(self.config.web_port or 8080)
        self.chk_web_lan.setChecked(self.config.web_allow_lan)

    def _refresh_core_status(self) -> None:
        ok, msg = validate_core_directory(self.config.core_directory)
        self.power_btn.set_core_missing(not ok)
        self.canvas.set_core_missing(not ok)

        if ok:
            self.lbl_core_status.setText(
                self._tr("core_ready").format(path=self.config.core_directory)
            )
            ok_col = "#34D399" if self._is_dark else "#059669"
            self.lbl_core_status.setStyleSheet(f"color: {ok_col}; font-size: 12.5px; font-weight: 500;")
            if self.engine.state == EngineState.DISCONNECTED:
                self.lbl_status_title.setText(self._tr("st_off_title"))
                self.lbl_status_detail.setText(self._tr("st_off_desc"))
        else:
            if not self.config.core_directory or not os.path.isdir(self.config.core_directory):
                status_msg = self._tr("core_not_found")
            else:
                detail = msg.replace("Eksik dosyalar:", "").strip().rstrip(".")
                status_msg = self._tr("core_missing_files").format(detail=detail)

            err_col = "#F87171" if self._is_dark else "#DC2626"
            self.lbl_core_status.setText(status_msg)
            self.lbl_core_status.setStyleSheet(f"color: {err_col}; font-size: 12.5px;")
            if self.engine.state == EngineState.DISCONNECTED:
                self.lbl_status_title.setText(self._tr("st_missing_title"))
                self.lbl_status_detail.setText(self._tr("st_missing_desc"))

    def _refresh_web_status_label(self) -> None:
        if self.web_server.is_running:
            url_col = "#38BDF8" if self._is_dark else "#0284C7"
            self.lbl_web_url.setText(self._tr("web_on").format(url=self.web_server.bound_url))
            self.lbl_web_url.setStyleSheet(f"color: {url_col}; font-size: 12px; font-weight: 600;")
            self.lbl_web_url.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_open_web.setEnabled(True)
        else:
            muted_col = "rgba(203, 213, 225, 0.58)" if self._is_dark else "rgba(71, 85, 105, 0.78)"
            self.lbl_web_url.setText(self._tr("web_off"))
            self.lbl_web_url.setStyleSheet(f"color: {muted_col}; font-size: 11.5px;")
            self.lbl_web_url.unsetCursor()
            self.btn_open_web.setEnabled(False)

    def _on_web_url_clicked(self, event) -> None:
        if self.web_server.is_running and self.web_server.bound_url:
            QApplication.clipboard().setText(self.web_server.bound_url)
            self.show_glass_alert(
                self._tr("al_copied_t"),
                self._tr("al_copied_m").format(url=self.web_server.bound_url),
                level="info",
            )

    def _toggle_connection(self) -> None:
        if self.engine.state == EngineState.CONNECTED:
            self.engine.stop()
        else:
            self._start_engine_from_ui()

    def _start_engine_from_ui(self) -> None:
        if not is_user_admin():
            self._relaunch_as_admin()
            return
        ok, _ = validate_core_directory(self.config.core_directory)
        if not ok:
            self.bottom_nav.set_active_index(2, animate=True)
            self._on_tab_selected(2)
            self.btn_download_gh.setFocus()
            self.show_glass_alert(
                self._tr("al_core_missing_t"),
                self._tr("al_core_missing_m"),
                level="warning",
            )
            return
        started, err_msg = self.engine.start(self.config)
        if not started and self.isVisible():
            self.show_glass_alert(self._tr("al_start_err_t"), err_msg, level="error")

    def _auto_start_engine(self, retries: int = 0) -> None:
        if self.engine.state == EngineState.CONNECTED:
            return
        if not is_user_admin():
            return
        ok, _ = validate_core_directory(self.config.core_directory)
        if not ok:
            return
        started, _ = self.engine.start(self.config)
        if not started and retries > 0:
            QTimer.singleShot(3000, lambda: self._auto_start_engine(retries - 1))

    def _on_engine_state_changed(self, state: EngineState) -> None:
        self.power_btn.set_engine_state(state)
        self.canvas.set_ambient_state(state)

        if state == EngineState.CONNECTED:
            self.lbl_status_title.setText(self._tr("st_on_title"))
            self.lbl_status_detail.setText(self._tr("st_on_desc"))
            self.pause_row.show()
            self.btn_resume_now.hide()
            self.meta_widget.show()
        elif state == EngineState.PAUSED:
            self.lbl_status_title.setText(self._tr("st_pause_title"))
            if self.engine.remaining_pause_seconds <= 0:
                self.lbl_status_detail.setText(self._tr("st_pause_manual"))
            self.pause_row.hide()
            self.btn_resume_now.show()
            self.meta_widget.hide()
        else:
            ok, _ = validate_core_directory(self.config.core_directory)
            if ok:
                self.lbl_status_title.setText(self._tr("st_off_title"))
                self.lbl_status_detail.setText(self._tr("st_off_desc"))
            else:
                self.lbl_status_title.setText(self._tr("st_missing_title"))
                self.lbl_status_detail.setText(self._tr("st_missing_desc"))
            self.pause_row.hide()
            self.btn_resume_now.hide()
            self.meta_widget.hide()

    def _on_pause_tick(self, remaining_sec: int) -> None:
        h = remaining_sec // 3600
        m = (remaining_sec % 3600) // 60
        s = remaining_sec % 60
        self.lbl_status_detail.setText(
            self._tr("st_pause_timer").format(time=f"{h:02d}:{m:02d}:{s:02d}")
        )

    def _on_engine_log(self, line: str) -> None:
        self.txt_logs.appendPlainText(line)

    def _on_preset_changed(self, index: int) -> None:
        if self._is_initializing or index < 0:
            return
        name = self.cmb_presets.itemText(index)
        args = self.cmb_presets.itemData(index)
        self.txt_arguments.setText(args)
        self.config.selected_preset_name = name
        self.config.custom_arguments = args
        self.lbl_summary_preset.setText(name)
        self.config.save()

    def _on_arguments_edited(self, text: str) -> None:
        clean = text.strip()
        for i in range(self.cmb_presets.count()):
            if self.cmb_presets.itemData(i) == clean:
                self._is_initializing = True
                self.cmb_presets.setCurrentIndex(i)
                self._is_initializing = False
                self.config.selected_preset_name = self.cmb_presets.itemText(i)
                self.lbl_summary_preset.setText(self.config.selected_preset_name)
                return

        self.config.selected_preset_name = self._tr("custom_preset")
        self.lbl_summary_preset.setText(self.config.selected_preset_name)

    def _on_filter_mode_changed(self) -> None:
        if self._is_initializing:
            return
        self.config.filter_mode = "blacklist" if self.rb_blacklist_only.isChecked() else "all"
        self._update_scope_summary()
        self.config.save()

    def _update_scope_summary(self) -> None:
        is_bl = self.config.filter_mode == "blacklist"
        self.lbl_summary_scope.setText(
            self._tr("scope_blacklist") if is_bl else self._tr("scope_all")
        )
        self.lbl_gov_short.setVisible(not is_bl)

    def _import_blacklist_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            self._tr("dlg_bl_title"),
            "",
            self._tr("dlg_bl_filter"),
        )
        if file_path:
            self.txt_blacklist.setPlainText(Path(file_path).read_text(encoding="utf-8", errors="replace"))
            self.show_glass_alert(self._tr("al_imported_t"), Path(file_path).name, level="info")

    @staticmethod
    def _sanitize_domains(raw_text: str) -> str:
        seen: set[str] = set()
        cleaned: list[str] = []
        for line in raw_text.splitlines():
            dom = line.strip().lower()
            if not dom or dom.startswith("#"):
                continue
            for prefix in ("https://", "http://"):
                if dom.startswith(prefix):
                    dom = dom[len(prefix):]
            dom = dom.split("/")[0].split("?")[0].strip()
            if dom and dom not in seen:
                seen.add(dom)
                cleaned.append(dom)
        return "\n".join(cleaned) + ("\n" if cleaned else "")

    def _save_lists_and_profile(self) -> None:
        self.config.custom_arguments = self.txt_arguments.text().strip()
        sanitized_bl = self._sanitize_domains(self.txt_blacklist.toPlainText())
        self.txt_blacklist.setPlainText(sanitized_bl)
        self.config.ensure_default_blacklist()
        Path(self.config.blacklist_file_path).write_text(sanitized_bl, encoding="utf-8")
        self.config.save()

        if self.engine.state == EngineState.CONNECTED:
            self.engine.stop(persist_off=False)
            self.engine.start(self.config)

        self.show_glass_alert(
            self._tr("al_saved_t"),
            self._tr("al_saved_m"),
            level="success",
        )

    def _download_from_github(self) -> None:
        src_val = self.cmb_github_source.currentData()
        repo = self.txt_github_repo.text().strip() if src_val == "custom" else src_val
        self.config.github_repo = repo
        target_bin = str(get_app_dir() / "bin")

        self.btn_download_gh.setEnabled(False)
        self._download_worker = DownloadWorker(repo, target_bin)
        self._download_worker.status_updated.connect(self.lbl_core_status.setText)
        self._download_worker.finished_download.connect(self._on_github_download_finished)
        self._download_worker.start()

    def _on_github_download_finished(self, success: bool, result: str) -> None:
        self.btn_download_gh.setEnabled(True)
        if success:
            target_bin = str(get_app_dir() / "bin")
            self.config.core_directory = target_bin
            self.config.installed_core_version = result
            self.config.save()
            self.txt_core_dir.setText(target_bin)
            self.lbl_header_version.setText(result)
            self._refresh_core_status()

            if self.page_stack.current_index() == 2:
                QTimer.singleShot(650, lambda: (self.bottom_nav.set_active_index(0, True), self._on_tab_selected(0)))

            self.show_glass_alert(
                self._tr("al_dl_ok_t"),
                self._tr("al_dl_ok_m").format(ver=result),
                level="success",
            )
        else:
            self._refresh_core_status()
            self.show_glass_alert(self._tr("al_dl_err_t"), result, level="error")

    def _browse_core_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            self._tr("dlg_dir_title"),
        )
        if not folder:
            return

        ok, msg = validate_core_directory(folder)
        if not ok:
            self.show_glass_alert(self._tr("al_dir_warn_t"), msg, level="warning")
            return

        self.config.core_directory = folder
        self.config.installed_core_version = "Lokal Klasör"
        self.config.save()
        self.txt_core_dir.setText(folder)
        self.lbl_header_version.setText(self._tr("local_folder"))
        self._refresh_core_status()
        self.show_glass_alert(self._tr("al_dir_ok_t"), self._tr("al_dir_ok_m"), level="success")

    def _on_startup_toggled(self) -> None:
        wanted = self.chk_startup.isChecked()
        actual = set_startup(wanted)
        self.chk_startup.setChecked(actual)
        if wanted and not actual:
            self.show_glass_alert(
                self._tr("al_startup_err_t"),
                self._tr("al_startup_err_m"),
                level="warning",
            )

    def _on_general_options_changed(self) -> None:
        if self._is_initializing:
            return
        self.config.auto_connect_on_launch = self.chk_auto_connect.isChecked()
        self.config.minimize_to_tray_on_close = self.chk_minimize_tray.isChecked()
        self.config.save()

    def _on_web_settings_changed(self) -> None:
        if self._is_initializing:
            return
        self.config.web_enabled = self.chk_web_enabled.isChecked()
        self.config.web_port = self.spin_web_port.value()
        self.config.web_allow_lan = self.chk_web_lan.isChecked()
        self.config.save()

        if self.config.web_enabled:
            ok, info = self.web_server.start(self.config.web_port, self.config.web_allow_lan)
            if not ok:
                self.show_glass_alert(self._tr("al_web_err_t"), info, level="error")
                self._is_initializing = True
                self.chk_web_enabled.setChecked(False)
                self._is_initializing = False
                self.config.web_enabled = False
                self.config.save()
        else:
            self.web_server.stop()

        self._refresh_web_status_label()

    def _open_web_panel(self) -> None:
        if self.web_server.is_running and self.web_server.bound_url:
            webbrowser.open(self.web_server.bound_url)

    def _clear_logs(self) -> None:
        self.engine.clear_logs()
        self.txt_logs.clear()

    def _relaunch_as_admin(self) -> None:
        exe = str(get_executable_path())
        if is_compiled_app():
            params = ""
        else:
            script = str((Path(__file__).resolve().parent.parent / "main.py").resolve())
            params = f'"{script}"'
        ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
        if int(ret) > 32:
            self.explicit_exit()

    def restore_from_tray(self) -> None:
        self.show()
        if self.page_stack.current_index() != 0:
            self.bottom_nav.set_active_index(0, animate=False)
            self._on_tab_selected(0)
        self.setWindowState(
            (self.windowState() & ~Qt.WindowState.WindowMinimized) | Qt.WindowState.WindowActive
        )
        self.showNormal()
        self.raise_()
        self.activateWindow()
        if sys.platform == "win32":
            try:
                hwnd = int(self.winId())
                ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                ctypes.windll.user32.SetForegroundWindow(hwnd)
            except Exception:
                pass

    def explicit_exit(self) -> None:
        self._is_explicit_exit = True
        if hasattr(self, "tray_controller"):
            self.tray_controller.hide()
        self.web_server.stop()
        self.engine.close()
        QApplication.quit()

    def closeEvent(self, event) -> None:
        if not self._is_explicit_exit and self.config.minimize_to_tray_on_close:
            event.ignore()
            self.hide()
            if hasattr(self, "tray_controller"):
                self.tray_controller.notify_minimized()
            return

        if hasattr(self, "tray_controller"):
            self.tray_controller.hide()
        self.web_server.stop()
        self.engine.close()
        event.accept()