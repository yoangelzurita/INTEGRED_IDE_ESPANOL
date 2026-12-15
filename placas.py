"""Catálogo de placas soportadas por Integrated (FQBN de Arduino CLI)."""

# nombre visible → (fqbn, baudio_recomendado, core_necesario)
PLACAS = {
    "ESP32 S2 Mini": ("esp32:esp32:lolin_s2_mini", 115200, "esp32:esp32"),
    "ESP32 Dev Module": ("esp32:esp32:esp32", 115200, "esp32:esp32"),
    "kit_educativo_pequeños_ingenieros": ("esp32:esp32:esp32", 115200, "esp32:esp32"),
    "ESP32-S3 Dev Module": ("esp32:esp32:esp32s3", 115200, "esp32:esp32"),
    "ESP32-C3 Dev Module": ("esp32:esp32:esp32c3", 115200, "esp32:esp32"),
    "ESP8266 NodeMCU": ("esp8266:esp8266:nodemcuv2", 115200, "esp8266:esp8266"),
    "Arduino Uno": ("arduino:avr:uno", 9600, "arduino:avr"),
    "Arduino Nano": ("arduino:avr:nano", 9600, "arduino:avr"),
    "Arduino Mega 2560": ("arduino:avr:mega", 9600, "arduino:avr"),
    "Arduino Leonardo": ("arduino:avr:leonardo", 9600, "arduino:avr"),
    "Arduino Micro": ("arduino:avr:micro", 9600, "arduino:avr"),
    "Arduino Pro Mini": ("arduino:avr:pro", 9600, "arduino:avr"),
}

# URLs de índices adicionales para cores de terceros
CORE_INDEX_URLS = [
    "https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json",
    "https://arduino.esp8266.com/stable/package_esp8266com_index.json",
]

LIBRERIAS_POR_PLACA = {
    "kit_educativo_pequeños_ingenieros": (
        "Adafruit SSD1306",
        "Adafruit NeoPixel",
    ),
}


def nombres_placas():
    return list(PLACAS.keys())


def info_placa(nombre: str):
    return PLACAS.get(nombre)


def fqbn_de(nombre: str):
    info = PLACAS.get(nombre)
    return info[0] if info else None


def baud_de(nombre: str, default: int = 115200):
    info = PLACAS.get(nombre)
    return info[1] if info else default


def core_de(nombre: str):
    info = PLACAS.get(nombre)
    return info[2] if info else None


def librerias_de(nombre: str):
    return LIBRERIAS_POR_PLACA.get(nombre, ())
