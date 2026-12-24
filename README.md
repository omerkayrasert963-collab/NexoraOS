# NexoraOS — Nexora 1

**Türkçe** | [English](#english)

## Genel Bakış

**NexoraOS**, Debian 12 (bookworm) tabanlı, KDE Plasma masaüstü ortamı kullanan modern, hızlı ve kullanıcı dostu bir Linux dağıtımıdır. **Nexora 1** (v1.0), Windows'un kullanım kolaylığı ve uyumluluğu ile macOS'un estetik, akıcı arayüzünü tek bir sistemde birleştirir ve bunun üzerine kendine özgü 5 özgün araç ekler.

- **İşletim Sistemi Adı:** NexoraOS
- **İlk Sürüm Adı / Kod Adı:** Nexora 1 (Version 1.0)
- **ISO Kalıp Adı:** `nexora-1-amd64.iso`
- **Mimari:** amd64 (64-bit)
- **Taban:** Debian 12 (bookworm) Stable
- **Masaüstü:** KDE Plasma
- **Lisans:** GPL v3

## Sistem Gereksinimleri

| Minimum | Önerilen |
|---------|----------|
| 64-bit (amd64) işlemci | Çok çekirdekli modern CPU |
| 4 GB RAM | 8 GB RAM ve üzeri |
| 20 GB boş disk alanı | 40 GB boş disk alanı (SSD) |
| UEFI veya BIOS önyükleme | UEFI önyükleme |
| İnternet bağlantısı (kurulum sırasında) | Kablolu/Ethernet önerilir |

## Özellikler

### Windows + macOS Ortak Güçleri

- **Hibrit Masaüstü (KDE Plasma):** macOS tarzı üst bar (Global Menu), akıllı alt Dock + Windows tarzı başlat menüsü ve ekran köşelerine sürükleyerek pencere bölme (Window Snap).
- **Evrensel Arama:** Tek kısayolla dosya, uygulama, ayar, web araması ve hesap makinesi/birim çevirme.
- **Sıfır Terminal İhtiyacı:** Windows (.exe/.msi), macOS (.dmg) veya Linux (.deb, Flatpak, AppImage) kurulum dosyalarını çift tıkla tanıyan akıllı kurulum ekranı ve hazır Wine/Bottles/Proton altyapısı.
- **Hızlı Önizleme & Pano:** Boşluk (Space) tuşuyla anında önizleme (Quick Look) ve gelişmiş pano geçmişi.
- **Gizlilik & Hız:** Telemetrisiz, zorunlu yeniden başlatma dayatmayan, düşük RAM tüketen akıcı Debian kararlı mimarisi.

### Nexora 1'e Özgü 5 Özgün Araç (Nexora Signature)

1. **Nexora Morph** — Tek tıkla sistemin düzenini ve klavye kısayollarını değiştiren görünüm değiştirici. Hibrit / Klasik Windows / Saf macOS modları.
2. **Nexora Core** — Tek tıkla sistem kaynaklarını optimize eden performans ve profil yöneticisi. Oyun & Performans / Sessiz & Pil / Geliştirici & Üretkenlik modları.
3. **Nexora Hub** — Uygulama merkezi, sürücü yöneticisi (NVIDIA/AMD/Wi-Fi) ve sistem temizleyiciyi tek bir modern pencerede birleştirir.
4. **Nexora Guard** — Her büyük sistem güncellemesi veya paket kurulumu öncesinde otomatik sistem anlık görüntüsü (snapshot) alır; GRUB'dan tek tıkla geri döner.
5. **Nexora Flow** — Tek tıkla seçilen senaryoya (Kodlama, Oyun, Tasarım) göre ilgili uygulamaları belirli ekran düzeninde otomatik açar ve bildirimleri filtreler.

## İndirme

- **ISO:** `nexora-1-amd64.iso` (~2.1 GB)
- **İndirme:** [SourceForge — NexoraOS](https://sourceforge.net/projects/nexoraos/files/latest/download)
- **Kurulum:** USB'ye yazın (Rufus / balenaEtcher / `dd`) ve bilgisayarınızı USB'den başlatın. Calamares kurulum sihirbazı sizi yönlendirecektir.

## Proje Yapısı

```
nexora-1-build/
├── config/
│   ├── includes.chroot/
│   │   ├── etc/os-release
│   │   └── usr/local/bin/
│   │       ├── nexora-morph
│   │       ├── nexora-core
│   │       ├── nexora-hub
│   │       ├── nexora-guard
│   │       └── nexora-flow
│   └── package-lists/
│       └── nexora.list.chroot
├── packages/
│   └── essential.packages
├── tools/
│   ├── nexora_morph.py
│   ├── nexora_core.py
│   ├── nexora_hub.py
│   ├── nexora_guard.py
│   └── nexora_flow.py
├── setup_nexora.sh
└── build_iso.sh
```

## Geliştirme

```bash
# Kurulum betiğini çalıştır
chmod +x setup_nexora.sh
./setup_nexora.sh

# Araçları kopyala
cp nexora_*.py ~/nexora-1-build/tools/

# ISO derle
chmod +x build_iso.sh
./build_iso.sh
```

## Katkıda Bulunma

Pull request'ler ve issue'lar memnuniyetle kabul edilir. Lütfen değişikliklerinizi açık ve test edilmiş şekilde gönderin.

## Lisans

Bu proje **GPL v3** lisansı altında yayınlanmıştır. Ayrıntılar için `LICENSE` dosyasına bakın.

---

<a name="english"></a>

# NexoraOS — Nexora 1 (English)

## Overview

**NexoraOS** is a modern, fast, and user-friendly Linux distribution based on Debian 12 (bookworm) with the KDE Plasma desktop environment. **Nexora 1** (v1.0) combines Windows' ease of use and compatibility with macOS' aesthetic, fluid interface in a single system, and adds 5 unique tools on top.

- **OS Name:** NexoraOS
- **First Release / Codename:** Nexora 1 (Version 1.0)
- **ISO Image Name:** `nexora-1-amd64.iso`
- **Architecture:** amd64 (64-bit)
- **Base:** Debian 12 (bookworm) Stable
- **Desktop:** KDE Plasma
- **License:** GPL v3

## System Requirements

| Minimum | Recommended |
|---------|-------------|
| 64-bit (amd64) CPU | Modern multi-core CPU |
| 4 GB RAM | 8 GB RAM or more |
| 20 GB free disk space | 40 GB free disk space (SSD) |
| UEFI or BIOS boot | UEFI boot |
| Internet connection (during install) | Wired/Ethernet recommended |

## Features

### Shared Windows + macOS Strengths

- **Hybrid Desktop (KDE Plasma):** macOS-style top bar (Global Menu), smart bottom Dock + Windows-style functional start menu and window snapping by dragging to screen corners.
- **Universal Search:** Central search bar opening files, apps, settings, web search and calculator/unit converter with a single shortcut.
- **Zero Terminal Needed:** Smart installer recognizing Windows (.exe/.msi), macOS (.dmg) or Linux (.deb, Flatpak, AppImage) installers with a double-click, plus ready Wine/Bottles/Proton gaming stack.
- **Quick Preview & Clipboard:** Instant preview (Quick Look) with the Space key and advanced clipboard history.
- **Privacy & Speed:** Telemetry-free, no forced reboot mandates, low RAM consumption on a smooth Debian Stable architecture.

### 5 Unique Nexora Tools (Nexora Signature)

1. **Nexora Morph** — One-click appearance and behavior changer. Switch between Hybrid / Classic Windows / Pure macOS layouts.
2. **Nexora Core** — One-click system resource optimizer and profile manager. Gaming & Performance / Silent & Battery / Developer & Productivity modes.
3. **Nexora Hub** — Combines application center, driver manager (NVIDIA/AMD/Wi-Fi) and system cleaner in a single modern window.
4. **Nexora Guard** — Automatically takes a silent system snapshot before major updates or package installs; revert to 10 seconds ago from the GRUB boot screen.
5. **Nexora Flow** — One-click scenario manager (Coding, Gaming, Design) that opens relevant apps in a specific screen layout and filters notifications.

## Download

- **ISO:** `nexora-1-amd64.iso` (~2.1 GB)
- **Download:** [SourceForge — NexoraOS](https://sourceforge.net/projects/nexoraos/files/latest/download)
- **Installation:** Write the ISO to a USB drive (Rufus / balenaEtcher / `dd`) and boot your computer from USB. The Calamares installer wizard will guide you.

## Project Structure

```
nexora-1-build/
├── config/
│   ├── includes.chroot/
│   │   ├── etc/os-release
│   │   └── usr/local/bin/
│   │       ├── nexora-morph
│   │       ├── nexora-core
│   │       ├── nexora-hub
│   │       ├── nexora-guard
│   │       └── nexora-flow
│   └── package-lists/
│       └── nexora.list.chroot
├── packages/
│   └── essential.packages
├── tools/
│   ├── nexora_morph.py
│   ├── nexora_core.py
│   ├── nexora_hub.py
│   ├── nexora_guard.py
│   └── nexora_flow.py
├── setup_nexora.sh
└── build_iso.sh
```

## Development

```bash
# Run setup script
chmod +x setup_nexora.sh
./setup_nexora.sh

# Copy tools
cp nexora_*.py ~/nexora-1-build/tools/

# Build ISO
chmod +x build_iso.sh
./build_iso.sh
```

## Contributing

Pull requests and issues are welcome. Please submit your changes clearly and tested.

## License

This project is released under the **GPL v3** license. See the `LICENSE` file for details.