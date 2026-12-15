"""Biblioteca por categorías, autocompletado y referencia del lenguaje."""

BIBLIOTECA = {
    "Estructura y control": [
        "al iniciar",
        "repetir siempre",
        "si",
        "si no",
        "fin si",
        "repetir 10 veces",
        "fin repetir",
        "mientras",
        "fin mientras",
        "fin bucle",
        "romper",
        "continuar",
    ],
    "Variables y consola": [
        "variable entero = valor",
        "variable decimal = medida",
        "variable texto = mensaje",
        "variable verdadero o falso = activo",
        "asignar valor = 0",
        "escribe Hola",
        "escribe Temperatura, valor",
        "escribir sin salto Hola",
        "leer valor",
        "velocidad serie 115200",
    ],
    "Pines y señales": [
        "configurar pin 13, salida",
        "configurar pin 2, entrada",
        "configurar pin 2, entrada con resistencia",
        "hacer que pin 13, encendido",
        "hacer que pin 13, apagado",
        "leer pin digital 2 en estado",
        "leer pin analógico A0 en valor",
        "escribir pwm pin 9 con valor",
        "esperar 1000",
        "esperar microsegundos 500",
    ],
    "Matemáticas": [
        "mapear valor de 0 a 1023 hacia 0 a 255 en resultado",
        "limitar valor entre 0 y 100",
        "aleatorio entre 0 y 100 en numero",
        "valor absoluto de valor en resultado",
        "raiz cuadrada de valor en resultado",
        "potencia base elevada a exponente en resultado",
        "redondear valor en resultado",
        "maximo entre valor y limite en resultado",
        "minimo entre valor y limite en resultado",
    ],
    "Sensores y actuadores": [
        "configurar ultrasonido trig 12 echo 13",
        "medir distancia en distancia",
        "configurar servo pin 9",
        "girar servo a 90",
        "configurar motor izquierdo pwm 5 in1 6 in2 7",
        "configurar motor derecho pwm 9 in1 10 in2 11",
        "motor izquierdo adelante 180",
        "motor derecho atras 150",
        "parar motores",
        "leer humedad suelo A0 en humedad",
        "leer temperatura lm35 A1 en temperatura",
        "leer luz A0 en luz",
        "tono pin 8 frecuencia 1000 duracion 200",
        "silencio pin 8",
    ],
    "Kit educativo Pequeños Ingenieros": [
        "configurar pin 19, salida",
        "configurar pin 23, salida",
        "configurar pin 1, salida",
        "configurar pin 3, salida",
        "leer pin digital 34 en boton",
        "leer pin digital 39 en inclinacion",
        "leer luz GPIO35 en luz",
        "leer pin analógico GPIO36 en lectura",
        "leer temperatura lm35 GPIO4 en temperatura",
        "configurar ultrasonido trig 15 echo 2",
        "medir distancia en distancia",
        "configurar servo pin 32",
        "girar servo a 90",
        "configurar pin 12, salida  // bocina",
        "tono pin 12 frecuencia 1000 duracion 200",
        "silencio pin 12",
        "configurar motor a pwm 33 in1 25 in2 26",
        "motor a adelante 180",
        "motor a atras 180",
        "parar motores",
        "configurar motor paso a paso del kit",
        "girar motor paso a paso 200 pasos adelante",
        "soltar motor paso a paso",
        "iniciar oled del kit",
        'mostrar en oled "Estado del kit" x 0 y 0',
        "mostrar valor temperatura en oled x 0 y 16",
        "limpiar oled del kit",
        "actualizar oled del kit",
        "iniciar matriz led del kit",
        "pintar pixel 0 rojo 255 verde 0 azul 0",
        "limpiar matriz led del kit",
        "actualizar matriz led del kit",
        "mostrar valor distancia en display del kit",
        "limpiar display del kit",
        "velocidad serie 115200",
        "escribe Distancia, distancia",
        "mapear lectura de 0 a 4095 hacia 0 a 255 en velocidad",
        "si distancia es menor a 15",
        "si no",
        "fin si",
    ],
    "Wi-Fi y servidor web (ESP32/ESP8266)": [
        'configurar punto de acceso nombre "MiRed" clave "CAMBIAR-ESTA-CLAVE"',
        "iniciar punto de acceso",
        "crear servidor web en puerto 80",
        'agregar ruta web "/" con html "<h1>Hola</h1>"',
        "atender servidor web",
    ],
}

