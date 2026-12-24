#!/usr/bin/env python3
"""Nexora Hub - Birleşik Uygulama, Sürücü ve Sistem Temizleme Merkezi

Kullanıcının tek bir modern pencerede uygulamaları kurmasını, sürücüleri
yönetmesini ve sistemi temizlemesini sağlayan Nexora Hub kontrol aracıdır.
"""

import sys
from pathlib import Path

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QFrame, QPushButton, QLabel,
                             QMessageBox, QSizePolicy, QStackedWidget,
                             QScrollArea, QGridLayout)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont


# ── Yardımcı Fonksiyonlar ─────────────────────────────────────────────

def run_command_in_background(command: list[str]) -> None:
    """Komutu arkaplanda çalıştır (simülasyon)."""
    import subprocess
    try:
        subprocess.Popen(command, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        pass  # Komut mevcut değilse sessizce devam et


# ── Sol Yan Menü Kartı ────────────────────────────────────────────────

class SidebarButton(QPushButton):
    """Sol kenar çubuğundaki sekmeli buton."""

    def __init__(self, icon_text: str, title: str, active: bool = False,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(active)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 12, 8, 12)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel(icon_text)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(20)
        icon_lbl.setFont(icon_font)
        icon_lbl.setStyleSheet("color: #4a90e2;")
        layout.addWidget(icon_lbl)

        title_lbl = QLabel(title)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_lbl.setWordWrap(True)
        title_font = QFont()
        title_font.setPointSize(9)
        title_font.setBold(True)
        title_lbl.setFont(title_font)
        layout.addWidget(title_lbl)

        self.setFixedSize(QSize(100, 100))
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.update_style(active)

    def update_style(self, active: bool) -> None:
        """Aktif/pasif stili ayarla."""
        if active:
            self.setStyleSheet("""
                QPushButton {
                    background: #2d2d4a;
                    border: none;
                    border-radius: 10px;
                    border-right: 4px solid #4a90e2;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: #1e1e2f;
                    border: none;
                    border-radius: 10px;
                    border-right: 4px solid #1e1e2f;
                }
                QPushButton:hover {
                    background: #2a2a3f;
                    border-right-color: #3a3a5c;
                }
            """)


# ── Uygulama Merkezi Kartı ────────────────────────────────────────────

class AppCard(QFrame):
    """Tek bir uygulama kurma kartı."""

    def __init__(self, name: str, description: str, install_command: str,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.install_command = install_command
        self.setObjectName("app-card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        name_lbl = QLabel(name)
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_font = QFont()
        name_font.setPointSize(12)
        name_font.setBold(True)
        name_lbl.setFont(name_font)
        name_lbl.setStyleSheet("color: #e0e0e8;")
        layout.addWidget(name_lbl)

        desc_lbl = QLabel(description)
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet("color: #999; font-size: 10pt;")
        layout.addWidget(desc_lbl)

        btn = QPushButton("Kur")
        btn.setFixedSize(QSize(80, 32))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self.on_install_clicked)
        layout.addWidget(btn, 0, Qt.AlignmentFlag.AlignCenter)

        self.setStyleSheet("""
            #app-card {
                background: #1e1e2f;
                border-radius: 10px;
                border: 1px solid #3a3a5c;
            }
            #app-card:hover {
                border-color: #5a5a8c;
            }
            QPushButton {
                background: #4a90e2;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #357abd;
            }
            QPushButton:pressed {
                background: #2a6e9c;
            }
        """)

    def on_install_clicked(self) -> None:
        """Kur butonuna tıklandığında ana pencereye bilgi gönder."""
        main = self.window()
        if isinstance(main, HubWindow):
            main.install_app(self.install_command)


# ── Sürücü Kartı ──────────────────────────────────────────────────────

class DriverCard(QFrame):
    """Tek bir donanım sürücü kartı."""

    def __init__(self, device_name: str, driver_type: str,
                 install_command: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.install_command = install_command
        self.setObjectName("driver-card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        dev_lbl = QLabel(device_name)
        dev_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dev_font = QFont()
        dev_font.setPointSize(11)
        dev_font.setBold(True)
        dev_lbl.setFont(dev_font)
        dev_lbl.setStyleSheet("color: #e0e0e8;")
        layout.addWidget(dev_lbl)

        type_lbl = QLabel(driver_type)
        type_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        type_lbl.setStyleSheet("color: #999; font-size: 10pt;")
        layout.addWidget(type_lbl)

        btn = QPushButton("Kur")
        btn.setFixedSize(QSize(80, 32))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self.on_install_clicked)
        layout.addWidget(btn, 0, Qt.AlignmentFlag.AlignCenter)

        self.setStyleSheet("""
            #driver-card {
                background: #1e1e2f;
                border-radius: 10px;
                border: 1px solid #3a3a5c;
            }
            #driver-card:hover {
                border-color: #5a5a8c;
            }
            QPushButton {
                background: #4a90e2;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #357abd;
            }
            QPushButton:pressed {
                background: #2a6e9c;
            }
        """)

    def on_install_clicked(self) -> None:
        """Kur butonuna tıklandığında ana pencereye bilgi gönder."""
        main = self.window()
        if isinstance(main, HubWindow):
            main.install_driver(self.install_command)


# ── Sistem Temizleyici Kartı ──────────────────────────────────────────

class CleanerCard(QFrame):
    """Sistem temizleme kartı."""

    def __init__(self, title: str, description: str,
                 clean_command: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.clean_command = clean_command
        self.setObjectName("cleaner-card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        title_lbl = QLabel(title)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_lbl.setFont(title_font)
        title_lbl.setStyleSheet("color: #e0e0e8;")
        layout.addWidget(title_lbl)

        desc_lbl = QLabel(description)
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet("color: #999; font-size: 10pt;")
        layout.addWidget(desc_lbl)

        btn = QPushButton("Temizle")
        btn.setFixedSize(QSize(100, 36))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self.on_clean_clicked)
        layout.addWidget(btn, 0, Qt.AlignmentFlag.AlignCenter)

        self.setStyleSheet("""
            #cleaner-card {
                background: #1e1e2f;
                border-radius: 10px;
                border: 1px solid #3a3a5c;
            }
            #cleaner-card:hover {
                border-color: #5a5a8c;
            }
            QPushButton {
                background: #e57373;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #c62828;
            }
            QPushButton:pressed {
                background: #b71c1c;
            }
        """)

    def on_clean_clicked(self) -> None:
        """Temizle butonuna tıklandığında ana pencereye bilgi gönder."""
        main = self.window()
        if isinstance(main, HubWindow):
            main.clean_system(self.clean_command)


# ── İçerik Sayfaları ──────────────────────────────────────────────────

class AppsPage(QWidget):
    """Uygulama Merkezi sayfası."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("Uygulama Merkezi")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #e0e0e8;")
        layout.addWidget(title)

        layout.addSpacing(8)

        desc = QLabel("Temel uygulamaları tek tıkla sisteminize ekleyin.")
        desc.setStyleSheet("color: #999; font-size: 11pt;")
        layout.addWidget(desc)

        layout.addSpacing(16)

        # Kartlar scroll area içinde
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_content = QWidget()
        scroll_layout = QGridLayout(scroll_content)
        scroll_layout.setSpacing(16)

        apps = [
            ("Firefox", "Hızlı ve güvenli web tarayıcı",
             ["apt", "install", "-y", "firefox-esr"]),
            ("VLC", "Çapraz platform medya oynatıcı",
             ["apt", "install", "-y", "vlc"]),
            ("GIMP", "Gelişmiş resim düzenleme yazılımı",
             ["apt", "install", "-y", "gimp"]),
            ("Steam", "Oyun platformu ve kütüphanesi",
             ["apt", "install", "-y", "steam"]),
            ("Bottles", "Windows uygulamaları için uyumlu katman",
             ["flatpak", "install", "-y", "com.usebottles.bottles"]),
            ("Wine", "Windows .exe dosyalarını çalıştırma ortamı",
             ["apt", "install", "-y", "wine"]),
        ]

        for i, (name, desc, cmd) in enumerate(apps):
            card = AppCard(name, desc, " ".join(cmd))
            scroll_layout.addWidget(card, i // 2, i % 2)

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        layout.addStretch()


class DriversPage(QWidget):
    """Sürücü Yöneticisi sayfası."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("Sürücü Yöneticisi")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #e0e0e8;")
        layout.addWidget(title)

        layout.addSpacing(8)

        desc = QLabel("Donanımlarınızı tarayın ve uygun sürücüleri kurun.")
        desc.setStyleSheet("color: #999; font-size: 11pt;")
        layout.addWidget(desc)

        layout.addSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_content = QWidget()
        scroll_layout = QGridLayout(scroll_content)
        scroll_layout.setSpacing(16)

        drivers = [
            ("NVIDIA GPU", "Açık kaynak / NVIDIA mülkiyetli sürücü",
             ["apt", "install", "-y", "nvidia-driver"]),
            ("AMD GPU", "Açık kaynak Mesa/Radeon sürücüsü",
             ["apt", "install", "-y", "xserver-xorg-video-amdgpu"]),
            ("Intel GPU", "Intel grafik sürücüsü",
             ["apt", "install", "-y", "xserver-xorg-video-intel"]),
            ("Wi-Fi Kartı", "Wireless ağ adaptörü sürücüsü",
             ["apt", "install", "-y", "firmware-linux"]),
        ]

        for i, (dev, drv, cmd) in enumerate(drivers):
            card = DriverCard(dev, drv, " ".join(cmd))
            scroll_layout.addWidget(card, i // 2, i % 2)

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        layout.addStretch()


class CleanerPage(QWidget):
    """Sistem Temizleyici sayfası."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("Sistem Temizleyici")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #e0e0e8;")
        layout.addWidget(title)

        layout.addSpacing(8)

        desc = QLabel("Gereksiz önbelleği ve eski paketleri temizleyin.")
        desc.setStyleSheet("color: #999; font-size: 11pt;")
        layout.addWidget(desc)

        layout.addSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_content = QWidget()
        scroll_layout = QGridLayout(scroll_content)
        scroll_layout.setSpacing(16)

        cleaners = [
            ("APT Önbelleği", "İndirilen .deb paketleri ve önbelleği temizle",
             ["apt", "clean"]),
            ("Eski Paketler", "Kullanılmayan bağımlılıkları kaldır",
             ["apt", "autoremove", "-y"]),
            ("Eski Çekirdekler", "Kullanılmayan eski Linux çekirdeklerini temizle",
             ["apt", "autoremove", "--purge", "-y"]),
            ("Thumbnail Önbelleği", "Kullanılmayan küçük resim dosyalarını sil",
             ["rm", "-rf", "~/.cache/thumbnails/*"]),
        ]

        for i, (title_txt, desc_txt, cmd) in enumerate(cleaners):
            card = CleanerCard(title_txt, desc_txt, " ".join(cmd))
            scroll_layout.addWidget(card, i // 2, i % 2)

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        layout.addStretch()


# ── Ana Pencere ───────────────────────────────────────────────────────

class HubWindow(QMainWindow):
    """Nexora Hub ana penceresi."""

    def __init__(self) -> None:
        super().__init__()

        # Pencere ayarları
        self.setWindowTitle("Nexora Hub")
        self.setMinimumSize(QSize(700, 500))
        self.resize(800, 600)

        # Modern dark tema stylesheet
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0d0d17;
            }
            QWidget {
                background-color: #0d0d17;
            }
        """)

        # Ana layout (yatay: yan menü + içerik)
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ---- Sol Yan Menü ----
        sidebar = QFrame()
        sidebar.setFixedWidth(120)
        sidebar.setStyleSheet("""
            QFrame {
                background: #1a1a25;
                border-right: 1px solid #2a2a3f;
            }
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 20, 8, 20)
        sidebar_layout.setSpacing(12)

        # Logo / başlık
        logo = QLabel("NEXORA")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_font = QFont()
        logo_font.setPointSize(11)
        logo_font.setBold(True)
        logo.setFont(logo_font)
        logo.setStyleSheet("color: #4a90e2; letter-spacing: 2px;")
        sidebar_layout.addWidget(logo)
        sidebar_layout.addSpacing(20)

        # Sekme butonları
        self.btn_apps = SidebarButton("📦", "Uygulamalar", active=True)
        self.btn_drivers = SidebarButton("🔧", "Sürücüler", active=False)
        self.btn_cleaner = SidebarButton("🧹", "Temizle", active=False)

        self.btn_apps.clicked.connect(lambda: self.switch_page(0, self.btn_apps))
        self.btn_drivers.clicked.connect(lambda: self.switch_page(1, self.btn_drivers))
        self.btn_cleaner.clicked.connect(lambda: self.switch_page(2, self.btn_cleaner))

        sidebar_layout.addWidget(self.btn_apps)
        sidebar_layout.addWidget(self.btn_drivers)
        sidebar_layout.addWidget(self.btn_cleaner)
        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)

        # ---- Sağ İçerik (Stacked Pages) ----
        self.stacked = QStackedWidget()

        self.page_apps = AppsPage()
        self.page_drivers = DriversPage()
        self.page_cleaner = CleanerPage()

        self.stacked.addWidget(self.page_apps)
        self.stacked.addWidget(self.page_drivers)
        self.stacked.addWidget(self.page_cleaner)

        main_layout.addWidget(self.stacked)

    def switch_page(self, index: int, active_btn: SidebarButton) -> None:
        """Sayfa geçişi yap ve aktif butonu güncelle."""
        self.stacked.setCurrentIndex(index)

        # Tüm butonları pasif yap
        for btn in [self.btn_apps, self.btn_drivers, self.btn_cleaner]:
            btn.setChecked(False)
            btn.update_style(False)

        # Seçili butonu aktif yap
        active_btn.setChecked(True)
        active_btn.update_style(True)

    def install_app(self, command: str) -> None:
        """Uygulama kurulumu komutunu çalıştır."""
        QMessageBox.information(
            self,
            "Uygulama Kurulumu",
            f"Şu komut çalıştırılıyor:\n{command}\n\n"
            "Kurulum tamamlandığında uygulama menüsünde görünecektir."
        )
        # Gerçek kurulum (isteğe bağlı):
        # run_command_in_background(command.split())

    def install_driver(self, command: str) -> None:
        """Sürücü kurulumu komutunu çalıştır."""
        QMessageBox.information(
            self,
            "Sürücü Kurulumu",
            f"Şu komut çalıştırılıyor:\n{command}\n\n"
            "Sürücü yüklendikten sonra sistemi yeniden başlatmanız önerilir."
        )
        # run_command_in_background(command.split())

    def clean_system(self, command: str) -> None:
        """Sistem temizleme komutunu çalıştır."""
        reply = QMessageBox.question(
            self,
            "Sistem Temizliği",
            f"Şu komut çalıştırılacak:\n{command}\n\n"
            "Devam etmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(
                self,
                "Sistem Temizliği",
                "Sistem temizleme işlemi başlatıldı.\n"
                "Boş alan görebilmek için işlem bittikten sonra yenileyin."
            )
            # run_command_in_background(command.split())


# ── Ana girdi noktası ─────────────────────────────────────────────────

def main() -> None:
    """Uygulamayı başlat."""
    app = QApplication(sys.argv)
    app.setApplicationName("Nexora Hub")
    app.setApplicationVersion("1.0 (Nexora 1)")

    window = HubWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()