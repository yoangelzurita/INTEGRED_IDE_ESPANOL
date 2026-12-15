# Empaquetar Integrated

Los instaladores empaquetan la aplicación y Arduino CLI. Los cores de Arduino y
las bibliotecas requeridas por el kit educativo (OLED y matriz LED) se descargan
desde el menú **Proyecto → Instalar soporte de la placa actual**.

## Windows

1. Instala Python, las dependencias de compilación y [Inno Setup 6](https://jrsoftware.org/isinfo.php).
2. Deja `arduino-cli.exe` en la raíz del proyecto.
3. En PowerShell, desde la raíz del proyecto, ejecuta:

   ```powershell
   python -m pip install -r requirements-build.txt
   powershell -ExecutionPolicy Bypass -File .\packaging\build_windows.ps1
   ```

El instalador queda en `packaging\output`.

## Linux

Construye el AppImage en Linux; los ejecutables PyInstaller no son portables
entre Windows y Linux.

1. Instala Python, Tkinter para tu distribución, `arduino-cli`,
   `requirements-build.txt` y `appimagetool`.
2. Desde la raíz del proyecto, ejecuta:

   ```sh
   python3 -m pip install -r requirements-build.txt
   bash packaging/build_linux_appimage.sh
   ```

Si `arduino-cli` no está en el `PATH`, define `ARDUINO_CLI` con la ruta al
ejecutable. El AppImage queda en `packaging/output`. El usuario debe tener
permisos para acceder al puerto serie; en algunas distribuciones esto requiere
pertenecer al grupo `dialout` y volver a iniciar sesión.
Para ejecutarlo, dale permisos con `chmod +x` y ábrelo; si la distribución no
tiene FUSE 2 disponible, instala el paquete de compatibilidad FUSE 2 de esa
distribución antes de ejecutar el AppImage.
El script reconoce `x86_64` y `aarch64` y construye para la arquitectura del
sistema donde se ejecuta.

La configuración se guarda en el directorio de usuario y la caché de
compilación en el directorio de caché del usuario, no junto al instalador.

## Publicar desde GitHub

El workflow `.github/workflows/build-installers.yml` crea los dos instaladores
con `workflow_dispatch`. Al subir una etiqueta `vX.Y.Z`, también adjunta los
instaladores a un GitHub Release con notas generadas automáticamente. Por
ejemplo:

```sh
git tag v0.1.0
git push origin v0.1.0
```

El repositorio debe permitir GitHub Actions y la creación de releases para el
`GITHUB_TOKEN` del workflow. Los resultados de compilaciones manuales quedan
disponibles como artifacts de Actions durante 30 días.