_OBJETIVO_SUGERENCIAS_UNICAS = 360
_pines_kit = (12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33)
_variables_kit = ("lectura", "distancia", "temperatura", "luz", "boton", "velocidad")
_operadores_condicion = (
    "es igual a",
    "es diferente a",
    "es mayor a",
    "es menor a",
    "es mayor o igual a",
    "es menor o igual a",
)

_sugerencias_rapidas = [
    *(f"configurar pin {pin}, {modo}" for pin in _pines_kit for modo in ("salida", "entrada", "entrada con resistencia")),
    *(f"hacer que pin {pin}, {estado}" for pin in _pines_kit for estado in ("encendido", "apagado")),
    *(f"leer pin digital {pin} en boton" for pin in (2, 4, 15, 19, 21, 22, 23, 25, 26, 27, 32, 34, 39)),
    *(f"leer pin analógico GPIO{pin} en lectura" for pin in (32, 33, 34, 35, 36, 39)),
    *(f"escribir pwm pin {pin} con {valor}" for pin in (13, 19, 23, 25, 26) for valor in (0, 32, 64, 96, 128, 160, 192, 224, 255)),
    *(f"esperar {ms}" for ms in (20, 50, 100, 150, 200, 250, 300, 400, 500, 750, 1000, 1500, 2000, 3000, 5000, 10000)),
    *(f"esperar microsegundos {us}" for us in (2, 5, 10, 20, 50, 100, 200, 250, 500, 750, 1000, 2000)),
    *(f"tono pin {pin} frecuencia {frecuencia} duracion {duracion}"
      for pin in (8, 12, 19)
      for frecuencia in (262, 440, 523, 659, 784, 880, 1047, 1319)
      for duracion in (100, 250, 500)),
    *(f"girar servo a {angulo}" for angulo in range(0, 181, 15)),
    *(f"girar motor paso a paso {pasos} pasos {direccion}"
      for pasos in (32, 64, 128, 256, 512, 1024, 2048)
      for direccion in ("adelante", "atras")),
    *(f"motor {motor} {direccion} {velocidad}"
      for motor in ("a", "b")
      for direccion in ("adelante", "atras")
      for velocidad in (64, 96, 128, 160, 192, 224, 255)),
    *(f"si {variable} {operador} {valor}"
      for variable in _variables_kit
      for operador in _operadores_condicion
      for valor in (0, 100, 500)
    ),
    *(f"mapear lectura de 0 a {entrada} hacia 0 a {salida} en velocidad"
      for entrada, salida in ((1023, 255), (4095, 255), (4095, 100), (1000, 180), (100, 10), (255, 100), (500, 360), (360, 100))),
    *(f"limitar velocidad entre {minimo} y {maximo}"
      for minimo, maximo in ((0, 100), (0, 180), (0, 255), (10, 90), (20, 200), (30, 220), (50, 250), (100, 200))),
    *(f"aleatorio entre {minimo} y {maximo} en lectura"
      for minimo, maximo in ((0, 10), (0, 100), (0, 255), (1, 6), (10, 50), (20, 80), (100, 500), (200, 1000))),
    *(f"valor absoluto de {valor} en lectura" for valor in (-100, -50, -10, -5, -1, 0, 1, 5, 10, 50, 100)),
    *(f"raiz cuadrada de {valor} en lectura" for valor in (0, 1, 2, 4, 9, 16, 25, 100, 255, 1024)),
    *(f"potencia {base} elevada a {exponente} en lectura"
      for base, exponente in ((2, 2), (2, 3), (2, 8), (3, 2), (3, 3), (5, 2), (10, 2), (10, 3), (10, 4), (100, 2))),
    *(f"redondear {valor} en lectura" for valor in (0.1, 0.25, 0.5, 0.75, 1.2, 2.5, 3.8, 10.6, 25.9, 99.5)),
    *(f"maximo entre lectura y {valor} en velocidad" for valor in (0, 10, 50, 100, 128, 180, 200, 255)),
    *(f"minimo entre lectura y {valor} en velocidad" for valor in (0, 10, 50, 100, 128, 180, 200, 255)),
    *(f'escribe {etiqueta}, lectura'
      for etiqueta in ("Sensor", "Medicion", "Lectura", "Distancia cm", "Temperatura C", "Nivel de luz", "Potenciometro", "Velocidad", "Estado", "Valor actual", "Entrada", "Resultado")),
    *(f'mostrar en oled "{texto}" x 0 y {y}'
      for texto, y in (("PEQUENOS INGENIEROS", 0), ("Sensor listo", 8), ("Distancia cm", 16), ("Temperatura C", 24), ("Nivel de luz", 32), ("Modo automatico", 40), ("Alerta activa", 48), ("Sistema preparado", 56))),
    *(f"mostrar valor {variable} en oled x {x} y {y}"
      for variable, x, y in (("lectura", 80, 16), ("distancia", 80, 16), ("temperatura", 80, 24), ("luz", 80, 32), ("velocidad", 80, 40), ("boton", 80, 48), ("lectura", 0, 56), ("distancia", 0, 24), ("temperatura", 0, 40), ("luz", 0, 48))),
    *(f"pintar pixel {pixel} rojo {rojo} verde {verde} azul {azul}"
      for pixel, rojo, verde, azul in ((0, 255, 0, 0), (1, 0, 255, 0), (2, 0, 0, 255), (3, 255, 255, 0), (4, 0, 255, 255), (5, 255, 0, 255), (6, 255, 255, 255), (7, 64, 0, 0), (8, 0, 64, 0), (9, 0, 0, 64), (10, 128, 64, 0), (11, 0, 128, 64), (12, 64, 0, 128), (13, 32, 32, 32), (14, 128, 128, 0), (15, 0, 128, 128))),
    *(f"mostrar valor {variable} en display del kit" for variable in ("lectura", "distancia", "temperatura", "luz", "velocidad", "boton", "contador", "resultado")),
]

