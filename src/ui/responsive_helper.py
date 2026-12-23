"""
Utilitas Tata Letak Responsif, DPI, dan Rendering Latar Belakang Skalabel KRONABEL.
Menjaga proporsionalitas antarmuka di berbagai resolusi (1280x720 - 1920x1080+),
Windows Display Scaling (100%, 125%, 150%, 175%), serta Windows Text Scaling.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QWidget


def get_screen_available_geometry(widget: Optional[QWidget] = None) -> QRect:
    """Mengembalikan area kerja layar (tanpa taskbar Windows) yang tersedia secara aman."""
    screen = None
    if widget is not None and hasattr(widget, "screen"):
        screen = widget.screen()
    if screen is None:
        screen = QApplication.primaryScreen()
    if screen is not None:
        return screen.availableGeometry()
    return QRect(0, 0, 1280, 720)


def fit_window_to_screen(
    window: QWidget,
    preferred_w: int,
    preferred_h: int,
    min_w: int,
    min_h: int,
    max_ratio: float = 0.94,
    center: bool = True,
    expand_to_hint: bool = False,
) -> tuple[int, int]:
    """
    Menyesuaikan ukuran minimum dan ukuran awal jendela terhadap area layar yang tersedia
    sehingga tidak pernah terpotong keluar layar pada resolusi rendah atau scaling Windows tinggi.
    """
    avail = get_screen_available_geometry(window)
    max_avail_w = max(320, int(avail.width() * max_ratio))
    max_avail_h = max(240, int(avail.height() * max_ratio))

    safe_min_w = min(min_w, max_avail_w)
    safe_min_h = min(min_h, max_avail_h)
    window.setMinimumSize(safe_min_w, safe_min_h)

    if expand_to_hint:
        hint = window.sizeHint()
        target_w = max(preferred_w, min(hint.width(), preferred_w + 48))
        target_h = max(preferred_h, min(hint.height(), preferred_h + 48))
    else:
        target_w = preferred_w
        target_h = preferred_h

    final_w = max(safe_min_w, min(target_w, max_avail_w))
    final_h = max(safe_min_h, min(target_h, max_avail_h))
    window.resize(final_w, final_h)

    if center:
        geo = window.frameGeometry()
        geo.moveCenter(avail.center())
        window.move(
            max(avail.left(), min(geo.left(), avail.right() - final_w + 1)),
            max(avail.top(), min(geo.top(), avail.bottom() - final_h + 1)),
        )
    return final_w, final_h


def clamp_window_to_screen(window: QWidget) -> None:
    """Memastikan jendela tetap berada di dalam area layar kerja yang terlihat."""
    avail = get_screen_available_geometry(window)
    geo = window.frameGeometry()
    x = max(avail.left(), min(geo.left(), max(avail.left(), avail.right() - geo.width() + 1)))
    y = max(avail.top(), min(geo.top(), max(avail.top(), avail.bottom() - geo.height() + 1)))
    if x != geo.left() or y != geo.top():
        window.move(x, y)


def elide_label_text(label: QLabel, text: str, max_width: int) -> None:
    """Memendekkan teks label dengan elipsis (...) jika melebihi max_width agar tidak bertabrakan."""
    if max_width <= 20 or len(text) <= 22:
        label.setText(text)
        label.setToolTip("")
        return
    label.ensurePolished()
    fm = QFontMetrics(label.font())
    elided = fm.elidedText(text, Qt.TextElideMode.ElideRight, max_width)
    label.setText(elided)
    label.setToolTip(text if elided != text else "")


class _ScaledBackgroundMixin:
    """Mixin rendering latar belakang gambar yang skalabel & presisi DPI dengan klip sudut membulat."""

    def _init_bg_mixin(self) -> None:
        self._bg_pixmap: Optional[QPixmap] = None
        self._bg_path: str = ""
        self._bg_radius: float = 10.0
        self._bg_mode: str = "cover"  # 'cover', 'stretch', 'bottom_left'
        self._bg_fallback_color: QColor = QColor("#052c20")

    def set_scaled_background(
        self,
        image_path: str = "",
        border_radius: float = 10.0,
        mode: str = "cover",
        fallback_color: str = "#052c20",
    ) -> None:
        self._bg_radius = float(border_radius)
        self._bg_mode = mode
        self._bg_fallback_color = QColor(fallback_color)
        if image_path and Path(image_path).exists():
            if image_path != self._bg_path or self._bg_pixmap is None:
                pix = QPixmap(image_path)
                self._bg_pixmap = pix if not pix.isNull() else None
                self._bg_path = image_path
        else:
            self._bg_pixmap = None
            self._bg_path = ""
        self.update()

    def _paint_scaled_bg(self, rect: QRect) -> None:
        if rect.width() <= 0 or rect.height() <= 0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), self._bg_radius, self._bg_radius)
        painter.setClipPath(path)

        painter.fillRect(rect, self._bg_fallback_color)

        if self._bg_pixmap is not None and not self._bg_pixmap.isNull():
            dpr = max(1.0, float(self.devicePixelRatioF()))
            if self._bg_mode == "stretch":
                target_size = QSize(int(rect.width() * dpr), int(rect.height() * dpr))
                scaled = self._bg_pixmap.scaled(
                    target_size,
                    Qt.AspectRatioMode.IgnoreAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                scaled.setDevicePixelRatio(dpr)
                painter.drawPixmap(rect.topLeft(), scaled)
            elif self._bg_mode == "bottom_left":
                target_w = max(1, int(rect.width() * dpr))
                scaled = self._bg_pixmap.scaledToWidth(
                    target_w,
                    Qt.TransformationMode.SmoothTransformation,
                )
                scaled.setDevicePixelRatio(dpr)
                logical_h = scaled.height() / dpr
                y_pos = int(rect.bottom() - logical_h + 1)
                painter.drawPixmap(rect.left(), y_pos, scaled)
                # Haluskan batas atas ilustrasi pendopo agar menyatu dengan latar gelap sidebar
                fade_h = min(40.0, logical_h * 0.25)
                grad = QLinearGradient(0, y_pos, 0, y_pos + fade_h)
                c_top = QColor(self._bg_fallback_color)
                c_top.setAlpha(255)
                c_bot = QColor(self._bg_fallback_color)
                c_bot.setAlpha(0)
                grad.setColorAt(0.0, c_top)
                grad.setColorAt(1.0, c_bot)
                painter.fillRect(QRectF(rect.left(), y_pos, rect.width(), fade_h), grad)
            else:
                # 'cover': KeepAspectRatioByExpanding dan dipusatkan
                target_size = QSize(int(rect.width() * dpr), int(rect.height() * dpr))
                scaled = self._bg_pixmap.scaled(
                    target_size,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation,
                )
                scaled.setDevicePixelRatio(dpr)
                logical_w = scaled.width() / dpr
                logical_h = scaled.height() / dpr
                src_x = int(max(0.0, (logical_w - rect.width()) / 2.0) * dpr)
                src_y = int(max(0.0, (logical_h - rect.height()) / 2.0) * dpr)
                src_w = int(rect.width() * dpr)
                src_h = int(rect.height() * dpr)
                painter.drawPixmap(rect, scaled, QRect(src_x, src_y, src_w, src_h))

        painter.end()


class ScaledBgFrame(QFrame, _ScaledBackgroundMixin):
    """QFrame dengan latar belakang gambar responsif yang terskala halus mengikuti DPI & ukuran widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_bg_mixin()

    def paintEvent(self, event):
        self._paint_scaled_bg(self.rect())
        super().paintEvent(event)


class ScaledBgWidget(QWidget, _ScaledBackgroundMixin):
    """QWidget dengan latar belakang gambar responsif yang terskala halus mengikuti DPI & ukuran widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_bg_mixin()

    def paintEvent(self, event):
        self._paint_scaled_bg(self.rect())
        super().paintEvent(event)
