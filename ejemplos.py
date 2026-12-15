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
    "Kit educativo Pequeños Ingenieros": {
"Ballet de los cuatro LEDs integrados": '''// Azul GPIO19, verde GPIO23, rojo GPIO1 y amarillo GPIO3.
al iniciar
configurar pin 19, salida
configurar pin 23, salida
configurar pin 1, salida
configurar pin 3, salida

repetir siempre
hacer que pin 19, encendido
esperar 120
hacer que pin 19, apagado
hacer que pin 23, encendido
esperar 120
hacer que pin 23, apagado
hacer que pin 1, encendido
esperar 120
hacer que pin 1, apagado
hacer que pin 3, encendido
esperar 120
hacer que pin 3, apagado
''',
"Semáforo con luces del kit": '''// Verde GPIO23, amarillo GPIO3 y rojo GPIO1.
al iniciar
configurar pin 23, salida
configurar pin 3, salida
configurar pin 1, salida

repetir siempre
hacer que pin 23, encendido
hacer que pin 3, apagado
hacer que pin 1, apagado
esperar 3000
hacer que pin 23, apagado
hacer que pin 3, encendido
esperar 900
hacer que pin 3, apagado
hacer que pin 1, encendido
esperar 2500
''',
"Estacionamiento con alarma por distancia": '''// Ultrasonido: TRIG GPIO15 y ECHO GPIO2; bocina GPIO12.
variable decimal = distancia
al iniciar
configurar ultrasonido trig 15 echo 2
configurar pin 12, salida
configurar pin 19, salida
configurar pin 23, salida
configurar pin 1, salida

repetir siempre
medir distancia en distancia
si distancia es menor a 10
hacer que pin 1, encendido
hacer que pin 23, apagado
hacer que pin 19, apagado
tono pin 12 frecuencia 1500 duracion 180
si no
si distancia es menor a 25
hacer que pin 1, apagado
hacer que pin 23, encendido
hacer que pin 19, apagado
tono pin 12 frecuencia 900 duracion 100
si no
hacer que pin 1, apagado
hacer que pin 23, apagado
hacer que pin 19, encendido
silencio pin 12
fin si
fin si
esperar 100
''',
"Alarma de proximidad por pulsos": '''variable decimal = distancia
al iniciar
configurar ultrasonido trig 15 echo 2
configurar pin 12, salida
repetir siempre
medir distancia en distancia
si distancia es menor a 40
tono pin 12 frecuencia 1200 duracion 90
esperar 110
si no
silencio pin 12
esperar 300
fin si
''',
"Monitor de luz ambiental": '''// Sensor de luz del kit: GPIO35 (lectura ADC).
variable entero = luz
velocidad serie 115200
al iniciar
repetir siempre
leer luz GPIO35 en luz
escribe Nivel ADC de luz, luz
esperar 250
''',
"Luz nocturna con umbral": '''// Sensor de luz GPIO35 y LED azul GPIO19.
variable entero = luz
al iniciar
configurar pin 19, salida
repetir siempre
leer luz GPIO35 en luz
si luz es menor a 1400
hacer que pin 19, encendido
si no
hacer que pin 19, apagado
fin si
esperar 150
''',
"Termómetro del kit por monitor serie": '''// El sensor de temperatura del kit está conectado a GPIO4.
variable decimal = temperatura
velocidad serie 115200
al iniciar
repetir siempre
leer temperatura lm35 GPIO4 en temperatura
escribe Temperatura C aproximada, temperatura
esperar 1000
''',
"Control de servo desde el potenciómetro": '''// Potenciómetro GPIO36 y servomotor GPIO32.
variable entero = lectura
variable entero = angulo
al iniciar
configurar servo pin 32
repetir siempre
leer pin analógico GPIO36 en lectura
mapear lectura de 0 a 4095 hacia 0 a 180 en angulo
limitar angulo entre 0 y 180
girar servo a angulo
esperar 25
''',
"Velocidad gradual del motor DC": '''// Potenciómetro GPIO36; motor: enable GPIO33, IN1 GPIO25, IN2 GPIO26.
variable entero = lectura
variable entero = velocidad
al iniciar
configurar pin 33, salida
configurar pin 25, salida
configurar pin 26, salida
hacer que pin 25, encendido
hacer que pin 26, apagado
repetir siempre
leer pin analógico GPIO36 en lectura
mapear lectura de 0 a 4095 hacia 0 a 255 en velocidad
escribir pwm pin 33 con velocidad
esperar 30
''',
"Robot que avanza y retrocede": '''// Motor DC: enable GPIO33, IN1 GPIO25, IN2 GPIO26.
al iniciar
configurar pin 33, salida
configurar pin 25, salida
configurar pin 26, salida
repetir siempre
hacer que pin 25, encendido
hacer que pin 26, apagado
escribir pwm pin 33 con 190
esperar 1800
hacer que pin 25, apagado
hacer que pin 26, apagado
escribir pwm pin 33 con 0
esperar 500
hacer que pin 25, apagado
hacer que pin 26, encendido
escribir pwm pin 33 con 150
esperar 1200
hacer que pin 25, apagado
hacer que pin 26, apagado
escribir pwm pin 33 con 0
esperar 800
''',
"Detector de inclinación": '''// Sensor de inclinación GPIO39 y bocina GPIO12.
variable entero = inclinacion
al iniciar
configurar pin 39, entrada
configurar pin 12, salida
repetir siempre
leer pin digital 39 en inclinacion
si inclinacion es igual a 1
tono pin 12 frecuencia 1100 duracion 300
si no
silencio pin 12
fin si
esperar 50
''',
"Pulsador del kit controla una luz": '''// Entrada del pulsador integrado: GPIO34; LED azul: GPIO19.
variable entero = boton
al iniciar
configurar pin 34, entrada
configurar pin 19, salida
repetir siempre
leer pin digital 34 en boton
si boton es igual a 1
hacer que pin 19, encendido
si no
hacer que pin 19, apagado
fin si
esperar 30
''',
        "Tablero de estado en la pantalla OLED": '''// OLED I2C del kit: SDA GPIO21, SCL GPIO22.
variable decimal = temperatura
variable entero = luz
al iniciar
iniciar oled del kit

repetir siempre
limpiar oled del kit
leer temperatura lm35 GPIO4 en temperatura
leer luz GPIO35 en luz
mostrar en oled "PEQUENOS INGENIEROS" x 0 y 0
mostrar en oled "Temperatura C:" x 0 y 18
mostrar valor temperatura en oled x 84 y 18
mostrar en oled "Luz ADC:" x 0 y 38
mostrar valor luz en oled x 60 y 38
actualizar oled del kit
esperar 500
''',
        "Animacion de color en matriz LED": '''// Matriz direccionable de 16 pixeles conectada a GPIO13.
al iniciar
iniciar matriz led del kit

repetir siempre
limpiar matriz led del kit
pintar pixel 0 rojo 255 verde 30 azul 0
pintar pixel 5 rojo 255 verde 30 azul 0
pintar pixel 10 rojo 255 verde 30 azul 0
pintar pixel 15 rojo 255 verde 30 azul 0
actualizar matriz led del kit
esperar 250
limpiar matriz led del kit
pintar pixel 3 rojo 0 verde 90 azul 255
pintar pixel 6 rojo 0 verde 90 azul 255
pintar pixel 9 rojo 0 verde 90 azul 255
pintar pixel 12 rojo 0 verde 90 azul 255
actualizar matriz led del kit
esperar 250
''',
        "Distancia grande en display de 4 digitos": '''// Display TM1637: CLK GPIO27 y DIO GPIO14.
variable decimal = distancia
al iniciar
configurar ultrasonido trig 15 echo 2

repetir siempre
medir distancia en distancia
mostrar valor distancia en display del kit
esperar 150
''',
        "Motor paso a paso con pausa y retorno": '''// Bobinas del kit: GPIO16, GPIO17, GPIO5 y GPIO18.
// Usa una fuente adecuada para el motor y su controlador.
al iniciar
configurar motor paso a paso del kit

repetir siempre
girar motor paso a paso 256 pasos adelante
soltar motor paso a paso
esperar 700
girar motor paso a paso 256 pasos atras
soltar motor paso a paso
esperar 700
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
