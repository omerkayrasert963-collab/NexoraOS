#!/usr/bin/env python3
"""Nexora Core - Akıllı Performans ve Profil Yöneticisi

Kullanıcının tek tıkla sistem kaynaklarını optimize eden
Nexora Core kontrol aracının ana uygulaması.

Modlar:
  - Oyun & Performans (CPU performans yöneticisi + GameMode)
  - Sessiz & Pil (Laptop güç tasarrufu + düşük frekans)
  - Geliştirici & Üretkenlik (ZRAM + bellek optimizasyonu)
"""

import sys
from pathlib import Path

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QFrame, QPushButton, QLabel,
                             QMessageBox, QSizePolicy)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont


# Konfigürasyon yolları
ETC_NEXORA_PROFILE = Path("/etc/nexora/current_profile.conf")
HOME_CONFIG_DIR = Path.home() / ".config" / "nexora"
HOME_NEXORA_PROFILE = HOME_CONFIG_DIR / "current_profile.conf"


def save_profile_to_config(profile: str) -> None:
    """Seçilen profili config dosyasına kaydet.

    Önce /etc/nexora/current_profile.conf'a yazılır, yazılamazsa
    $HOME/.config/nexora/current_profile.conf'a kaydedilir.
    """
    # /etc/nexora dizini varsa yaz
    try:
        ETC_NEXORA_PROFILE.parent.mkdir(parents=True, exist_ok=True)
        ETC_NEXORA_PROFILE.write_text(f"profile={profile}\n", encoding="utf-8")
        return
    except (PermissionError, OSError):
        pass  # /etc yazılamıyorsa kullanıcı home'a düşecek

    # Home config dizini
    HOME_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    HOME_NEXORA_PROFILE.write_text(f"profile={profile}\n", encoding="utf-8")


def load_current_profile() -> str:
    """Kaydedilmiş mevcut profili oku.

    /etc/nexora/current_profile.conf öncelikli olarak okunur,
    yoksa $HOME/.config/nexora/current_profile.conf.
    """
    # /etc öncelikli
    if ETC_NEXORA_PROFILE.exists():
        content = ETC_NEXORA_PROFILE.read_text(encoding="utf-8").strip()
        if content.startswith("profile="):
            return content[8:]
        return content

    # Home yedeği
    if HOME_NEXORA_PROFILE.exists():
        content = HOME_NEXORA_PROFILE.read_text(encoding="utf-8").strip()
        if content.startswith("profile="):
            return content[8:]
        return content

    # Varsayılan
    return "gaming"


# ── Kart Bileşeni ─────────────────────────────────────────────────────

