"""Traductor de español natural (.int_esp) a C++ / Arduino."""

from __future__ import annotations

import json
import re

TIPOS = {
    "entero": ("int", "0"),
    "decimal": ("float", "0.0"),
    "texto": ("String", '""'),
    "verdadero o falso": ("bool", "false"),
}
OPERANDO_NUMERICO = r"(?:-?\d+(?:\.\d+)?|[A-Za-z_][A-Za-z0-9_]*)"
MOTOR_PASO_A_PASO_CPP = """void __integratedStepperMove(long steps, bool forward) {
  static const uint8_t sequence[8][4] = {
    {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
    {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1}
  };
  static int position = 0;
  unsigned long count = (unsigned long)labs(steps);
  for (unsigned long i = 0; i < count; ++i) {
    position = (position + (forward ? 1 : 7)) % 8;
    digitalWrite(16, sequence[position][0]);
    digitalWrite(17, sequence[position][1]);
    digitalWrite(5, sequence[position][2]);
    digitalWrite(18, sequence[position][3]);
    delay(2);
  }
}
void __integratedStepperRelease() {
  digitalWrite(16, LOW);
  digitalWrite(17, LOW);
  digitalWrite(5, LOW);
  digitalWrite(18, LOW);
}"""
DISPLAY_7_SEGMENTOS_CPP = """void __integratedTMStart() {
  digitalWrite(27, HIGH);
  digitalWrite(14, HIGH);
  delayMicroseconds(2);
  digitalWrite(14, LOW);
  delayMicroseconds(2);
  digitalWrite(27, LOW);
}
void __integratedTMStop() {
  digitalWrite(27, LOW);
  digitalWrite(14, LOW);
  delayMicroseconds(2);
  digitalWrite(27, HIGH);
  delayMicroseconds(2);
  digitalWrite(14, HIGH);
}
void __integratedTMWrite(uint8_t value) {
  for (uint8_t bit = 0; bit < 8; ++bit) {
    digitalWrite(27, LOW);
    digitalWrite(14, value & 0x01);
    delayMicroseconds(2);
    digitalWrite(27, HIGH);
    delayMicroseconds(2);
    value >>= 1;
  }
  digitalWrite(27, LOW);
  pinMode(14, INPUT);
  digitalWrite(27, HIGH);
  delayMicroseconds(2);
  digitalWrite(27, LOW);
  pinMode(14, OUTPUT);
}
void __integratedTMShow(long value) {
  static const uint8_t digits[10] = {
    0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f
  };
  bool negative = value < 0;
  if (value > 9999) value = 9999;
  if (value < -999) value = -999;
  unsigned long number = (unsigned long)(negative ? -value : value);
  uint8_t segments[4];
  for (int i = 3; i >= 0; --i) {
    uint8_t digit = number % 10;
    number /= 10;
    segments[i] = (i < 3 && number == 0 && digit == 0) ? 0 : digits[digit];
  }
  if (negative) segments[0] = 0x40;
  __integratedTMStart();
  __integratedTMWrite(0x40);
  __integratedTMStop();
  __integratedTMStart();
  __integratedTMWrite(0xc0);
  for (uint8_t segment : segments) __integratedTMWrite(segment);
  __integratedTMStop();
  __integratedTMStart();
  __integratedTMWrite(0x8f);
  __integratedTMStop();
}
void __integratedTMClear() {
  __integratedTMStart();
  __integratedTMWrite(0x40);
  __integratedTMStop();
  __integratedTMStart();
  __integratedTMWrite(0xc0);
  for (uint8_t i = 0; i < 4; ++i) __integratedTMWrite(0x00);
  __integratedTMStop();
  __integratedTMStart();
  __integratedTMWrite(0x8f);
  __integratedTMStop();
}"""
ESP32_SERVO_CPP = """uint8_t __integratedServoPin;
void __integratedServoAttach(uint8_t pin) {
  __integratedServoPin = pin;
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(pin, 50, 16);
#else
  ledcSetup(15, 50, 16);
  ledcAttachPin(pin, 15);
#endif
}
void __integratedServoWrite(long angle) {
  angle = constrain(angle, 0, 180);
  uint32_t pulseWidth = 500 + (uint32_t)angle * 2000 / 180;
  uint32_t duty = pulseWidth * 65535UL / 20000UL;
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(__integratedServoPin, duty);
#else
  ledcWrite(15, duty);
#endif
}"""


class TraductorError(ValueError):
    """Error de sintaxis con diagnósticos asociados a líneas del programa."""

    def __init__(self, errores: list[str]):
        self.errores = errores
        super().__init__("\n".join(errores))


def _reemplazar_operadores(condicion: str) -> str:
    reemplazos = [
        (" es mayor o igual a ", " >= "),
        (" es menor o igual a ", " <= "),
        (" es mayor a ", " > "),
        (" es menor a ", " < "),
        (" es diferente a ", " != "),
        (" no es igual a ", " != "),
        (" es igual a ", " == "),
        (" y ", " && "),
        (" o ", " || "),
        (" no ", " !"),
    ]
    for es, op in reemplazos:
        condicion = re.sub(re.escape(es), op, condicion, flags=re.IGNORECASE)
    return condicion


def _indent(nivel: int) -> str:
    return "  " * max(nivel, 1)


def _pin_analog(pin_val: str, fqbn: str | None = None) -> str:
    pin_val = pin_val.upper()
    if pin_val.startswith("GPIO"):
        pin_val = pin_val[4:]
    if pin_val.isdigit():
        return pin_val if fqbn is not None and fqbn.startswith("esp32:") else f"A{pin_val}"
    return pin_val


