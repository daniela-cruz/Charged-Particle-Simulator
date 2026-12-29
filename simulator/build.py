"""Compile the native C sources into a platform-specific shared library."""

import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NATIVE_DIR = PROJECT_ROOT / "native"
BUILD_DIR = PROJECT_ROOT / "build"
SOURCE_DIR = NATIVE_DIR / "src"
INCLUDE_DIR = NATIVE_DIR / "include"

# Keep the compilation units explicit so the build is easy to audit.
SOURCES = tuple(
    SOURCE_DIR / name
    for name in ("engine.c", "motion.c", "collisions.c", "boundaries.c")
)
HEADERS = (INCLUDE_DIR / "engine.h", SOURCE_DIR / "physics.h")


def library_path() -> Path:
    """Return the generated library path for the current platform."""
    if sys.platform == "win32":
        return BUILD_DIR / "engine.dll"
    if sys.platform == "darwin":
        return BUILD_DIR / "engine.dylib"
    return BUILD_DIR / "engine.so"


def build_engine() -> Path:
    """Build the engine if missing or older than any C source or header."""
    target = library_path()
    # A packaged executable ships with a precompiled native engine.
    if getattr(sys, "frozen", False):
        if not target.is_file():
            raise RuntimeError(f"Bundled native library not found: {target}")
        return target
    newest_dependency = max(path.stat().st_mtime_ns for path in (*SOURCES, *HEADERS))
    if target.exists() and target.stat().st_mtime_ns >= newest_dependency:
        return target

    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    cc = os.environ.get("CC", "gcc")
    flags = ["-O2", "-std=c11", "-Wall", "-Wextra"]
    if sys.platform == "win32":
        flags += ["-shared"]
    elif sys.platform == "darwin":
        flags += ["-dynamiclib", "-fPIC"]
    else:
        flags += ["-shared", "-fPIC"]

    # Compile to a temporary file; a failed compilation cannot replace
    # an existing working binary.
    with tempfile.TemporaryDirectory(dir=BUILD_DIR) as temp:
        output = Path(temp) / target.name
        command = [
            cc, *flags, "-I", str(INCLUDE_DIR),
            *(str(source) for source in SOURCES),
            "-o", str(output), "-lm",
        ]
        try:
            subprocess.run(command, check=True, capture_output=True, text=True)
        except FileNotFoundError as exc:
            raise RuntimeError(
                "C compiler not found. Install GCC (MinGW-w64 on Windows) "
                "and ensure gcc is on PATH, or set CC to your compiler."
            ) from exc
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(
                f"C engine compilation failed:\n{shlex.join(command)}\n{exc.stderr}"
            ) from exc
        os.replace(output, target)
    return target
