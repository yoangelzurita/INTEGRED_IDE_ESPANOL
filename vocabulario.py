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
    "Wi-Fi y servidor web (ESP32/ESP8266)": [
        'configurar punto de acceso nombre "MiRed" clave "CAMBIAR-ESTA-CLAVE"',
        "iniciar punto de acceso",
        "crear servidor web en puerto 80",
        'agregar ruta web "/" con html "<h1>Hola</h1>"',
        "atender servidor web",
    ],
}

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

Los proyectos usan la extensión .int_esp.
"""