def _literal_cpp(texto: str) -> str:
    return '"' + texto.replace("\\", "\\\\").replace('"', '\\"') + '"'


def traducir_codigo(
    codigo_espanol: str,
    baud_default: int = 115200,
    fqbn: str | None = None,
) -> str:
    """Convierte código en español a un sketch Arduino completo."""
    lineas = codigo_espanol.split("\n")

    includes = ["#include <Arduino.h>"]
    extras_globales: list[str] = []
    variables_globales: list[str] = []
    cpp_setup = ["void setup() {"]
    cpp_loop = ["void loop() {"]

    seccion_actual = "global"
    bloques: list[dict[str, object]] = []
    errores: list[str] = []
    baud_personalizado = None
    usa_serial = False
    usa_servo = False
    usa_servo_esp32 = False
    usa_oled = False
    oled_iniciado = False
    usa_matriz_led = False
    matriz_led_iniciada = False
    usa_display_7_segmentos = False
    usa_motor_paso_a_paso = False
    motor_paso_a_paso_configurado = False
    motores: dict[str, tuple[str, str, str]] = {}  # nombre → (pwm, in1, in2)
    tipos_variables: dict[str, str] = {}
    ultra_trig = None
    ultra_echo = None
    wifi_family: str | None = None
    access_point: tuple[str, str] | None = None
    access_point_started = False
    web_server_port: str | None = None
    web_routes: list[tuple[str, str]] = []
    web_server_served = False

    def agregar_include(inc: str):
        if inc not in includes:
            includes.append(inc)

    def agregar(codigo: str):
        if seccion_actual == "loop":
            cpp_loop.append(f"{_indent(len(bloques) + 1)}{codigo}")
        elif seccion_actual == "setup":
            cpp_setup.append(f"  {codigo}")
        else:
            errores.append(f"Comando fuera de sección: {codigo}")

    for num, linea in enumerate(lineas, start=1):
        l = linea.strip()
        l_lower = l.lower()
        if not l or l_lower.startswith("//"):
            continue

        # --- Secciones ---
        if l_lower == "al iniciar":
            if bloques:
                errores.append(f"Línea {num}: hay un bloque sin cerrar antes de 'al iniciar'")
                bloques.clear()
            seccion_actual = "setup"
            continue

        if l_lower == "repetir siempre":
            if bloques:
                errores.append(f"Línea {num}: hay un bloque sin cerrar antes de 'repetir siempre'")
                bloques.clear()
            seccion_actual = "loop"
            continue

        if l_lower in ("fin si", "terminar si", "cerrar si"):
            if seccion_actual != "loop" or not bloques or bloques[-1]["tipo"] != "si":
                errores.append(f"Línea {num}: 'fin si' no corresponde a un bloque 'si' abierto")
            else:
                bloques.pop()
                cpp_loop.append(f"{_indent(len(bloques) + 1)}}}")
            continue

        if l_lower.startswith("velocidad serie"):
            m = re.fullmatch(r"velocidad serie\s*(\d+)", l, re.IGNORECASE)
            if m:
                baud_personalizado = int(m.group(1))
                usa_serial = True
            else:
                errores.append(f"Línea {num}: velocidad serie inválida")
            continue

        if l_lower.startswith("configurar punto de acceso"):
            m = re.fullmatch(
                r'configurar punto de acceso nombre\s+("(?:\\.|[^"\\])*")\s+clave\s+("(?:\\.|[^"\\])*")',
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(
                    f'Línea {num}: usa configurar punto de acceso nombre "SSID" clave "CONTRASEÑA"'
                )
                continue
            if access_point is not None:
                errores.append(f"Línea {num}: el punto de acceso ya está configurado")
                continue
            try:
                ssid, password = json.loads(m.group(1)), json.loads(m.group(2))
            except json.JSONDecodeError:
                errores.append(f"Línea {num}: SSID o contraseña entre comillas no válido")
                continue
            if not 1 <= len(ssid.encode("utf-8")) <= 32:
                errores.append(f"Línea {num}: el SSID debe tener entre 1 y 32 bytes UTF-8")
                continue
            if not 8 <= len(password.encode("utf-8")) <= 63:
                errores.append(f"Línea {num}: la contraseña Wi-Fi debe tener entre 8 y 63 bytes UTF-8")
                continue
            if any(ord(char) < 32 or ord(char) == 127 for char in ssid + password):
                errores.append(f"Línea {num}: SSID y contraseña no pueden contener controles")
                continue
            if fqbn is None or not (fqbn.startswith("esp32:") or fqbn.startswith("esp8266:")):
                errores.append(f"Línea {num}: el punto de acceso solo es compatible con placas ESP32/ESP8266")
                continue
            wifi_family = "esp32" if fqbn.startswith("esp32:") else "esp8266"
            access_point = (ssid, password)
            if wifi_family == "esp32":
                agregar_include("#include <WiFi.h>")
            else:
                agregar_include("#include <ESP8266WiFi.h>")
            continue

        if l_lower == "iniciar punto de acceso":
            if access_point is None:
                errores.append(f"Línea {num}: configura primero el punto de acceso")
            elif seccion_actual != "setup":
                errores.append(f"Línea {num}: inicia el punto de acceso dentro de 'al iniciar'")
            elif access_point_started:
                errores.append(f"Línea {num}: el punto de acceso ya fue iniciado")
            else:
                if wifi_family == "esp8266":
                    cpp_setup.append("  WiFi.mode(WIFI_AP);")
                cpp_setup.append(
                    f"  WiFi.softAP({_literal_cpp(access_point[0])}, {_literal_cpp(access_point[1])});"
                )
                access_point_started = True
            continue

        if l_lower.startswith("crear servidor web en puerto"):
            m = re.fullmatch(r"crear servidor web en puerto\s+(\d+)", l, re.IGNORECASE)
            if not m:
                errores.append(f"Línea {num}: usa crear servidor web en puerto N")
            elif access_point is None:
                errores.append(f"Línea {num}: configura primero un punto de acceso")
            elif seccion_actual != "setup":
                errores.append(f"Línea {num}: crea el servidor dentro de 'al iniciar'")
            elif web_server_port is not None:
                errores.append(f"Línea {num}: el servidor web ya está creado")
            elif not 1 <= int(m.group(1)) <= 65535:
                errores.append(f"Línea {num}: el puerto debe estar entre 1 y 65535")
            else:
                web_server_port = m.group(1)
                server_type = "WebServer" if wifi_family == "esp32" else "ESP8266WebServer"
                server_header = "#include <WebServer.h>" if wifi_family == "esp32" else "#include <ESP8266WebServer.h>"
                agregar_include(server_header)
                extras_globales.append(f"{server_type} __integratedServer({web_server_port});")
            continue

        if l_lower.startswith("agregar ruta web"):
            m = re.fullmatch(
                r'agregar ruta web\s+("(?:\\.|[^"\\])*")\s+con html\s+("(?:\\.|[^"\\])*")',
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(
                    f'Línea {num}: usa agregar ruta web "/" con html "<h1>...</h1>"'
                )
                continue
            if web_server_port is None:
                errores.append(f"Línea {num}: crea primero el servidor web")
                continue
            if seccion_actual != "setup":
                errores.append(f"Línea {num}: agrega rutas dentro de 'al iniciar'")
                continue
            try:
                route, html = json.loads(m.group(1)), json.loads(m.group(2))
            except json.JSONDecodeError:
                errores.append(f"Línea {num}: la ruta o el HTML no forman una cadena válida")
                continue
            if not route.startswith("/") or any(ord(char) < 32 for char in route + html):
                errores.append(f"Línea {num}: la ruta debe comenzar con / y no se permiten controles")
                continue
            if any(existing_route == route for existing_route, _ in web_routes):
                errores.append(f"Línea {num}: la ruta {route!r} ya está definida")
                continue
            web_routes.append((route, html))
            cpp_setup.append(
                f"  __integratedServer.on({_literal_cpp(route)}, []() {{ "
                f'__integratedServer.send(200, "text/html; charset=utf-8", {_literal_cpp(html)}); '
                "});"
            )
            continue

        if l_lower == "atender servidor web":
            if web_server_port is None:
                errores.append(f"Línea {num}: crea primero el servidor web")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: atiende el servidor web dentro de 'repetir siempre'")
            else:
                agregar("__integratedServer.handleClient();")
                web_server_served = True
            continue

        # --- Variables ---
        if l_lower.startswith("variable "):
            m = re.fullmatch(
                r"variable\s+(texto|entero|decimal|verdadero o falso)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                tipo_es, var_name = m.group(1).lower(), m.group(2)
                tipo_cpp, valor = TIPOS[tipo_es]
                if var_name in tipos_variables:
                    errores.append(f"Línea {num}: variable '{var_name}' declarada más de una vez")
                else:
                    tipos_variables[var_name] = tipo_cpp
                    variables_globales.append(f"{tipo_cpp} {var_name} = {valor};")
            else:
                errores.append(f"Línea {num}: declaración de variable inválida")
            continue

        if l_lower.startswith("asignar "):
            m = re.fullmatch(r"asignar\s+(\w+)\s*=\s*(.+)", l, re.IGNORECASE)
            if m and seccion_actual != "global":
                agregar(f"{m.group(1)} = {m.group(2)};")
            else:
                errores.append(f"Línea {num}: asignación inválida o fuera de una sección")
            continue

        # --- Configurar pin ---
        if l_lower.startswith("configurar pin"):
            m = re.fullmatch(
                r"configurar pin\s*(\d+)\s*,\s*(salida|entrada con resistencia|entrada)",
                l,
                re.IGNORECASE,
            )
            if m:
                pin, modo_txt = m.group(1), m.group(2).lower()
                if modo_txt == "salida":
                    modo = "OUTPUT"
                elif "resistencia" in modo_txt:
                    modo = "INPUT_PULLUP"
                else:
                    modo = "INPUT"
                if seccion_actual == "loop":
                    agregar(f"pinMode({pin}, {modo});")
                else:
                    cpp_setup.append(f"  pinMode({pin}, {modo});")
            else:
                errores.append(f"Línea {num}: configuración de pin inválida")
            continue

        # --- Configurar ultrasonido ---
        if l_lower.startswith("configurar ultrasonido"):
            m = re.fullmatch(
                r"configurar ultrasonido\s+trig\s+(\d+)\s+echo\s+(\d+)", l, re.IGNORECASE,
            )
            if m:
                if ultra_trig is not None:
                    errores.append(f"Línea {num}: ultrasonido ya configurado")
                else:
                    ultra_trig, ultra_echo = m.group(1), m.group(2)
                    cpp_setup.append(f"  pinMode({ultra_trig}, OUTPUT);")
                    cpp_setup.append(f"  pinMode({ultra_echo}, INPUT);")
            else:
                errores.append(f"Línea {num}: configuración de ultrasonido inválida")
            continue

        # --- Configurar servo ---
        if l_lower.startswith("configurar servo"):
            m = re.fullmatch(r"configurar servo\s+pin\s+(\d+)", l, re.IGNORECASE)
            if m:
                if usa_servo:
                    errores.append(f"Línea {num}: servo ya configurado")
                else:
                    usa_servo = True
                    if fqbn is not None and fqbn.startswith("esp32:"):
                        usa_servo_esp32 = True
                        agregar_include("#include <esp_arduino_version.h>")
                        extras_globales.append(ESP32_SERVO_CPP)
                        cpp_setup.append(f"  __integratedServoAttach({m.group(1)});")
                    else:
                        agregar_include("#include <Servo.h>")
                        extras_globales.append("Servo __servoIntegrated;")
                        cpp_setup.append(f"  __servoIntegrated.attach({m.group(1)});")
            else:
                errores.append(f"Línea {num}: configuración de servo inválida")
            continue

        if l_lower == "configurar motor paso a paso del kit":
            if fqbn is None or not fqbn.startswith("esp32:"):
                errores.append(f"Línea {num}: el motor paso a paso del kit requiere una placa ESP32")
            elif seccion_actual != "setup":
                errores.append(f"Línea {num}: configura el motor paso a paso dentro de 'al iniciar'")
            elif motor_paso_a_paso_configurado:
                errores.append(f"Línea {num}: el motor paso a paso ya está configurado")
            else:
                usa_motor_paso_a_paso = True
                motor_paso_a_paso_configurado = True
            continue

        # --- Configurar motor ---
        if l_lower.startswith("configurar motor"):
            m = re.fullmatch(
                r"configurar motor\s+(izquierdo|derecho|a|b)\s+pwm\s+(\d+)\s+in1\s+(\d+)\s+in2\s+(\d+)",
                l,
                re.IGNORECASE,
            )
            if m:
                nombre, pwm, in1, in2 = m.group(1).lower(), m.group(2), m.group(3), m.group(4)
                if nombre in motores:
                    errores.append(f"Línea {num}: motor '{nombre}' ya configurado")
                else:
                    motores[nombre] = (pwm, in1, in2)
                    cpp_setup.append(f"  pinMode({pwm}, OUTPUT);")
                    cpp_setup.append(f"  pinMode({in1}, OUTPUT);")
                    cpp_setup.append(f"  pinMode({in2}, OUTPUT);")
            else:
                errores.append(f"Línea {num}: configuración de motor inválida")
            continue

        if l_lower == "iniciar oled del kit":
            if fqbn is None or not fqbn.startswith("esp32:"):
                errores.append(f"Línea {num}: la pantalla OLED del kit requiere una placa ESP32")
            elif seccion_actual != "setup":
                errores.append(f"Línea {num}: inicia la pantalla OLED dentro de 'al iniciar'")
            elif oled_iniciado:
                errores.append(f"Línea {num}: la pantalla OLED ya está iniciada")
            else:
                usa_oled = True
                oled_iniciado = True
            continue

        if l_lower == "iniciar matriz led del kit":
            if fqbn is None or not fqbn.startswith("esp32:"):
                errores.append(f"Línea {num}: la matriz LED del kit requiere una placa ESP32")
            elif seccion_actual != "setup":
                errores.append(f"Línea {num}: inicia la matriz LED dentro de 'al iniciar'")
            elif matriz_led_iniciada:
                errores.append(f"Línea {num}: la matriz LED ya está iniciada")
            else:
                usa_matriz_led = True
                matriz_led_iniciada = True
            continue

        if seccion_actual == "global":
            errores.append(f"Línea {num}: '{l}' debe ir dentro de 'al iniciar' o 'repetir siempre'")
            continue

        if l_lower.startswith("mostrar en oled"):
            m = re.fullmatch(
                r'mostrar en oled\s+("(?:\\.|[^"\\])*")\s+x\s+(\d+)\s+y\s+(\d+)',
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(f'Línea {num}: usa mostrar en oled "texto" x X y Y')
            elif not oled_iniciado:
                errores.append(f"Línea {num}: inicia primero la pantalla OLED del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: escribe en la pantalla OLED dentro de 'repetir siempre'")
            else:
                try:
                    texto_oled = json.loads(m.group(1))
                except json.JSONDecodeError:
                    errores.append(f"Línea {num}: texto OLED entre comillas no válido")
                else:
                    x, y = int(m.group(2)), int(m.group(3))
                    if x > 127 or y > 63:
                        errores.append(f"Línea {num}: las coordenadas OLED deben estar entre x=0..127 e y=0..63")
                    else:
                        usa_oled = True
                        agregar(
                            f"__integratedOled.setCursor({x}, {y}); "
                            f"__integratedOled.print({_literal_cpp(texto_oled)});"
                        )
            continue

        if l_lower.startswith("mostrar valor ") and " en oled" in l_lower:
            m = re.fullmatch(
                rf"mostrar valor\s+({OPERANDO_NUMERICO})\s+en oled\s+x\s+(\d+)\s+y\s+(\d+)",
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(f"Línea {num}: usa mostrar valor VARIABLE en oled x X y Y")
            elif not oled_iniciado:
                errores.append(f"Línea {num}: inicia primero la pantalla OLED del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: escribe en la pantalla OLED dentro de 'repetir siempre'")
            else:
                x, y = int(m.group(2)), int(m.group(3))
                if x > 127 or y > 63:
                    errores.append(f"Línea {num}: las coordenadas OLED deben estar entre x=0..127 e y=0..63")
                else:
                    usa_oled = True
                    agregar(
                        f"__integratedOled.setCursor({x}, {y}); "
                        f"__integratedOled.print({m.group(1)});"
                    )
            continue

        if l_lower in ("limpiar oled del kit", "actualizar oled del kit"):
            if not oled_iniciado:
                errores.append(f"Línea {num}: inicia primero la pantalla OLED del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: actualiza la pantalla OLED dentro de 'repetir siempre'")
            else:
                usa_oled = True
                if l_lower == "limpiar oled del kit":
                    agregar("__integratedOled.clearDisplay();")
                else:
                    agregar("__integratedOled.display();")
            continue

        if l_lower.startswith("pintar pixel "):
            m = re.fullmatch(
                rf"pintar pixel\s+(\d+)\s+rojo\s+({OPERANDO_NUMERICO})\s+verde\s+({OPERANDO_NUMERICO})\s+azul\s+({OPERANDO_NUMERICO})",
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(f"Línea {num}: usa pintar pixel N rojo R verde G azul B")
            elif not matriz_led_iniciada:
                errores.append(f"Línea {num}: inicia primero la matriz LED del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: pinta la matriz LED dentro de 'repetir siempre'")
            elif int(m.group(1)) > 15:
                errores.append(f"Línea {num}: el índice de pixel debe estar entre 0 y 15")
            else:
                usa_matriz_led = True
                canales = ", ".join(
                    f"(uint8_t)constrain((int)({m.group(i)}), 0, 255)"
                    for i in (2, 3, 4)
                )
                agregar(f"__integratedMatrix.setPixelColor({m.group(1)}, {canales});")
            continue

        if l_lower in ("limpiar matriz led del kit", "actualizar matriz led del kit"):
            if not matriz_led_iniciada:
                errores.append(f"Línea {num}: inicia primero la matriz LED del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: actualiza la matriz LED dentro de 'repetir siempre'")
            else:
                usa_matriz_led = True
                if l_lower == "limpiar matriz led del kit":
                    agregar("__integratedMatrix.clear();")
                agregar("__integratedMatrix.show();")
            continue

        if l_lower.startswith("mostrar valor ") and " en display del kit" in l_lower:
            m = re.fullmatch(
                rf"mostrar valor\s+({OPERANDO_NUMERICO})\s+en display del kit",
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(f"Línea {num}: usa mostrar valor VARIABLE en display del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: actualiza el display dentro de 'repetir siempre'")
            else:
                usa_display_7_segmentos = True
                agregar(f"__integratedTMShow((long)({m.group(1)}));")
            continue

        if l_lower == "limpiar display del kit":
            if seccion_actual != "loop":
                errores.append(f"Línea {num}: actualiza el display dentro de 'repetir siempre'")
            else:
                usa_display_7_segmentos = True
                agregar("__integratedTMClear();")
            continue

        if l_lower.startswith("girar motor paso a paso"):
            m = re.fullmatch(
                rf"girar motor paso a paso\s+({OPERANDO_NUMERICO})\s+pasos\s+(adelante|atras|atrás)",
                l,
                re.IGNORECASE,
            )
            if not m:
                errores.append(f"Línea {num}: usa girar motor paso a paso N pasos adelante o atras")
            elif not motor_paso_a_paso_configurado:
                errores.append(f"Línea {num}: configura primero el motor paso a paso del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: mueve el motor paso a paso dentro de 'repetir siempre'")
            else:
                usa_motor_paso_a_paso = True
                adelante = "true" if m.group(2).lower() == "adelante" else "false"
                agregar(f"__integratedStepperMove((long)({m.group(1)}), {adelante});")
            continue

        if l_lower == "soltar motor paso a paso":
            if not motor_paso_a_paso_configurado:
                errores.append(f"Línea {num}: configura primero el motor paso a paso del kit")
            elif seccion_actual != "loop":
                errores.append(f"Línea {num}: suelta el motor paso a paso dentro de 'repetir siempre'")
            else:
                usa_motor_paso_a_paso = True
                agregar("__integratedStepperRelease();")
            continue

        # --- Serial ---
        if l_lower.startswith("escribir sin salto "):
            mensaje = linea.strip()[18:].strip()
            if mensaje:
                usa_serial = True
                agregar(f"Serial.print({_literal_cpp(mensaje)});")
            else:
                errores.append(f"Línea {num}: falta el texto de 'escribir sin salto'")
            continue

        if l_lower.startswith("escribe "):
            mensaje = linea.strip()[8:].strip()
            if not mensaje:
                errores.append(f"Línea {num}: falta el mensaje de 'escribe'")
            elif "," in mensaje:
                partes = mensaje.split(",", 1)
                texto, expresion = partes[0].strip(), partes[1].strip()
                if not texto or not expresion:
                    errores.append(f"Línea {num}: 'escribe' requiere texto y expresión separados por coma")
                else:
                    usa_serial = True
                    agregar(f"Serial.print({_literal_cpp(texto + ' ')});")
                    agregar(f"Serial.println({expresion});")
            else:
                usa_serial = True
                agregar(f"Serial.println({_literal_cpp(mensaje)});")
            continue

        if l_lower.startswith("leer ") and "pin" not in l_lower and "humedad" not in l_lower and "temperatura" not in l_lower and "luz" not in l_lower and "distancia" not in l_lower:
            m = re.fullmatch(r"leer\s+([A-Za-z_][A-Za-z0-9_]*)", l, re.IGNORECASE)
            if m:
                usa_serial = True
                var_name = m.group(1)
                tipo = tipos_variables.get(var_name)
                if tipo is None:
                    errores.append(f"Línea {num}: variable '{var_name}' no declarada")
                else:
                    agregar("while (Serial.available() == 0) { delay(10); }")
                if tipo == "int":
                    agregar(f"{var_name} = Serial.readStringUntil('\\n').toInt();")
                elif tipo == "float":
                    agregar(f"{var_name} = Serial.readStringUntil('\\n').toFloat();")
                elif tipo == "String":
                    agregar(f"{var_name} = Serial.readStringUntil('\\n');")
                    agregar(f"{var_name}.trim();")
                elif tipo == "bool":
                    agregar(f"{var_name} = Serial.readStringUntil('\\n').toInt() != 0;")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para leer desde el puerto serie")
            continue

        # --- Ultrasonido medir ---
        if l_lower.startswith("medir distancia"):
            m = re.fullmatch(
                r"medir distancia\s+(?:en|para)\s+([A-Za-z_][A-Za-z0-9_]*)", l, re.IGNORECASE,
            )
            if m and ultra_trig and ultra_echo:
                dest = m.group(1)
                agregar(f"digitalWrite({ultra_trig}, LOW);")
                agregar("delayMicroseconds(2);")
                agregar(f"digitalWrite({ultra_trig}, HIGH);")
                agregar("delayMicroseconds(10);")
                agregar(f"digitalWrite({ultra_trig}, LOW);")
                agregar(f"{{ long __dur = pulseIn({ultra_echo}, HIGH); {dest} = __dur * 0.0343 / 2.0; }}")
            elif m:
                errores.append(f"Línea {num}: falta 'configurar ultrasonido trig X echo Y'")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para medir distancia")
            continue

        # --- Sensores analógicos de proyecto ---
        if l_lower.startswith("leer humedad suelo"):
            m = re.fullmatch(
                r"leer humedad suelo\s+((?:GPIO)?\d+|A\d+)\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"{m.group(2)} = analogRead({_pin_analog(m.group(1), fqbn)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para leer humedad del suelo")
            continue

        if l_lower.startswith("leer temperatura lm35"):
            m = re.fullmatch(
                r"leer temperatura lm35\s+((?:GPIO)?\d+|A\d+)\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                pin = _pin_analog(m.group(1), fqbn)
                dest = m.group(2)
                agregar(f"{dest} = (analogRead({pin}) * (3.3 / 4095.0)) * 100.0;")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para leer temperatura LM35")
            continue

        if l_lower.startswith("leer luz"):
            m = re.fullmatch(
                r"leer luz\s+((?:GPIO)?\d+|A\d+)\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"{m.group(2)} = analogRead({_pin_analog(m.group(1), fqbn)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para leer luz")
            continue

        # --- Pin analógico genérico ---
        if "pin analógico" in l_lower or "pin analogico" in l_lower:
            m = re.fullmatch(
                r"(?:leer pin analógico|leer pin analogico)\s*((?:GPIO)?\d+|A\d+)\s*(?:en\s*([A-Za-z_][A-Za-z0-9_]*)|para\s*([A-Za-z_][A-Za-z0-9_]*))?",
                l,
                re.IGNORECASE,
            )
            if m:
                pin_arg = _pin_analog(m.group(1), fqbn)
                variable_destino = m.group(2) or m.group(3)
                if variable_destino:
                    agregar(f"{variable_destino} = analogRead({pin_arg});")
                else:
                    agregar(f"analogRead({pin_arg});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para leer pin analógico")
            continue

        if l_lower.startswith("leer pin digital"):
            m = re.fullmatch(
                r"leer pin digital\s*(\d+)\s*(?:en|para)\s*([A-Za-z_][A-Za-z0-9_]*)", l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"{m.group(2)} = digitalRead({m.group(1)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para leer pin digital")
            continue

        # --- PWM ---
        if l_lower.startswith("escribir pwm") or l_lower.startswith("pwm "):
            m = re.fullmatch(
                r"(?:escribir pwm|pwm)\s*(?:pin\s*)?(\d+)\s*(?:con|a|=)\s*([A-Za-z0-9_]+)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"analogWrite({m.group(1)}, {m.group(2)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para escribir PWM")
            continue

        # --- Servo girar ---
        if l_lower.startswith("girar servo"):
            m = re.fullmatch(
                r"girar servo\s+(?:a|angulo|ángulo)\s+([A-Za-z0-9_]+)", l, re.IGNORECASE,
            )
            if m and usa_servo:
                if usa_servo_esp32:
                    agregar(f"__integratedServoWrite((long)({m.group(1)}));")
                else:
                    agregar(f"__servoIntegrated.write({m.group(1)});")
            elif m:
                errores.append(f"Línea {num}: falta 'configurar servo pin N'")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para girar el servo")
            continue

        # --- Tono / buzzer ---
        if l_lower.startswith("tono pin"):
            m = re.fullmatch(
                r"tono pin\s+(\d+)\s+frecuencia\s+(\d+)\s+duracion\s+(\d+)", l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"tone({m.group(1)}, {m.group(2)}, {m.group(3)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para tono")
            continue

        if l_lower.startswith("silencio pin"):
            m = re.fullmatch(r"silencio pin\s+(\d+)", l, re.IGNORECASE)
            if m:
                agregar(f"noTone({m.group(1)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para silencio")
            continue

        # --- Motores ---
        if l_lower.startswith("motor "):
            m = re.fullmatch(
                r"motor\s+(izquierdo|derecho|a|b)\s+(adelante|atras|atrás|parar)\s*(\d+)?",
                l,
                re.IGNORECASE,
            )
            if m:
                nombre, accion, vel = m.group(1).lower(), m.group(2).lower(), m.group(3) or "200"
                if nombre not in motores:
                    errores.append(f"Línea {num}: motor '{nombre}' no configurado")
                else:
                    pwm, in1, in2 = motores[nombre]
                    if accion == "adelante":
                        agregar(f"digitalWrite({in1}, HIGH);")
                        agregar(f"digitalWrite({in2}, LOW);")
                        agregar(f"analogWrite({pwm}, {vel});")
                    elif accion in ("atras", "atrás"):
                        agregar(f"digitalWrite({in1}, LOW);")
                        agregar(f"digitalWrite({in2}, HIGH);")
                        agregar(f"analogWrite({pwm}, {vel});")
                    else:
                        agregar(f"digitalWrite({in1}, LOW);")
                        agregar(f"digitalWrite({in2}, LOW);")
                        agregar(f"analogWrite({pwm}, 0);")
            else:
                errores.append(f"Línea {num}: instrucción de motor inválida")
            continue

        if l_lower in ("parar motores", "detener motores"):
            if not motores:
                errores.append(f"Línea {num}: no hay motores configurados")
            for pwm, in1, in2 in motores.values():
                agregar(f"digitalWrite({in1}, LOW);")
                agregar(f"digitalWrite({in2}, LOW);")
                agregar(f"analogWrite({pwm}, 0);")
            continue

        # --- Condicionales ---
        if l_lower.startswith("si no") or l_lower == "sino":
            if l_lower not in ("si no", "sino"):
                errores.append(f"Línea {num}: la alternativa debe escribirse exactamente 'si no'")
                continue
            if seccion_actual != "loop" or not bloques or bloques[-1]["tipo"] != "si":
                errores.append(f"Línea {num}: 'si no' no corresponde a un bloque 'si' abierto")
            elif bloques[-1]["sino"]:
                errores.append(f"Línea {num}: un bloque 'si' no puede tener dos alternativas")
            else:
                cpp_loop.append(f"{_indent(len(bloques))}}} else {{")
                bloques[-1]["sino"] = True
            continue

        if l_lower.startswith("si "):
            condicion_original = l[3:].strip()
            if seccion_actual != "loop" or not condicion_original:
                errores.append(f"Línea {num}: condición 'si' inválida o fuera de 'repetir siempre'")
                continue
            condicion = _reemplazar_operadores(condicion_original)
            agregar(f"if ({condicion}) {{")
            bloques.append({"tipo": "si", "sino": False})
            continue

        # --- Bucles ---
        if l_lower.startswith("repetir ") and "veces" in l_lower:
            m = re.fullmatch(r"repetir\s+(\d+)\s+veces", l, re.IGNORECASE)
            if m and seccion_actual == "loop":
                agregar(f"for (int __i = 0; __i < {m.group(1)}; __i++) {{")
                bloques.append({"tipo": "repetir"})
            else:
                errores.append(f"Línea {num}: sintaxis inválida para 'repetir N veces'")
            continue

        if l_lower.startswith("mientras "):
            condicion_original = l[len("mientras"):].strip()
            if seccion_actual != "loop" or not condicion_original:
                errores.append(f"Línea {num}: condición 'mientras' inválida o fuera de 'repetir siempre'")
            else:
                condicion = _reemplazar_operadores(condicion_original)
                agregar(f"while ({condicion}) {{")
                bloques.append({"tipo": "mientras"})
            continue

        if l_lower in ("fin mientras", "fin repetir", "fin bucle"):
            tipo_esperado = {
                "fin mientras": ("mientras",),
                "fin repetir": ("repetir",),
                "fin bucle": ("mientras", "repetir"),
            }[l_lower]
            if seccion_actual != "loop" or not bloques or bloques[-1]["tipo"] not in tipo_esperado:
                errores.append(f"Línea {num}: '{l}' no corresponde a un bucle abierto")
            else:
                bloques.pop()
                cpp_loop.append(f"{_indent(len(bloques) + 1)}}}")
            continue

        if l_lower == "romper":
            if not any(bloque["tipo"] in ("mientras", "repetir") for bloque in bloques):
                errores.append(f"Línea {num}: 'romper' debe estar dentro de un bucle")
            else:
                agregar("break;")
            continue

        if l_lower == "continuar":
            if not any(bloque["tipo"] in ("mientras", "repetir") for bloque in bloques):
                errores.append(f"Línea {num}: 'continuar' debe estar dentro de un bucle")
            else:
                agregar("continue;")
            continue

        # --- Digital write ---
        if l_lower.startswith("hacer que pin") or l_lower.startswith("digital"):
            m = re.fullmatch(
                r"(?:hacer que pin|digital)\s*(\d+)\s*,\s*(encendido|apagado|alto|bajo)",
                l,
                re.IGNORECASE,
            )
            if m:
                estado = "HIGH" if m.group(2).lower() in ("encendido", "alto") else "LOW"
                agregar(f"digitalWrite({m.group(1)}, {estado});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para escribir pin digital")
            continue

        # --- Delay ---
        if l_lower.startswith("esperar microsegundos"):
            m = re.fullmatch(r"esperar microsegundos\s*(\d+)", l, re.IGNORECASE)
            if m:
                agregar(f"delayMicroseconds({m.group(1)});")
            else:
                errores.append(f"Línea {num}: cantidad de microsegundos inválida")
            continue

        if l_lower.startswith("esperar"):
            m = re.fullmatch(r"esperar\s*(\d+)", l, re.IGNORECASE)
            if m:
                agregar(f"delay({m.group(1)});")
            else:
                errores.append(f"Línea {num}: cantidad de espera inválida")
            continue

        # --- Math ---
        if l_lower.startswith("valor absoluto de"):
            m = re.fullmatch(
                rf"valor absoluto de\s+({OPERANDO_NUMERICO})\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"{m.group(2)} = abs({m.group(1)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para valor absoluto")
            continue

        if l_lower.startswith("raiz cuadrada de"):
            m = re.fullmatch(
                rf"raiz cuadrada de\s+({OPERANDO_NUMERICO})\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar_include("#include <math.h>")
                agregar(f"{m.group(2)} = sqrt({m.group(1)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para raíz cuadrada")
            continue

        if l_lower.startswith("potencia "):
            m = re.fullmatch(
                rf"potencia\s+({OPERANDO_NUMERICO})\s+elevada a\s+({OPERANDO_NUMERICO})\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar_include("#include <math.h>")
                agregar(f"{m.group(3)} = pow({m.group(1)}, {m.group(2)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para potencia")
            continue

        if l_lower.startswith("redondear "):
            m = re.fullmatch(
                rf"redondear\s+({OPERANDO_NUMERICO})\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar_include("#include <math.h>")
                agregar(f"{m.group(2)} = round({m.group(1)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para redondear")
            continue

        if any(l_lower.startswith(prefijo) for prefijo in ("maximo entre", "máximo entre", "minimo entre", "mínimo entre")):
            m = re.fullmatch(
                rf"(maximo|máximo|minimo|mínimo) entre\s+({OPERANDO_NUMERICO})\s+y\s+({OPERANDO_NUMERICO})\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                funcion = "max" if m.group(1).lower() in ("maximo", "máximo") else "min"
                agregar(f"{m.group(4)} = {funcion}({m.group(2)}, {m.group(3)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para máximo/mínimo")
            continue

        if l_lower.startswith("mapear "):
            m = re.fullmatch(
                r"mapear\s+([A-Za-z0-9_]+)\s+de\s+([A-Za-z0-9_]+)\s+a\s+([A-Za-z0-9_]+)\s+hacia\s+([A-Za-z0-9_]+)\s+a\s+([A-Za-z0-9_]+)\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(
                    f"{m.group(6)} = map({m.group(1)}, {m.group(2)}, {m.group(3)}, {m.group(4)}, {m.group(5)});"
                )
            else:
                errores.append(f"Línea {num}: sintaxis inválida para mapear")
            continue

        if l_lower.startswith("limitar "):
            m = re.fullmatch(
                r"limitar\s+([A-Za-z_][A-Za-z0-9_]*)\s+entre\s+([A-Za-z0-9_]+)\s+y\s+([A-Za-z0-9_]+)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"{m.group(1)} = constrain({m.group(1)}, {m.group(2)}, {m.group(3)});")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para limitar")
            continue

        if l_lower.startswith("aleatorio "):
            m = re.fullmatch(
                r"aleatorio\s+entre\s+([A-Za-z0-9_]+)\s+y\s+([A-Za-z0-9_]+)\s+en\s+([A-Za-z_][A-Za-z0-9_]*)",
                l,
                re.IGNORECASE,
            )
            if m:
                agregar(f"{m.group(3)} = random({m.group(1)}, {m.group(2)} + 1);")
            else:
                errores.append(f"Línea {num}: sintaxis inválida para aleatorio")
            continue

        errores.append(f"Línea {num}: no se reconoció → {l}")

    if bloques:
        tipos_abiertos = ", ".join(str(bloque["tipo"]) for bloque in bloques)
        errores.append(f"Bloques sin cerrar al final del programa: {tipos_abiertos}")

    if web_server_port is not None:
        if not access_point_started:
            errores.append("El servidor web requiere iniciar el punto de acceso en 'al iniciar'")
        if not web_routes:
            errores.append("El servidor web requiere al menos una ruta con contenido HTML")
        if not web_server_served:
            errores.append("Agrega 'atender servidor web' dentro de 'repetir siempre'")
        cpp_setup.append("  __integratedServer.begin();")

    if usa_oled:
        agregar_include("#include <Wire.h>")
        agregar_include("#include <Adafruit_GFX.h>")
        agregar_include("#include <Adafruit_SSD1306.h>")
        extras_globales.append(
            "Adafruit_SSD1306 __integratedOled(128, 64, &Wire, -1);"
        )
        cpp_setup.extend([
            "  Wire.begin(21, 22);",
            "  __integratedOled.begin(SSD1306_SWITCHCAPVCC, 0x3C);",
            "  __integratedOled.clearDisplay();",
            "  __integratedOled.setTextColor(SSD1306_WHITE);",
            "  __integratedOled.setTextSize(1);",
            "  __integratedOled.display();",
        ])

    if usa_matriz_led:
        agregar_include("#include <Adafruit_NeoPixel.h>")
        extras_globales.append(
            "Adafruit_NeoPixel __integratedMatrix(16, 13, NEO_GRB + NEO_KHZ800);"
        )
        cpp_setup.extend([
            "  __integratedMatrix.begin();",
            "  __integratedMatrix.setBrightness(32);",
            "  __integratedMatrix.clear();",
            "  __integratedMatrix.show();",
        ])

    if usa_display_7_segmentos:
        extras_globales.append(DISPLAY_7_SEGMENTOS_CPP)
        cpp_setup.extend([
            "  pinMode(27, OUTPUT);",
            "  pinMode(14, OUTPUT);",
            "  digitalWrite(27, HIGH);",
            "  digitalWrite(14, HIGH);",
            "  __integratedTMClear();",
        ])

    if usa_motor_paso_a_paso:
        extras_globales.append(MOTOR_PASO_A_PASO_CPP)
    if motor_paso_a_paso_configurado:
        cpp_setup.extend([
            "  pinMode(16, OUTPUT);",
            "  pinMode(17, OUTPUT);",
            "  pinMode(5, OUTPUT);",
            "  pinMode(18, OUTPUT);",
            "  __integratedStepperRelease();",
        ])

    if usa_serial:
        baud = baud_personalizado if baud_personalizado is not None else baud_default
        cpp_setup.insert(1, f"  Serial.begin({baud});")

    cpp_setup.append("}\n")
    cpp_loop.append("}")

    partes = includes + extras_globales + variables_globales + [""] + cpp_setup + cpp_loop
    if errores:
        raise TraductorError(errores)

    return "\n".join(partes)
