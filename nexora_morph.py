#!/usr/bin/env python3
"""Nexora Morph - Görünüm ve davranış değiştirici uygulaması

Kullanıcının tek tıkla sistem düzenini ve klavye kısayollarını
değiştiren "Nexora Morph" kontrol aracının ana uygulaması.
"""

import sys
import os
from pathlib import Path

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QFrame, QPushButton, QLabel,
                             QMessageBox, QSizePolicy)
from PyQt6.QtCore import Qt, QSize, pyqtSlot, QTimer
from PyQt6.QtGui import QIcon, QFont


# Konfigürasyon yolları
ETC_NEXORA_MODE = Path("/etc/nexora/current_mode.conf")
HOME_CONFIG_DIR = Path.home() / ".config" / "nexora"
HOME_NEXORA_MODE = HOME_CONFIG_DIR / "current_mode.conf"


def save_mode_to_config(mode: str) -> None:
    """Seçilen modu config dosyasına kaydet.

    Önce /etc/nexora/current_mode.conf'a yazılır, yazılamazsa
    $HOME/.config/nexora/current_mode.conf'a kaydedilir.
    """
    # /etc/nexora dizini varsa yaz
    try:
        ETC_NEXORA_MODE.parent.mkdir(parents=True, exist_ok=True)
        ETC_NEXORA_MODE.write_text(f"mode={mode}\n", encoding="utf-8")
        return
    except (PermissionError, OSError):
        pass  # /etc yazılamıyorsa kullanıcı home'a düşecek

    # Home config dizini
    HOME_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    HOME_NEXORA_MODE.write_text(f"mode={mode}\n", encoding="utf-8")


def load_current_mode() -> str:
    """Kaydedilmiş mevcut modu oku.

    /etc/nexora/current_mode.conf öncelikli olarak okunur,
    yoksa $HOME/.config/nexora/current_mode.conf.
    """
    # /etc öncelikli
    if ETC_NEXORA_MODE.exists():
        content = ETC_NEXORA_MODE.read_text(encoding="utf-8").strip()
        if content.startswith("mode="):
            return content[5:]
        return content

    # Home yedeği
    if HOME_NEXORA_MODE.exists():
        content = HOME_NEXORA_MODE.read_text(encoding="utf-8").strip()
        if content.startswith("mode="):
            return content[5:]
        return content

    # Varsayılan
    return "hybrid"


# ── Ana Uygulama Penceresi ───────────────────────────────────────────

