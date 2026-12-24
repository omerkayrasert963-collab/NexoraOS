#!/usr/bin/env python3
"""Nexora Flow - Çalışma Alanı ve Odak Senaryoları

Kullanıcının tek tıkla seçebileceği 3 büyük senaryo kartı bulunsun:
"Kodlama & Geliştirme", "Oyun & Performans", "Tasarım & Odak".
"""

import sys
from pathlib import Path

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QFrame, QPushButton, QLabel,
                             QMessageBox, QSizePolicy)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont


# ── Ana Pencere ───────────────────────────────────────────────────────

class FlowWindow(QMainWindow):
    """Nexora Flow ana penceresi."""

    def __init__(self) -> None:
        super().__init__()

        # Pencere ayarları
        self.setWindowTitle("Nexora Flow")
        self.setMinimumSize(QSize(560, 440))
        self.resize(580, 460)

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
                padding: 8px 16px;
                font-weight: bold;
                min-width: 140px;
            }
            QPushButton:hover {
                background-color: #354568;
                border-color: #5a5a8c;
            }
            QPushButton:pressed {
                background-color: #2a3a5c;
            }
            QPushButton#card-selected {
                background-color: #4a90e2;
                border-color: #357abd;
            }
            QPushButton#card-selected:hover {
                background-color: #357abd;
            }
        """)

        # Central widget ve ana layout (yatay: kartlar)
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(40, 60, 40, 40)
        main_layout.setSpacing(30)

        # --- Kart 1: Kodlama & Geliştirme ---
        self.card_dev = QPushButton("Kodlama & Geliştirme")
        self.card_dev.setObjectName("card-selected")
        self.card_dev.setFixedSize(QSize(240, 160))
        self.card_dev.setCursor(Qt.CursorShape.PointingHandCursor)
        self.card_dev.setStyleSheet("""
            QPushButton {
                background-color: #2d2d4a;
                color: #ffffff;
                border: 3px solid #4a90e2;
                border-radius: 12px;
                font-size: 16pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #354568;
            }
        """)
        # Kart içeriği için layout
        card1_layout = QVBoxLayout(self.card_dev)
        card1_layout.setContentsMargins(20, 20, 20, 20)
        card1_layout.setSpacing(10)
        title1 = QLabel("Kodlama & Geliştirme")
        title1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title1_font = QFont()
        title1_font.setPointSize(14)
        title1_font.setBold(True)
        title1.setFont(title1_font)
        code_lbl = QLabel("VS Code, PyCharm, Docker\nve sanal makineler")
        code_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        code_lbl.setStyleSheet("color: #88c0d0; font-size: 11pt;")
        info1 = QLabel("Geliştirme ortamını optimize eder\nDocker ve VM'ler için ZRAM")
        info1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info1.setStyleSheet("color: #aaa; font-size: 10pt;")
        card1_layout.addWidget(title1)
        card1_layout.addWidget(code_lbl)
        card1_layout.addWidget(info1)
        # Tıklandığında ana pencere metoduna bağlan
        self.card_dev.clicked.connect(lambda: self.on_card_click("Kodlama & Geliştirme"))

        main_layout.addWidget(self.card_dev)

        # --- Kart 2: Oyun & Performans ---
        self.card_gaming = QPushButton("Oyun & Performans")
        self.card_gaming.setFixedSize(QSize(240, 160))
        self.card_gaming.setCursor(Qt.CursorShape.PointingHandCursor)
        self.card_gaming.setStyleSheet("""
            QPushButton {
                background-color: #2d2d4a;
                color: #ffffff;
                border: 3px solid #e5c07b;
                border-radius: 12px;
                font-size: 16pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #355570;
            }
        """)
        card2_layout = QVBoxLayout(self.card_gaming)
        card2_layout.setContentsMargins(20, 20, 20, 20)
        card2_layout.setSpacing(10)
        title2 = QLabel("Oyun & Performans")
        title2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title2_font = QFont()
        title2_font.setPointSize(14)
        title2_font.setBold(True)
        title2.setFont(title2_font)
        game_lbl = QLabel("GameMode, CPU/GPU önceliği\nanimasyonlar hızlandır")
        game_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        game_lbl.setStyleSheet("color: #d2a867; font-size: 11pt;")
        info2 = QLabel("Arka plan hizmetlerini uyutur\nSistem performansını artırır")
        info2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info2.setStyleSheet("color: #aaa; font-size: 10pt;")
        card2_layout.addWidget(title2)
        card2_layout.addWidget(game_lbl)
        card2_layout.addWidget(info2)
        self.card_gaming.clicked.connect(lambda: self.on_card_click("Oyun & Performans"))

        main_layout.addWidget(self.card_gaming)

        # --- Kart 3: Tasarım & Odak ---
        self.card_design = QPushButton("Tasarım & Odak")
        self.card_design.setFixedSize(QSize(240, 160))
        self.card_design.setCursor(Qt.CursorShape.PointingHandCursor)
        self.card_design.setStyleSheet("""
            QPushButton {
                background-color: #2d2d4a;
                color: #ffffff;
                border: 3px solid #c678dd;
                border-radius: 12px;
                font-size: 16pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #354058;
            }
        """)
        card3_layout = QVBoxLayout(self.card_design)
        card3_layout.setContentsMargins(20, 20, 20, 20)
        card3_layout.setSpacing(10)
        title3 = QLabel("Tasarım & Odak")
        title3.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title3_font = QFont()
        title3_font.setPointSize(14)
        title3_font.setBold(True)
        title3.setFont(title3_font)
        design_lbl = QLabel("Inkscape, krita, odak modu\nmüzik ve duyarlilik")
        design_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        design_lbl.setStyleSheet("color: #bb9af7; font-size: 11pt;")
        info3 = QLabel("Duyarlı odak modu\nEylemlere geçiş anıtı")
        info3.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info3.setStyleSheet("color: #aaa; font-size: 10pt;")
        card3_layout.addWidget(title3)
        card3_layout.addWidget(design_lbl)
        card3_layout.addWidget(info3)
        self.card_design.clicked.connect(lambda: self.on_card_click("Tasarım & Odak"))

        main_layout.addWidget(self.card_design)

    def on_card_click(self, scenario: str) -> None:
        """Senaryo kartına tıklandığında çalışan metod.
        Not: self.window() kullanılarak ana pencereye erişildi."""
        # Kart seçili olarak güncelle
        for card in [self.card_dev, self.card_gaming, self.card_design]:
            if card.text() == scenario:
                card.setObjectName("card-selected")
                # Stil yenileme gerekirse buraya eklenebilir
            else:
                card.setObjectName("")
        # Status mesajı
        self.set_status(f"Senaryo seçili: {scenario}")

    def set_status(self, message: str) -> None:
        """Status çubuğundaki mesajı güncelle."""
        # Basit bir label gösterelim (pencere altına info label)
        # Gerçek uygulamada QStatusBar kullanılabilir
        print(f"[Nexora Flow] {message}")


# ── Ana girdi noktası ─────────────────────────────────────────────────

def main() -> None:
    """Uygulamayı başlat."""
    app = QApplication(sys.argv)
    app.setApplicationName("Nexora Flow")
    app.setApplicationVersion("1.0 (Nexora 1)")

    window = FlowWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()