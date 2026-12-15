import json
from pathlib import Path
import unittest

from traductor import traducir_codigo
from vocabulario import BIBLIOTECA, SUGERENCIAS


class VocabularioTests(unittest.TestCase):
    def test_biblioteca_supera_seis_veces_el_catalogo_inicial(self):
        self.assertGreaterEqual(len(set(SUGERENCIAS)), 360)
        self.assertEqual(
            len(BIBLIOTECA["Comandos rápidos y valores sugeridos"]),
            len(set(BIBLIOTECA["Comandos rápidos y valores sugeridos"])),
        )

    def test_todas_las_nuevas_sugerencias_son_reconocidas_por_el_traductor(self):
        contexto = (
            "variable entero = lectura\n"
            "variable decimal = distancia\n"
            "variable decimal = temperatura\n"
            "variable entero = luz\n"
            "variable entero = boton\n"
            "variable entero = velocidad\n"
            "variable entero = contador\n"
            "variable entero = resultado\n"
            "al iniciar\n"
            "configurar servo pin 32\n"
            "configurar ultrasonido trig 15 echo 2\n"
            "configurar motor a pwm 33 in1 25 in2 26\n"
            "configurar motor b pwm 33 in1 25 in2 26\n"
            "configurar motor paso a paso del kit\n"
            "iniciar oled del kit\n"
            "iniciar matriz led del kit\n"
        )
        fqbn = "esp32:esp32:esp32"

        for comando in BIBLIOTECA["Comandos rápidos y valores sugeridos"]:
            with self.subTest(comando=comando):
                if comando.startswith("configurar pin "):
                    fuente = f"al iniciar\n{comando}\nrepetir siempre\n"
                else:
                    cierre = "\nfin si" if comando.startswith("si ") else ""
                    fuente = f"{contexto}repetir siempre\n{comando}{cierre}\n"
                traducir_codigo(fuente, fqbn=fqbn)

    def test_ejemplos_publicados_en_el_sitio_se_traducen(self):
        examples_file = Path(__file__).resolve().parents[1] / "docs" / "examples.json"
        examples = json.loads(examples_file.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(examples), 3)

        for nombre, fuente in examples.items():
            with self.subTest(ejemplo=nombre):
                resultado = traducir_codigo(fuente, fqbn="esp32:esp32:esp32")
                self.assertIn("void setup()", resultado)


if __name__ == "__main__":
    unittest.main()
