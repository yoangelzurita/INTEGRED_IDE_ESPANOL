import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_manager


class BuildManagerTests(unittest.TestCase):
    def test_reutiliza_carpeta_por_placa_y_actualiza_sketch(self):
        with tempfile.TemporaryDirectory() as temporal:
            with patch.object(build_manager, "CACHE_ROOT", Path(temporal)):
                primero = build_manager.preparar_sketch("void setup() {}", "arduino:avr:uno")
                segundo = build_manager.preparar_sketch(
                    "void setup() { pinMode(13, OUTPUT); }", "arduino:avr:uno",
                )

                self.assertEqual(primero, segundo)
                sketch = next(segundo.glob("*.ino"))
                self.assertEqual(
                    sketch.read_text(encoding="utf-8"),
                    "void setup() { pinMode(13, OUTPUT); }",
                )

    def test_usa_arduino_cli_del_path_si_no_hay_binario_local(self):
        ejecutable_path = Path("C:/tools/arduino-cli")
        with patch.object(build_manager, "CLI_PATH", Path("missing/arduino-cli")):
            with patch.object(build_manager.shutil, "which", return_value=str(ejecutable_path)):
                self.assertTrue(build_manager.cli_disponible())
                self.assertEqual(build_manager._cmd_base(), [str(ejecutable_path)])

    def test_informa_cuando_arduino_cli_no_esta_instalado(self):
        with patch.object(build_manager, "CLI_PATH", Path("missing/arduino-cli")):
            with patch.object(build_manager.shutil, "which", return_value=None):
                self.assertFalse(build_manager.cli_disponible())
                with self.assertRaises(FileNotFoundError):
                    build_manager._cmd_base()


if __name__ == "__main__":
    unittest.main()