class MorphCard(QFrame):
    """Tek bir mod kartı bileşeni."""

    def __init__(self, title: str, description: str, mode_name: str,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.mode_name = mode_name
        self.setObjectName("morph-card")

        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Başlık
        title_lbl = QLabel(title)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_lbl.setObjectName("card-title")
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        title_lbl.setFont(font)
        layout.addWidget(title_lbl)

        # Açıklama
        desc_lbl = QLabel(description)
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_lbl.setObjectName("card-desc")
        desc_lbl.setWordWrap(True)
        layout.addWidget(desc_lbl)

        # Tıklandığında çağrılacak uygula metodu
        self.btn = QPushButton("Uygula")
        self.btn.setObjectName("apply-btn")
        self.btn.setFixedSize(QSize(120, 36))
        self.btn.clicked.connect(self.on_apply_clicked)
        layout.addWidget(self.btn, 0, Qt.AlignmentFlag.AlignCenter)

        # Set style based on mode
        self.update_style()

    def on_apply_clicked(self) -> None:
        """Buton tıklandığında ana pencereye mod değişikliği bildir."""
        self.parent().apply_selected_mode(self.mode_name)

    def update_style(self) -> None:
        """Mod türüne göre renk/tyil ipuçları."""
        # Kart genel arka plan
        self.setStyleSheet("""
            #morph-card {
                background: #1e1e2f;
                border-radius: 12px;
                border: 2px solid #3a3a5c;
            }
            #morph-card:hover {
                border-color: #5a5a8c;
            }
        """)

        # Buton stili
        self.btn.setStyleSheet("""
            QPushButton#apply-btn {
                background: #4a90e2;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton#apply-btn:hover {
                background: #357abd;
            }
            QPushButton#apply-btn:pressed {
                background: #2a6e9c;
            }
        """)


class MorphWindow(QMainWindow):
    """Nexora Morph ana penceresini temsil eder."""

    def __init__(self) -> None:
        super().__init__()

        # Pencere ayarları
        self.setWindowTitle("Nexora Morph")
        self.setMinimumSize(QSize(680, 420))
        self.resize(420, 350)

        # Modern dark tema stylesheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0d0d17;
            }
            QLabel#status-label {
                color: #ffffff;
                font-size: 11pt;
                padding: 8px;
                background: #1a1a25;
                border-radius: 6px;
            }
        """)

        # Central widget ve ana layout
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # Başlık
        title = QLabel("Nexora Morph")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #e0e0e8;")
        main_layout.addWidget(title)

        # Alt boşluk
        main_layout.addSpacing(8)

        # Durum etiketi - self.status_lbl buraya eklendi
        self.status_lbl = QLabel()
        self.status_lbl.setObjectName("status-label")
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_lbl)

        # Mod kartları container (horizontal layout)
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        # --- Kart 1: Hibrit Mod ---
        self.card_hybrid = MorphCard(
            "Nexora Hibrit Modu",
            "Üst bar + alt Dock + Windows başlat menüsü",
            "hybrid"
        )
        cards_layout.addWidget(self.card_hybrid)

        # --- Kart 2: Klasik Windows Modu ---
        self.card_windows = MorphCard(
            "Klasik Windows Modu",
            "Tek alt görev çubuğu + sağ alt sistem tepsisi",
            "windows"
        )
        cards_layout.addWidget(self.card_windows)

        # --- Kart 3: Saf macOS Modu ---
        self.card_macos = MorphCard(
            "Saf macOS Modu",
            "Üst genel menü + ortalanmış Dock + sol üst düğmeler",
            "macos"
        )
        cards_layout.addWidget(self.card_macos)

        main_layout.addLayout(cards_layout)

        # Alt bilgi
        info = QLabel("Bir moda tıklayarak sistem düzenini değiştirin.")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet("color: #cccccc; font-size: 10pt;")
        main_layout.addWidget(info, 0, Qt.AlignmentFlag.AlignBottom)

        # Başlangıç modunu yükle ve göster
        current = load_current_mode()
        self.show()
        self.set_status(f"Mevcut mod: {current.capitalize()}")
        # Kartları mevcut moda göre renklendirme
        self.update_cards_for_mode(current)

    def set_status(self, message: str) -> None:
        """Durum çubuğundaki mesajı güncelle."""
        self.status_lbl.setText(message)

    def apply_selected_mode(self, mode: str) -> None:
        """Seçilen modu uygula ve sistemi güncelle.

        Kartları yeni moda göre günceller, status bar'ı değiştirir
        ve modu config dosyasına kaydeder.
        """
        global ACTIVE_MODE
        ACTIVE_MODE = mode

        # Kartları yeni moda göre güncelle
        self.update_cards_for_mode(mode)

        # Status güncelle
        self.set_status(f"Mod değiştiriliyor: {mode.capitalize()}...")

        # Kısa gecikme sonra "aktif" durumuna geç
        QTimer.singleShot(800, lambda: self.set_status(
            f"Mevcut mod: {mode.capitalize()}"
        ))

        # Config kaydet
        save_mode_to_config(mode)

        # Kullanıcıya bildir
        QMessageBox.information(
            None,
            "Nexora Morph",
            f"{mode.capitalize()} modu başarıyla uygulandı!\n"
            "Sistem ayarları güncelleniyor..."
        )

    def update_cards_for_mode(self, mode: str) -> None:
        """Tüm kartları belirli moda göre güncelle."""
        for card, m in [
            (self.card_hybrid, "hybrid"),
            (self.card_windows, "windows"),
            (self.card_macos, "macos"),
        ]:
            if m == mode:
                card.setStyleSheet("""
                    #morph-card {
                        background: #2d2d4a;
                        border-radius: 12px;
                        border: 3px solid #4a90e2;
                    }
                """)
            else:
                card.setStyleSheet("""
                    #morph-card {
                        background: #1e1e2f;
                        border-radius: 12px;
                        border: 2px solid #3a3a5c;
                    }
                """)


# ── Ana girdi noktası ────────────────────────────────────────────────

def main() -> None:
    """Uygulamayı başlat."""
    app = QApplication(sys.argv)
    app.setApplicationName("Nexora Morph")
    app.setApplicationVersion("1.0 (Nexora 1)")

    # Pencereyi singleton olarak tut
    window = MorphWindow()

    # Kaydedilmiş modu yükle ve başlangıçta göster
    current = load_current_mode()
    window.show()
    window.set_status(f"Mevcut mod: {current.capitalize()}")
    window.update_cards_for_mode(current)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()