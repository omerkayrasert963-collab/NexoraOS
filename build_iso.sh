#!/bin/bash
set -e

if [ "$EUID" -ne 0 ]; then
  echo "Lütfen bu betiği sudo ile çalıştırın: sudo $0"
  exit 1
fi

BASE_DIR="/home/nexora/nexora-1-build"
BUILD_DIR="$BASE_DIR/iso-build"
TOOLS_DIR="$BASE_DIR/tools"

rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

lb config \
    --distribution bookworm \
    --architectures amd64 \
    --archive-areas "main contrib non-free non-free-firmware" \
    --iso-application "Nexora 1" \
    --iso-volume "NEXORA_1"

mkdir -p config/package-lists
cat > config/package-lists/nexora.list.chroot << 'PKGS'
kde-plasma-desktop
sddm
network-manager
firefox-esr
flatpak
timeshift
wine
gamemode
python3-pyqt6
calamares
calamares-settings-debian
firmware-linux
firmware-iwlwifi
firmware-realtek
mesa-utils
PKGS

# 1. 5 Özgün Nexora Aracını ISO içine kopyala
mkdir -p config/includes.chroot/usr/local/bin
cp "$TOOLS_DIR/nexora_morph.py" config/includes.chroot/usr/local/bin/nexora-morph
cp "$TOOLS_DIR/nexora_core.py" config/includes.chroot/usr/local/bin/nexora-core
cp "$TOOLS_DIR/nexora_hub.py" config/includes.chroot/usr/local/bin/nexora-hub
cp "$TOOLS_DIR/nexora_guard.py" config/includes.chroot/usr/local/bin/nexora-guard
cp "$TOOLS_DIR/nexora_flow.py" config/includes.chroot/usr/local/bin/nexora-flow
chmod +x config/includes.chroot/usr/local/bin/*

# 2. Başlat Menüsü Kısayolları (.desktop)
mkdir -p config/includes.chroot/usr/share/applications
for tool in morph core hub guard flow; do
  NAME_CAP="$(tr '[:lower:]' '[:upper:]' <<< ${tool:0:1})${tool:1}"
  cat > "config/includes.chroot/usr/share/applications/nexora-${tool}.desktop" << DESK
[Desktop Entry]
Name=Nexora ${NAME_CAP}
Comment=Nexora 1 Özgün Sistem Aracı
Exec=nexora-${tool}
Icon=preferences-system
Terminal=false
Type=Application
Categories=Settings;System;
DESK
done

# 3. İlk Açılışta Otomatik Windows + macOS Hibrit Masaüstü (Üst Bar + Alt Dock) Betiği
mkdir -p config/includes.chroot/etc/xdg/autostart
cat > config/includes.chroot/usr/local/bin/nexora-hybrid-init << 'HYBRID'
#!/bin/bash
MARKER="$HOME/.config/nexora_hybrid_done"
[ -f "$MARKER" ] && exit 0
sleep 3
qdbus-qt5 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
var allPanels = panels();
for (var i = 0; i < allPanels.length; i++) { allPanels[i].remove(); }

// 1. macOS Tarzi Ust Menu Bari
var topBar = new Panel;
topBar.location = "top";
topBar.height = 28;
topBar.addWidget("org.kde.plasma.kickoff");
topBar.addWidget("org.kde.plasma.appmenu");
topBar.addWidget("org.kde.plasma.panelspacer");
topBar.addWidget("org.kde.plasma.systemtray");
topBar.addWidget("org.kde.plasma.digitalclock");

// 2. Ortalanmis Alt Dock
var dock = new Panel;
dock.location = "bottom";
dock.height = 54;
dock.alignment = "center";
dock.lengthMode = "fit";
var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", "applications:systemsettings.desktop,applications:org.kde.dolphin.desktop,applications:firefox-esr.desktop,applications:nexora-morph.desktop,applications:nexora-core.desktop,applications:nexora-hub.desktop,applications:nexora-guard.desktop,applications:nexora-flow.desktop");
'
# Masaustundeki Install Debian ikonunu Nexora 1 yap
if [ -f "$HOME/Desktop/install-debian.desktop" ]; then
  sed -i 's/Name=Install Debian/Name=Nexora 1\x27i Yükle/g' "$HOME/Desktop/install-debian.desktop"
fi
mkdir -p "$HOME/.config"
touch "$MARKER"
HYBRID
chmod +x config/includes.chroot/usr/local/bin/nexora-hybrid-init

cat > config/includes.chroot/etc/xdg/autostart/nexora-hybrid-init.desktop << 'AUTO'
[Desktop Entry]
Type=Application
Name=Nexora Hybrid Layout Init
Exec=/usr/local/bin/nexora-hybrid-init
X-KDE-autostart-after=panel
AUTO

# 4. Sistem Kimliği (/etc/os-release)
mkdir -p config/includes.chroot/etc
cat > config/includes.chroot/etc/os-release << 'OSREL'
NAME="Nexora"
VERSION="1 (Nexora 1)"
ID=nexora
ID_LIKE=debian
PRETTY_NAME="Nexora 1"
VERSION_ID="1"
HOME_URL="https://nexoraos.org"
SUPPORT_URL="https://nexoraos.org"
BUG_REPORT_URL="https://nexoraos.org"
OSREL

lb build

if [ -f "live-image-amd64.hybrid.iso" ]; then
    mv live-image-amd64.hybrid.iso "$BASE_DIR/nexora-1-amd64.iso"
elif [ -f "binary.hybrid.iso" ]; then
    mv binary.hybrid.iso "$BASE_DIR/nexora-1-amd64.iso"
elif [ -f "binary.iso" ]; then
    mv binary.iso "$BASE_DIR/nexora-1-amd64.iso"
else
    echo "Hata: ISO dosyası bulunamadı!" >&2
    exit 1
fi

chown nexora:nexora "$BASE_DIR/nexora-1-amd64.iso"
echo "Nexora 1 Tam Sürüm ISO başarıyla oluşturuldu: $BASE_DIR/nexora-1-amd64.iso"
