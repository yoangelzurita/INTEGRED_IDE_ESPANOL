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
    --add-data "$PROJECT_ROOT/assets/integrated_logo.png:assets" \
    --add-binary "$CLI_PATH:." main.py

rm -rf "$APP_DIR"
mkdir -p "$APP_DIR/usr/bin" "$APP_DIR/usr/share/icons/hicolor/256x256/apps" "$OUTPUT_DIR"
cp -a "$DIST_DIR" "$APP_DIR/usr/bin/Integrated"
cp "$PROJECT_ROOT/assets/integrated_logo.png" \
    "$APP_DIR/usr/share/icons/hicolor/256x256/apps/integrated.png"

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

cp "$PROJECT_ROOT/assets/integrated_logo.png" "$APP_DIR/integrated.png"
ln -s usr/share/icons/hicolor/256x256/apps/integrated.png "$APP_DIR/.DirIcon"

"$APPIMAGETOOL" "$APP_DIR" "$OUTPUT_DIR/Integrated-$APP_VERSION-$HOST_ARCH.AppImage"
