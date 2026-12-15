"""Gestión de compilación/subida con caché persistente para builds más rápidos."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Callable, Optional

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
CLI_NAME = "arduino-cli.exe" if os.name == "nt" else "arduino-cli"
CLI_PATH = BASE_DIR / CLI_NAME
if os.name == "nt":
    CACHE_BASE = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
else:
    CACHE_BASE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
CACHE_ROOT = CACHE_BASE / "Integrated" / "build"


def cli_disponible() -> bool:
    return _cli_ejecutable() is not None


def _hash_placa(fqbn: str) -> str:
    return hashlib.sha256(fqbn.encode("utf-8")).hexdigest()[:16]


def _cli_ejecutable() -> Optional[Path]:
    if CLI_PATH.is_file() and (os.name == "nt" or os.access(CLI_PATH, os.X_OK)):
        return CLI_PATH
    encontrado = shutil.which("arduino-cli")
    return Path(encontrado) if encontrado else None


def preparar_sketch(codigo_cpp: str, fqbn: str) -> Path:
    """Escribe el sketch en una carpeta estable por placa para conservar la caché incremental."""
    CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    clave = _hash_placa(fqbn)
    nombre = f"sketch_{clave}"
    sketch_dir = CACHE_ROOT / nombre
    sketch_dir.mkdir(parents=True, exist_ok=True)
    ino = sketch_dir / f"{nombre}.ino"
    for viejo in sketch_dir.glob("*.ino"):
        if viejo.name != ino.name:
            try:
                viejo.unlink()
            except OSError:
                pass
    if not ino.exists() or ino.read_text(encoding="utf-8") != codigo_cpp:
        ino.write_text(codigo_cpp, encoding="utf-8")
    return sketch_dir


def build_path_para(sketch_dir: Path) -> Path:
    path = sketch_dir / "build"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _cmd_base() -> list:
    ejecutable = _cli_ejecutable()
    if ejecutable is None:
        raise FileNotFoundError(
            "No se encontró Arduino CLI. Instálalo o coloca el ejecutable junto al programa."
        )
    return [str(ejecutable)]


def comando_compilar(sketch_dir: Path, fqbn: str, jobs: Optional[int] = None) -> list:
    """Compila reutilizando --build-path para acelerar recompilaciones."""
    build_path = build_path_para(sketch_dir)
    n_jobs = jobs if jobs is not None else 0  # 0 = todos los núcleos
    cmd = _cmd_base() + [
        "compile",
        "--fqbn", fqbn,
        "--build-path", str(build_path),
        "--jobs", str(n_jobs),
        str(sketch_dir),
    ]
    return cmd


def comando_subir(sketch_dir: Path, fqbn: str, puerto: str) -> list:
    build_path = build_path_para(sketch_dir)
    return _cmd_base() + [
        "upload",
        "-p", puerto,
        "--fqbn", fqbn,
        "--input-dir", str(build_path),
        str(sketch_dir),
    ]


def comando_compilar_y_subir(sketch_dir: Path, fqbn: str, puerto: str) -> tuple[list, list]:
    return comando_compilar(sketch_dir, fqbn), comando_subir(sketch_dir, fqbn, puerto)


def limpiar_cache() -> int:
    """Borra la caché de builds. Devuelve cuántas carpetas se eliminaron."""
    if not CACHE_ROOT.exists():
        return 0
    count = 0
    for hijo in CACHE_ROOT.iterdir():
        if hijo.is_dir():
            shutil.rmtree(hijo, ignore_errors=True)
            count += 1
    return count


def ejecutar_comando(
    cmd: list,
    on_linea: Callable[[str], None],
    cwd: Optional[str] = None,
    on_proceso: Optional[Callable[[Optional[subprocess.Popen]], None]] = None,
) -> int:
    """Ejecuta un comando sin shell=True y reporta cada línea de salida."""
    proceso = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=cwd or str(BASE_DIR),
        encoding="utf-8",
        errors="replace",
    )
    if on_proceso:
        on_proceso(proceso)
    try:
        assert proceso.stdout is not None
        for linea in proceso.stdout:
            on_linea(linea)
        return proceso.wait()
    finally:
        if proceso.stdout is not None:
            proceso.stdout.close()
        if on_proceso:
            on_proceso(None)


def instalar_core(
    core: str,
    on_linea: Callable[[str], None],
    index_urls: Optional[list] = None,
    on_proceso: Optional[Callable[[Optional[subprocess.Popen]], None]] = None,
    cancel_event: Optional[threading.Event] = None,
    libraries: Optional[list[str]] = None,
) -> int:
    if index_urls:
        urls = ",".join(index_urls)
        code = ejecutar_comando(
            _cmd_base() + ["core", "update-index", "--additional-urls", urls],
            on_linea,
            on_proceso=on_proceso,
        )
        if code != 0:
            return code
        core_cmd = _cmd_base() + ["core", "install", core, "--additional-urls", urls]
    else:
        code = ejecutar_comando(
            _cmd_base() + ["core", "update-index"],
            on_linea,
            on_proceso=on_proceso,
        )
        if code != 0:
            return code
        core_cmd = _cmd_base() + ["core", "install", core]

    if cancel_event is not None and cancel_event.is_set():
        return 130
    code = ejecutar_comando(core_cmd, on_linea, on_proceso=on_proceso)
    if code != 0:
        return code

    for library in libraries or []:
        if cancel_event is not None and cancel_event.is_set():
            return 130
        code = ejecutar_comando(
            _cmd_base() + ["lib", "install", library],
            on_linea,
            on_proceso=on_proceso,
        )
        if code != 0:
            return code
    return 0


def sketch_temporal_legacy(codigo_cpp: str) -> Path:
    """Fallback: sketch en temp (por si se necesita aislamiento total)."""
    temp_dir = Path(tempfile.mkdtemp(prefix="integrated_"))
    sketch_dir = temp_dir / "sketch_arduino"
    sketch_dir.mkdir(parents=True, exist_ok=True)
    (sketch_dir / "sketch_arduino.ino").write_text(codigo_cpp, encoding="utf-8")
    return sketch_dir
