"""Ejemplos breves y editables de Integrated (.int_esp)."""

CATEGORIAS_EJEMPLOS = {
    "Básicos": {
        "Parpadeo lento": '''// Cambia el pin por el LED integrado de tu placa.
al iniciar
configurar pin 13, salida

repetir siempre
hacer que pin 13, encendido
esperar 1000
hacer que pin 13, apagado
esperar 1000
''',
        "Parpadeo rápido": '''al iniciar
configurar pin 13, salida

repetir siempre
hacer que pin 13, encendido
esperar 150
hacer que pin 13, apagado
esperar 150
''',
        "Contador por serial": '''variable entero = contador
velocidad serie 115200

al iniciar
asignar contador = 0

repetir siempre
asignar contador = contador + 1
escribe Contador, contador
esperar 1000
''',
        "Condición con alternativa": '''variable entero = lectura

al iniciar
repetir siempre
asignar lectura = 42
si lectura es mayor a 30
escribe El valor supera 30
si no
escribe El valor es 30 o menor
fin si
esperar 1000
''',
    },
    "Entradas y sensores": {
        "Leer botón": '''variable entero = boton

al iniciar
configurar pin 2, entrada con resistencia

repetir siempre
leer pin digital 2 en boton
escribe Estado del boton, boton
esperar 100
''',
        "Leer potenciómetro": '''variable entero = lectura

al iniciar
repetir siempre
leer pin analógico A0 en lectura
escribe Lectura analogica, lectura
esperar 250
''',
        "Leer sensor de luz": '''variable entero = luz

al iniciar
repetir siempre
leer luz A0 en luz
escribe Nivel de luz, luz
esperar 500
''',
        "Temperatura LM35": '''variable decimal = temperatura
velocidad serie 115200

al iniciar
repetir siempre
leer temperatura lm35 A0 en temperatura
escribe Temperatura C, temperatura
esperar 1000
''',
    },
    "Salidas y control": {
        "LED controlado por botón": '''variable entero = boton

al iniciar
configurar pin 2, entrada con resistencia
configurar pin 13, salida

repetir siempre
leer pin digital 2 en boton
si boton es igual a 0
hacer que pin 13, encendido
si no
hacer que pin 13, apagado
fin si
esperar 20
''',
        "Brillo PWM con potenciómetro": '''variable entero = lectura
variable entero = brillo

al iniciar
configurar pin 9, salida

repetir siempre
leer pin analógico A0 en lectura
mapear lectura de 0 a 1023 hacia 0 a 255 en brillo
escribir pwm pin 9 con brillo
esperar 20
''',
        "Tono breve": '''al iniciar
configurar pin 8, salida

repetir siempre
tono pin 8 frecuencia 880 duracion 200
esperar 1000
silencio pin 8
esperar 1000
''',
        "Pulso digital": '''al iniciar
configurar pin 7, salida

repetir siempre
hacer que pin 7, encendido
esperar 100
hacer que pin 7, apagado
esperar 900
''',
    },
    "Wi-Fi (ESP32 / ESP8266)": {
        "Punto de acceso privado": '''// Cambia la contraseña antes de compartir o cargar este ejemplo.
configurar punto de acceso nombre "Integrated-Demo" clave "CAMBIAR-CLAVE-123"

al iniciar
iniciar punto de acceso

repetir siempre
esperar 1000
''',
        "Servidor web con HTML": '''// Cambia la contraseña antes de compartir o cargar este ejemplo.
configurar punto de acceso nombre "Integrated-Demo" clave "CAMBIAR-CLAVE-123"

al iniciar
iniciar punto de acceso
crear servidor web en puerto 80
agregar ruta web "/" con html "<h1>Hola desde Integrated</h1><p>Pagina de prueba en el ESP.</p>"

repetir siempre
atender servidor web
''',
    },
}

EJEMPLOS = {
    nombre: codigo
    for ejemplos_categoria in CATEGORIAS_EJEMPLOS.values()
    for nombre, codigo in ejemplos_categoria.items()
}


def nombres_ejemplos():
    return list(EJEMPLOS.keys())


def codigo_ejemplo(nombre: str) -> str:
    return EJEMPLOS.get(nombre, "")
