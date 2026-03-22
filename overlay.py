import sys
import os
import json
from PyQt6.QtWidgets import QApplication, QMainWindow, QSystemTrayIcon, QMenu, QInputDialog
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QPainter, QPixmap, QAction, QIcon, QColor, QCursor, QFont, QFontMetrics
import math

FONT_SIZE = 14
SPRITE_OPACITY = 1.0  # Background sprite opacity (0.0 - 1.0)
TEXT_OPACITY = 1.0    # Text opacity (0.0 - 1.0)

def load_config():
    default_config = {
        "overlay_text": "Sample Text Sample",
        "opacity": 0.05,
        "font_size": 14,
        "show_background": True
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return {**default_config, **json.load(f)}
        except Exception:
            pass
    return default_config

def get_executable_dir():
    """ Get the directory where the executable or script is located """
    if getattr(sys, 'frozen', False):
        # If the application is run from a PyInstaller bundle
        return os.path.dirname(sys.executable)
    else:
        # If the application is run from a Python script
        return os.path.dirname(os.path.abspath(__file__))

CONFIG_DIR = get_executable_dir()
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

def save_config(config):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    except Exception:
        pass

class OverlayApp(QMainWindow):
    def __init__(self, sprite_path, screen_geometry, config):
        super().__init__()
        self.sprite_path = sprite_path
        self.config = config
        self.overlay_opacity = config.get("opacity", 0.05)
        
        self.update_resources()
        
        # Main window flags
        # FramelessWindowHint: removes window borders
        # WindowStaysOnTopHint: stays on top of all windows
        # WindowTransparentForInput: mouse clicks pass through the window
        # Tool: removes icon from the taskbar
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.WindowTransparentForInput |
            Qt.WindowType.Tool
        )
        
        # Translucent window background
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Take up the entire screen (overlay simulation)
        self.setGeometry(screen_geometry)
        
        self.show()

    def init_tray(self, tray_menu):
        self.tray_icon = QSystemTrayIcon(self)
        # If no tray icon is found, use a theme icon or create a simple one
        icon = QIcon.fromTheme("applications-graphics")
        if icon.isNull():
            # Create a simple icon (white circle) if theme is not found
            pixmap = QPixmap(32, 32)
            pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setBrush(QColor(255, 255, 255, 128)) # Semi-transparent white
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(4, 4, 24, 24)
            painter.end()
            icon = QIcon(pixmap)
            
        self.tray_icon.setIcon(icon) 
        self.setWindowIcon(icon)
        
        self.tray_menu = tray_menu
        
        self.tray_icon.setContextMenu(self.tray_menu)
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        self.tray_icon.show()

    def on_tray_icon_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.Context):
            self.tray_menu.popup(QCursor.pos())

    def update_resources(self):
        # Dynamically calculate sprite size for text at -45 degrees angle
        font_size = self.config.get("font_size", 14)
        font = QFont("Roboto", font_size)
        metrics = QFontMetrics(font)
        overlay_text = self.config.get("overlay_text", "")
        
        # Calculate text size for multiple lines
        rect = metrics.boundingRect(QRect(0, 0, 1000, 1000), Qt.AlignmentFlag.AlignCenter, overlay_text)
        
        # Text width and height
        w = rect.width()
        h = rect.height()
        
        # When rotating 45 degrees, calculate the new size of the bounding box
        diag = (w + h) / math.sqrt(2)
        side = int(diag) + 10 # With small padding
        
        # Check for sprite file presence and background display setting
        self.bg_sprite = None
        show_bg = self.config.get("show_background", True)
        if show_bg and os.path.exists(self.sprite_path):
            self.bg_sprite = QPixmap(self.sprite_path)
            
        # Create a separate sprite for text
        self.text_sprite = QPixmap(side, side)
        self.text_sprite.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(self.text_sprite)
        # Draw text
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        painter.setFont(font)
        painter.setPen(QColor(Qt.GlobalColor.white))
        
        # Apply text opacity
        painter.setOpacity(TEXT_OPACITY)
        
        # Rotate by -45 degrees around center
        painter.translate(side/2, side/2)
        painter.rotate(-45)
        # Draw text relative to new center
        painter.drawText(int(-w/2), int(-h/2), int(w), int(h), Qt.AlignmentFlag.AlignCenter, overlay_text)
        painter.end()
        self.update()

    def set_config(self, config):
        self.config = config
        self.overlay_opacity = config.get("opacity", 0.05)
        self.update_resources()

    def toggle_overlay(self):
        # Toggle between the saved value and 0
        if self.overlay_opacity > 0:
            self.overlay_opacity = 0.0
        else:
            self.overlay_opacity = self.config.get("opacity", 0.05)
        self.update() # Request repaint

    def paintEvent(self, event):
        painter = QPainter(self)
        # Clear background before painting (make it transparent)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        
        # Global overlay opacity (e.g., 5% or 0%)
        painter.setOpacity(self.overlay_opacity)
        
        # 1. First, draw the background (if any), tiling it across the entire screen
        if self.bg_sprite:
            # Respect the sprite's own opacity
            # To avoid overriding the global overlay opacity, we use a multiplier
            # But paintEvent already has setOpacity(self.overlay_opacity).
            # If we want SPRITE_OPACITY * self.overlay_opacity, then:
            old_opacity = painter.opacity()
            painter.setOpacity(old_opacity * SPRITE_OPACITY)
            painter.drawTiledPixmap(self.rect(), self.bg_sprite)
            painter.setOpacity(old_opacity)

        # 2. Draw text (tiled) on top
        painter.drawTiledPixmap(self.rect(), self.text_sprite)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("WATERMARK_OVERLAY")
    app.setQuitOnLastWindowClosed(False)
    
    config = load_config()
    
    # Create tray menu once
    tray_menu = QMenu()
    
    overlays = []
    
    def toggle_all_overlays():
        for o in overlays:
            o.toggle_overlay()

    def set_text_dialog():
        current_text = config.get("overlay_text", "")
        # Use first window as parent for the dialog
        parent = overlays[0] if overlays else None
        text, ok = QInputDialog.getMultiLineText(parent, "Text Settings", "Enter overlay text:", current_text)
        if ok:
            config["overlay_text"] = text
            save_config(config)
            for o in overlays:
                o.set_config(config)

    def set_opacity_dialog():
        current_opacity = int(round(config.get("opacity", 0.05) * 100))
        # Use first window as parent for the dialog
        parent = overlays[0] if overlays else None
        val, ok = QInputDialog.getInt(parent, "Opacity Settings", "Enter opacity (0-100)%:", current_opacity, 0, 100, 1)
        if ok:
            config["opacity"] = val / 100.0
            save_config(config)
            for o in overlays:
                o.set_config(config)

    def set_font_size_dialog():
        current_size = config.get("font_size", 14)
        parent = overlays[0] if overlays else None
        val, ok = QInputDialog.getInt(parent, "Font Settings", "Enter font size (6-100):", current_size, 6, 100, 1)
        if ok:
            config["font_size"] = val
            save_config(config)
            for o in overlays:
                o.set_config(config)

    def toggle_background_action():
        config["show_background"] = not config.get("show_background", True)
        save_config(config)
        for o in overlays:
            o.set_config(config)

    toggle_action = QAction("On/Off", tray_menu)
    toggle_action.triggered.connect(toggle_all_overlays)
    tray_menu.addAction(toggle_action)
    
    tray_menu.addSeparator()
    
    text_action = QAction("Set Text", tray_menu)
    text_action.triggered.connect(set_text_dialog)
    tray_menu.addAction(text_action)
    
    opacity_action = QAction("Set Opacity", tray_menu)
    opacity_action.triggered.connect(set_opacity_dialog)
    tray_menu.addAction(opacity_action)
    
    font_action = QAction("Set Font Size", tray_menu)
    font_action.triggered.connect(set_font_size_dialog)
    tray_menu.addAction(font_action)
    
    bg_toggle_action = QAction("Background On/Off", tray_menu)
    bg_toggle_action.triggered.connect(toggle_background_action)
    tray_menu.addAction(bg_toggle_action)
    
    tray_menu.addSeparator()
    
    exit_action = QAction("Exit", tray_menu)
    exit_action.triggered.connect(app.quit)
    tray_menu.addAction(exit_action)
    
    # Create an overlay on each available monitor
    sprite_path = os.path.join(CONFIG_DIR, "sprite.png")
    for screen in app.screens():
        overlay = OverlayApp(sprite_path, screen.geometry(), config)
        # Initialize tray only for the first window
        if not overlays:
            overlay.init_tray(tray_menu)
        overlays.append(overlay)
        
    sys.exit(app.exec())
