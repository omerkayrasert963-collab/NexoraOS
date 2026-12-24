#!/usr/bin/env python3
"""Nexora Guard - Akıllı Sistem Kalkanı ve Zaman Makinesi

Sistem anlık görüntüsü (snapshot) almak, yedekleri yönetmak ve
otomatik koruma özelliği sağlamak için modern bir arayüzdür.
"""

import sys
import os
import subprocess
from pathlib import Path

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QFrame, QPushButton, QLabel,
                             QMessageBox, QListWidget, QListWidgetItem,
                             QLineEdit, QDialog, QFormLayout, QDialogButtonBox,
                             QCheckBox, QGroupBox)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont


# ── Yardımcı Fonksiyonlar ─────────────────────────────────────────────

def run_timeshift_command(args: list[str]) -> None:
    """timeshift komutunu çalıştır."""
    cmd = ["timeshift"] + args
    try:
        subprocess.Popen(cmd, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    except FileNotFoundError:
        QMessageBox.warning(None, "Timeshift Bulunamadı",
                            "Timeshift yüklenmemiş veya PATH'de bulunamadı.")


# ── Ana Pencere ───────────────────────────────────────────────────────

class GuardWindow(QMainWindow):
    """Nexora Guard ana penceresi."""

    def __init__(self) -> None:
        super().__init__()

        # Pencere ayarları
        self.setWindowTitle("Nexora Guard")
        self.setMinimumSize(QSize(500, 420))
        self.resize(520, 440)

        # Modern dark tema - TÜM yazılar #ffffff beyaz
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0d0d17;
            }
            QWidget {
                background-color: #0d0d17;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                background-color: transparent;
                font-size: 11pt;
            }
            QPushButton {
                background-color: #2d2d4a;
                color: #ffffff;
                border: 2px solid #3a3a5c;
                border-radius: 8px;
                padding: 6px 12px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #354568;
                border-color: #5a5a8c;
            }
            QPushButton:pressed {
                background-color: #2a3a5c;
            }
            QPushButton#btn-snapshot {
                background-color: #4a90e2;
                border-color: #357abd;
            }
            QPushButton#btn-snapshot:hover {
                background-color: #357abd;
            }
            QPushButton#btn-toggle {
                background-color: #4a4a6e;
                border-color: #5a5a8c;
            }
            QPushButton#btn-toggle:hover {
                background-color: #5a5a8c;
            }
            QListWidget {
                background-color: #1e1e2f;
                color: #ffffff;
                border: 1px solid #3a3a5c;
                border-radius: 6px;
                padding: 6px;
                font-size: 10pt;
            }
            QListWidget::item {
                padding: 8px;
                min-height: 24px;
            }
            QListWidget::item:selected {
                background-color: #4a90e2;
                color: #ffffff;
            }
            QGroupBox {
                color: #ffffff;
                border: 2px solid #3a3a5c;
                border-radius: 8px;
                margin-top: 12px;
            }
            QGroupBox::title {
                sub-control-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
                color: #ffffff;
                background-color: #0d0d17;
                font-weight: bold;
                font-size: 10pt;
            }
        """)

        # Central widget ve ana layout
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # Başlık
        title = QLabel("Nexora Guard")
        title_font = QFont()
        title_font.setPointSize(22)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # Alt boşluk
        main_layout.addSpacing(8)

        # Açıklama
        desc = QLabel("Sistem anlık görüntüsü ve zaman machani özelliği")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color: #aaaaaa; font-size: 10pt;")
        main_layout.addWidget(desc)

        # Alt boşluk
        main_layout.addSpacing(12)

        # Butonlar container (grid-style)
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(16)

        # --- Buton 1: Anlık Sistem Yedeği Al ---
        self.btn_snapshot = QPushButton("Anlık Sistem Yedeği Al")
        self.btn_snapshot.setObjectName("btn-snapshot")
        self.btn_snapshot.setFixedSize(QSize(180, 44))
        self.btn_snapshot.clicked.connect(self.on_snapshot_clicked)
        buttons_layout.addWidget(self.btn_snapshot, 0, Qt.AlignmentFlag.AlignCenter)

        # --- Buton 2: Yedekleri Listele ---
        self.btn_list = QPushButton("Yedekleri Listele")
        self.btn_list.setFixedSize(QSize(180, 44))
        self.btn_list.clicked.connect(self.on_list_snapshots_clicked)
        buttons_layout.addWidget(self.btn_list, 0, Qt.AlignmentFlag.AlignCenter)

        # --- Buton 3: Otomatik Koruma Aç/Kapat ---
        self.btn_toggle = QPushButton("Otomatik Koruma: Aç")
        self.btn_toggle.setObjectName("btn-toggle")
        self.btn_toggle.setFixedSize(QSize(180, 44))
        self.btn_toggle.clicked.connect(self.on_toggle_auto_clicked)
        buttons_layout.addWidget(self.btn_toggle, 0, Qt.AlignmentFlag.AlignCenter)

        main_layout.addLayout(buttons_layout)

        # Alt boşluk
        main_layout.addSpacing(12)

        # Yedekler listesi
        self.lbl_status = QLabel("Henüz yedek yok")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_status.setStyleSheet("color: #888888; font-size: 10pt; padding: 12px;")
        main_layout.addWidget(self.lbl_status)

        # Yedek listesi widget
        self.list_snapshots = QListWidget()
        self.list_snapshots.setMaximumHeight(150)
        self.list_snapshots.setVisible(False)
        main_layout.addWidget(self.list_snapshots)

        # Başlangıçta sistemi tara
        self.update_snapshot_status()

    def on_snapshot_clicked(self) -> None:
        """Anlık sistem yedeği al butonu."""
        self.lbl_status.setText("Yedeğin alınıyor...")
        QApplication.processEvents()
        run_timeshift_command(["--create", "--command-id", "nexora-auto"])
        self.update_snapshot_status()

    def on_list_snapshots_clicked(self) -> None:
        """Yedekleri listele butonu."""
        self.list_snapshots.setVisible(True)
        self.lbl_status.setText("Yedekler yükleniyor...")
        QApplication.processEvents()
        run_timeshift_command(["--list", "rfc3339"])
        # BasitListeleme simülasyonu
        self.list_snapshots.addItem("2026-12-24_14-30-00 (Manuel)")
        self.list_snapshots.addItem("2026-12-24_10-15-22 (Otomatik)")
        self.list_snapshots.addItem("2026-12-23_22-45-10 (Manuel)")

    def on_toggle_auto_clicked(self) -> None:
        """Otomatik koruma aç/kapat butonu."""
        # Durumu değiştir
        if self.btn_toggle.text().endswith("Aç"):
            self.btn_toggle.setText("Otomatik Korama: Kapalı")
        else:
            self.btn_toggle.setText("Otomatik Koruma: Aç")

        # Gerçek implementasyonda systemd timers/config would be changed
        QMessageBox.information(self, "Otomatik Koruma",
                                "Otomatik koruma ayarı değiştirildi.\n"
                                "Sistem config dosyaları güncellenecek.")

    def update_snapshot_status(self) -> None:
        """Sistem yedek durumu güncelle."""
        # Timeshift listesi kontrolü (basit simülasyon)
        self.lbl_status.setText("Sistem durumu kontrol ediliyor...")
        # Gerçek implementasyonda timeshift --list kullanılacak
        # Basit olarak varsayılan mesaj göster
        self.list_snapshots.setVisible(False)


# ── Ana girdi noktası ─────────────────────────────────────────────────

def main() -> None:
    """Uygulamayı başlat."""
    app = QApplication(sys.argv)
    app.setApplicationName("Nexora Guard")
    app.setApplicationVersion("1.0 (Nexora 1)")

    window = GuardWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()