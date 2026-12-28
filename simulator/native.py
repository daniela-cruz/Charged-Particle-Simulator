"""Define the ctypes interface to the compiled C physics engine."""

import ctypes
from functools import lru_cache

from .build import build_engine


class Particle(ctypes.Structure):
    """Mirror the C Particle structure in native/include/engine.h."""

    # This order and the C-compatible types are part of the native ABI.
    _fields_ = [
        ("x", ctypes.c_double),
        ("y", ctypes.c_double),
        ("vx", ctypes.c_double),
        ("vy", ctypes.c_double),
        ("radius", ctypes.c_double),
        ("mass", ctypes.c_double),
        ("charge", ctypes.c_double),
    ]


@lru_cache(maxsize=1)
def load_engine() -> ctypes.CDLL:
    """Load the compiled engine once per Python process and bind its API."""
    path = build_engine()
    try:
        lib = ctypes.CDLL(str(path))
    except OSError as exc:
        raise RuntimeError(
            f"Could not load {path.name}. Check that GCC and Python use the "
            "same architecture (e.g. both 64-bit). "
            f"Remove an outdated library and restart. Details: {exc}"
        ) from exc

    # Match the signature in engine.h exactly. The array is mutated in place.
    lib.update_positions.argtypes = [
        ctypes.POINTER(Particle),
        ctypes.c_int,        # n
        ctypes.c_double,     # dt
        ctypes.c_double,     # width
        ctypes.c_double,     # height
        ctypes.c_double,     # gravity (g_y)
        ctypes.c_double,     # mag_field (B_z)
        ctypes.c_double,     # elec_field_x
        ctypes.c_double,     # elec_field_y
    ]
    lib.update_positions.restype = None
    return lib