class ProfileCard(QFrame):
    """Tek bir profil kartı bileşeni."""

    def __init__(self, title: str, description: str, profile_name: str,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.profile_name = profile_name
        self.setObjectName("profile-card")

        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Başlık
        title_lbl = QLabel(title)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_lbl.setObjectName("card-title")
        font = QFont()
        font.setPointSize(13)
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

        self.update_style()

    def on_apply_clicked(self) -> None:
        """Buton tıklandığında ana pencereye profil değişikliği bildir."""
        self.window().apply_selected_profile(self.profile_name)

    def update_style(self) -> None:
        """Kart genel stili."""
        self.setStyleSheet("""
            #profile-card {
                background: #1e1e2f;
                border-radius: 12px;
                border: 2px solid #3a3a5c;
            }
            #profile-card:hover {
                border-color: #5a5a8c;
            }
        """)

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


# ── Ana Pencere ───────────────────────────────────────────────────────

class CoreWindow(QMainWindow):
    """Nexora Core ana penceresi."""

    def __init__(self) -> None:
        super().__init__()

        # Pencere ayarları
        self.setWindowTitle("Nexora Core")
        self.setMinimumSize(QSize(680, 420))
        self.resize(440, 360)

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
        title = QLabel("Nexora Core")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #e0e0e8;")
        main_layout.addWidget(title)

        # Alt boşluk
        main_layout.addSpacing(8)

        # Durum etiketi
        self.status_lbl = QLabel()
        self.status_lbl.setObjectName("status-label")
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_lbl)

        # Profil kartları container (horizontal layout)
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        # --- Kart 1: Oyun & Performans ---
        self.card_gaming = ProfileCard(
            "Oyun & Performans",
            "CPU performans yöneticisi + GameMode",
            "gaming"
        )
        cards_layout.addWidget(self.card_gaming)

        # --- Kart 2: Sessiz & Pil ---
        self.card_power = ProfileCard(
            "Sessiz & Pil",
            "Laptop güç tasarrufu + düşük frekans",
            "power"
        )
        cards_layout.addWidget(self.card_power)

        # --- Kart 3: Geliştirici & Üretkenlik ---
        self.card_dev = ProfileCard(
            "Geliştirici & Üretkenlik",
            "ZRAM + derleme/sanal makine bellek optimizasyonu",
            "developer"
        )
        cards_layout.addWidget(self.card_dev)

        main_layout.addLayout(cards_layout)

        # Alt bilgi
        info = QLabel("Bir profila tıklayarak sistem kaynaklarını optimize edin.")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet("color: #cccccc; font-size: 10pt;")
        main_layout.addWidget(info, 0, Qt.AlignmentFlag.AlignBottom)

        # Başlangıç profilini yükle ve göster
        current = load_current_profile()
        self.show()
        self.set_status(f"Mevcut profil: {current.capitalize()}")
        self.update_cards_for_profile(current)

    def set_status(self, message: str) -> None:
        """Durum çubuğundaki mesajı güncelle."""
        self.status_lbl.setText(message)

    def apply_selected_profile(self, profile: str) -> None:
        """Seçilen profili uygula ve sistemi güncelle.

        Kartları yeni profila göre günceller, status bar'ı değiştirir
        ve profili config dosyasına kaydeder.
        """
        # Kartları yeni profila göre güncelle
        self.update_cards_for_profile(profile)

        # Status güncelle
        self.set_status(f"Profil değiştiriliyor: {profile.capitalize()}...")

        # Kısa gecikme sonra "aktif" durumuna geç
        QTimer.singleShot(800, lambda: self.set_status(
            f"Mevcut profil: {profile.capitalize()}"
        ))

        # Config kaydet
        save_profile_to_config(profile)

        # Kullanıcıya bildir
        QMessageBox.information(
            None,
            "Nexora Core",
            f"{profile.capitalize()} profili başarıyla uygulandı!\n"
            "Sistem kaynakları optimize ediliyor..."
        )

    def update_cards_for_profile(self, profile: str) -> None:
        """Tüm kartları belirli profila göre güncelle."""
        for card, p in [
            (self.card_gaming, "gaming"),
            (self.card_power, "power"),
            (self.card_dev, "developer"),
        ]:
            if p == profile:
                card.setStyleSheet("""
                    #profile-card {
                        background: #2d2d4a;
                        border-radius: 12px;
                        border: 3px solid #4a90e2;
                    }
                """)
            else:
                card.setStyleSheet("""
                    #profile-card {
                        background: #1e1e2f;
                        border-radius: 12px;
                        border: 2px solid #3a3a5c;
                    }
                """)


# ── Ana girdi noktası ─────────────────────────────────────────────────

def main() -> None:
    """Uygulamayı başlat."""
    app = QApplication(sys.argv)
    app.setApplicationName("Nexora Core")
    app.setApplicationVersion("1.0 (Nexora 1)")

    # Pencereyi oluştur
    window = CoreWindow()

    # Kaydedilmiş profili yükle ve başlangıçta göster
    current = load_current_profile()
    window.show()
    window.set_status(f"Mevcut profil: {current.capitalize()}")
    window.update_cards_for_profile(current)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()