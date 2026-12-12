import unittest

from ejemplos import EJEMPLOS
from traductor import TraductorError, traducir_codigo


class TraductorTests(unittest.TestCase):
    def test_traduce_todos_los_ejemplos_existentes(self):
        for nombre, fuente in EJEMPLOS.items():
            with self.subTest(ejemplo=nombre):
                fqbn = "esp32:esp32:esp32" if "punto de acceso" in fuente.lower() else None
                self.assertIn("void setup()", traducir_codigo(fuente, fqbn=fqbn))

    def test_preserva_mayusculas_en_identificadores_y_mensajes(self):
        resultado = traducir_codigo(
            'variable entero = Temperatura\n'
            'al iniciar\n'
            'escribe Estado: Listo\n'
            'repetir siempre\n'
            'asignar Temperatura = 23\n'
        )

        self.assertIn("int Temperatura = 0;", resultado)
        self.assertIn('Serial.println("Estado: Listo");', resultado)
        self.assertIn("Temperatura = 23;", resultado)

    def test_cadena_con_comillas_se_escapa_en_cpp(self):
        resultado = traducir_codigo(
            'al iniciar\n'
            'escribe Dijo "hola"\n'
            'repetir siempre\n'
        )

        self.assertIn(r'Serial.println("Dijo \"hola\"");', resultado)

    def test_no_inicializa_serial_si_el_programa_no_lo_usa(self):
        resultado = traducir_codigo("al iniciar\nconfigurar pin 13, salida\nrepetir siempre\n")

        self.assertNotIn("Serial.begin(", resultado)

    def test_acepta_mayusculas_en_estados_de_pin(self):
        resultado = traducir_codigo(
            "al iniciar\n"
            "repetir siempre\n"
            "hacer que pin 13, ENCENDIDO\n"
        )

        self.assertIn("digitalWrite(13, HIGH);", resultado)

    def test_traduce_nuevas_funciones_matematicas(self):
        resultado = traducir_codigo(
            "variable decimal = medida\n"
            "variable decimal = resultado\n"
            "repetir siempre\n"
            "valor absoluto de -3.5 en resultado\n"
            "raiz cuadrada de medida en resultado\n"
            "potencia medida elevada a 2 en resultado\n"
            "redondear medida en resultado\n"
            "maximo entre medida y 10 en resultado\n"
            "minimo entre medida y -10 en resultado\n"
        )

        self.assertIn("#include <math.h>", resultado)
        self.assertIn("resultado = abs(-3.5);", resultado)
        self.assertIn("resultado = sqrt(medida);", resultado)
        self.assertIn("resultado = pow(medida, 2);", resultado)
        self.assertIn("resultado = round(medida);", resultado)
        self.assertIn("resultado = max(medida, 10);", resultado)
        self.assertIn("resultado = min(medida, -10);", resultado)

    def test_traduce_punto_de_acceso_y_servidor_web_esp32(self):
        fuente = (
            'configurar punto de acceso nombre "MiRed" clave "Clave-segura-123"\n'
            "al iniciar\n"
            "iniciar punto de acceso\n"
            "crear servidor web en puerto 80\n"
            'agregar ruta web "/" con html "<h1>Hola</h1>"\n'
            "repetir siempre\n"
            "atender servidor web\n"
        )

        resultado = traducir_codigo(fuente, fqbn="esp32:esp32:esp32")

        self.assertIn("#include <WiFi.h>", resultado)
        self.assertIn('WiFi.softAP("MiRed", "Clave-segura-123");', resultado)
        self.assertIn("WebServer __integratedServer(80);", resultado)
        self.assertIn('send(200, "text/html; charset=utf-8", "<h1>Hola</h1>")', resultado)
        self.assertIn("__integratedServer.begin();", resultado)
        self.assertIn("__integratedServer.handleClient();", resultado)

    def test_traduce_punto_de_acceso_esp8266(self):
        resultado = traducir_codigo(
            'configurar punto de acceso nombre "MiRed" clave "Clave-segura-123"\n'
            "al iniciar\niniciar punto de acceso\nrepetir siempre\n",
            fqbn="esp8266:esp8266:nodemcuv2",
        )

        self.assertIn("#include <ESP8266WiFi.h>", resultado)
        self.assertIn("WiFi.mode(WIFI_AP);", resultado)

    def test_rechaza_punto_de_acceso_en_placa_sin_wifi(self):
        with self.assertRaises(TraductorError) as contexto:
            traducir_codigo(
                'configurar punto de acceso nombre "MiRed" clave "Clave-segura-123"',
                fqbn="arduino:avr:uno",
            )

        self.assertIn("solo es compatible", str(contexto.exception))

    def test_valida_contrasena_punto_acceso(self):
        with self.assertRaises(TraductorError) as contexto:
            traducir_codigo(
                'configurar punto de acceso nombre "MiRed" clave "corta"',
                fqbn="esp32:esp32:esp32",
            )

        self.assertIn("entre 8 y 63", str(contexto.exception))

    def test_rechaza_comando_malformado_sin_generar_cpp(self):
        with self.assertRaises(TraductorError) as contexto:
            traducir_codigo("al iniciar\nconfigurar pin 13 salida\nrepetir siempre\n")

        self.assertIn("Línea 2", str(contexto.exception))

    def test_rechaza_bloques_anidados_sin_cierre(self):
        with self.assertRaises(TraductorError) as contexto:
            traducir_codigo("repetir siempre\nsi listo\nmientras activo\nfin si\n")

        self.assertIn("no corresponde a un bloque 'si' abierto", str(contexto.exception))

    def test_rechaza_orden_desconocida(self):
        with self.assertRaises(TraductorError):
            traducir_codigo("al iniciar\ncomando inventado\n")


if __name__ == "__main__":
    unittest.main()