_sugerencias_existentes = {
    comando
    for comandos in BIBLIOTECA.values()
    for comando in comandos
}
_sugerencias_nuevas = []
for _comando in _sugerencias_rapidas:
    if _comando not in _sugerencias_existentes:
        _sugerencias_existentes.add(_comando)
        _sugerencias_nuevas.append(_comando)
        if len(_sugerencias_existentes) >= _OBJETIVO_SUGERENCIAS_UNICAS:
            break
BIBLIOTECA["Comandos rápidos y valores sugeridos"] = _sugerencias_nuevas

SUGERENCIAS = [
    comando
    for comandos in BIBLIOTECA.values()
    for comando in comandos
]

REFERENCIA_LENGUAJE = """
Integrated — Lenguaje en español
================================

REGLAS DE SINTAXIS
  Escribe una instrucción completa por línea. Los nombres de variables distinguen
  mayúsculas y minúsculas. Cada bloque "si" termina con "fin si"; cada "mientras"
  con "fin mientras"; y cada "repetir N veces" con "fin repetir".
  Una orden desconocida o incompleta muestra un error y no se puede compilar.

ESTRUCTURA Y CONTROL
  al iniciar / repetir siempre
  si condición / si no / fin si
  repetir N veces / fin repetir
  mientras condición / fin mientras
  romper / continuar

VARIABLES Y CONSOLA
  variable entero|decimal|texto|verdadero o falso = nombre
  asignar nombre = valor
  velocidad serie 115200
  escribe mensaje | escribe texto, variable
  escribir sin salto mensaje
  leer variable

PINES Y SEÑALES
  configurar pin N, salida|entrada|entrada con resistencia
  hacer que pin N, encendido|apagado
  leer pin digital N en variable
  leer pin analógico A0 en variable
  escribir pwm pin N con valor
  esperar milisegundos / esperar microsegundos
  La biblioteca ofrece 360 comandos distintos y autocompleta mientras escribes.
  La categoría "Comandos rápidos y valores sugeridos" muestra alternativas
  listas para pines, tiempos, tonos, motores, cálculos, OLED y matriz LED.

MATEMÁTICAS
  mapear valor de 0 a 1023 hacia 0 a 255 en resultado
  limitar valor entre 0 y 100
  aleatorio entre 0 y 100 en resultado
  valor absoluto de valor en resultado
  raiz cuadrada de valor en resultado
  potencia base elevada a exponente en resultado
  redondear valor en resultado
  maximo entre valor y limite en resultado
  minimo entre valor y limite en resultado

WI-FI Y SERVIDOR WEB (ESP32 / ESP8266)
  configurar punto de acceso nombre "MiRed" clave "CAMBIAR-ESTA-CLAVE"
  iniciar punto de acceso
  Compatible con placas ESP32 y ESP8266; el FQBN seleccionado debe coincidir.
  Los ejemplos usan un texto de contraseña que debes cambiar antes de cargar.
  crear servidor web en puerto 80
  agregar ruta web "/" con html "<h1>Hola</h1>"
  atender servidor web
  Cambia la contraseña de ejemplo por una propia (8–63 bytes UTF-8).
  Conecta al SSID configurado; la dirección habitual del AP es 192.168.4.1.
  Los bloques HTML se guardan en la flash del programa y las rutas son estáticas.

SENSORES Y ACTUADORES
  Ultrasonido: configurar ultrasonido trig 12 echo 13
  Servo: configurar servo pin 9 / girar servo a 90
  Motores: configurar motor izquierdo pwm 5 in1 6 in2 7
  Sensores: leer humedad suelo A0 / leer temperatura lm35 A1 / leer luz A0
  Zumbador: tono pin 8 frecuencia 1000 duracion 200

KIT EDUCATIVO PEQUEÑOS INGENIEROS (ESP32)
  LEDs: azul GPIO19, verde GPIO23, rojo GPIO1, amarillo GPIO3.
  Entradas: matriz de botones GPIO34, inclinación GPIO39.
  Sensores: temperatura GPIO4, luz GPIO35, potenciómetro GPIO36.
  Ultrasonido: TRIG GPIO15 y ECHO GPIO2.
  Bocina GPIO12; servomotor GPIO32; relé GPIO0.
  Motor DC: enable GPIO33, IN1 GPIO25, IN2 GPIO26.
  Motor paso a paso: GPIO16, GPIO17, GPIO5 y GPIO18.
  OLED I2C: SDA GPIO21 y SCL GPIO22; instala su soporte desde Proyecto.
  Servomotor: GPIO32; control PWM incluido en el traductor para ESP32.
  Display de 4 dígitos: CLK GPIO27 y DIO GPIO14.
  Matriz LED direccionable: 16 píxeles en GPIO13; instala su soporte desde Proyecto.
  Para OLED: iniciar oled del kit / mostrar en oled "Texto" x 0 y 0
  mostrar valor lectura en oled x 0 y 16 / actualizar oled del kit
  Para la matriz: iniciar matriz led del kit
  pintar pixel 0 rojo 255 verde 0 azul 0 / actualizar matriz led del kit
  Para el display: mostrar valor distancia en display del kit
  Para el paso a paso: configurar motor paso a paso del kit
  girar motor paso a paso 200 pasos adelante / soltar motor paso a paso
  GPIO1 y GPIO3 comparten funciones con UART0; evita usarlos como LEDs
  en el mismo programa que inicia Serial.

Los proyectos usan la extensión .int_esp.
"""
