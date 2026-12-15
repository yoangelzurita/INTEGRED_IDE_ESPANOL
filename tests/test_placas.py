import unittest

from placas import (
    baud_de, core_de, fqbn_de, info_placa, librerias_de, nombres_placas,
)


class PlacasTests(unittest.TestCase):
    def test_kit_educativo_usa_la_configuracion_de_esp32_dev_module(self):
        nombre = "kit_educativo_pequeños_ingenieros"

        self.assertIn(nombre, nombres_placas())
        self.assertEqual(info_placa(nombre), info_placa("ESP32 Dev Module"))
        self.assertEqual(fqbn_de(nombre), "esp32:esp32:esp32")
        self.assertEqual(baud_de(nombre), 115200)
        self.assertEqual(core_de(nombre), "esp32:esp32")
        self.assertEqual(
            librerias_de(nombre),
            ("Adafruit SSD1306", "Adafruit NeoPixel"),
        )


if __name__ == "__main__":
    unittest.main()
