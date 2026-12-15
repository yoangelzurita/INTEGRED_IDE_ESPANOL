#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLI_PATH="${ARDUINO_CLI:-$(command -v arduino-cli || true)}"
APPIMAGETOOL="${APPIMAGETOOL:-appimagetool}"
DIST_DIR="$PROJECT_ROOT/dist/Integrated"
APP_DIR="$PROJECT_ROOT/packaging/AppDir"
OUTPUT_DIR="$PROJECT_ROOT/packaging/output"
APP_VERSION="${INTEGRATED_VERSION:-0.1.0}"
HOST_ARCH="$(uname -m)"

if [[ "$(uname -s)" != "Linux" ]]; then
    echo "Este script debe ejecutarse en Linux." >&2
    exit 1
fi
case "$HOST_ARCH" in
    x86_64|aarch64) ;;
    *)
        echo "Arquitectura Linux no soportada para AppImage: $HOST_ARCH" >&2
        exit 1
        ;;
esac
if [[ -z "$CLI_PATH" || ! -x "$CLI_PATH" ]]; then
    echo "Instala arduino-cli o define ARDUINO_CLI con la ruta a su ejecutable." >&2
    exit 1
fi
CLI_PATH="$(realpath "$CLI_PATH")"
if ! command -v "$APPIMAGETOOL" >/dev/null 2>&1; then
    echo "No se encontró appimagetool; instálalo y vuelve a ejecutar este script." >&2
    exit 1
fi

cd "$PROJECT_ROOT"
python3 -m PyInstaller --noconfirm --clean --onedir --name Integrated \
    --collect-all serial \
    --add-data "$PROJECT_ROOT/assets/portada_integrated.png:assets" \
    --add-binary "$CLI_PATH:." main.py

rm -rf "$APP_DIR"
mkdir -p "$APP_DIR/usr/bin" "$APP_DIR/usr/share/icons/hicolor/128x128/apps" "$OUTPUT_DIR"
cp -a "$DIST_DIR" "$APP_DIR/usr/bin/Integrated"

cat > "$APP_DIR/AppRun" <<'APPRUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/Integrated/Integrated" "$@"
APPRUN
chmod +x "$APP_DIR/AppRun"

cat > "$APP_DIR/Integrated.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Integrated
Comment=Entorno de desarrollo en español para Arduino
Exec=AppRun
Icon=integrated
Categories=Development;IDE;
Terminal=false
DESKTOP

python3 - "$APP_DIR/usr/share/icons/hicolor/128x128/apps/integrated.png" <<'PY'
import struct
import sys
import zlib

size = 128
rows = []
for y in range(size):
    row = bytearray([0])
    for x in range(size):
        color = (13, 17, 23, 255)
        if 16 <= x < 112 and 16 <= y < 112:
            color = (35, 134, 54, 255)
        if (34 <= x < 94 and 30 <= y < 43) or \
                (57 <= x < 71 and 43 <= y < 85) or \
                (34 <= x < 94 and 85 <= y < 98):
            color = (230, 237, 243, 255)
        row.extend(color)
    rows.append(bytes(row))

def chunk(name, data):
    return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data) & 0xFFFFFFFF)

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">2I5B", size, size, 8, 6, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(b"".join(rows)))
png += chunk(b"IEND", b"")
with open(sys.argv[1], "wb") as icon:
    icon.write(png)
PY
cp "$APP_DIR/usr/share/icons/hicolor/128x128/apps/integrated.png" "$APP_DIR/integrated.png"
ln -s usr/share/icons/hicolor/128x128/apps/integrated.png "$APP_DIR/.DirIcon"

"$APPIMAGETOOL" "$APP_DIR" "$OUTPUT_DIR/Integrated-$APP_VERSION-$HOST_ARCH.AppImage"
