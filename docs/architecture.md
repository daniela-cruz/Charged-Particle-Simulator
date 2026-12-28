# Architecture and data flow

## Responsibility boundaries

The program has three principal layers:

1. **Presentation:** `simulator/ui/` reads the controls and asks the
   simulation to advance. `visualization.py` renders the resulting state;
   it does not calculate forces or evolve the particles.
2. **Python application:** `simulation.py` owns the array of particles,
   initializes non-overlapping disks, tracks time and invokes the C engine.
   The UI is not needed to instantiate or test a simulation.
3. **Native physics:** `native/src/` contains the numerical algorithm.
   The public interface is declared in `native/include/engine.h`.

The root scripts are launchers. `main.py` delegates argument parsing and
run-mode selection to `simulator/cli.py`. `app.py` delegates the browser
interface to `simulator/ui/web.py`. Neither launcher implements physics.

## One simulation frame

```text
Desktop / Streamlit controls
            |
            v
ParticleSimulation.step()
            |
            v
ctypes-bound update_positions()
            |
            v
+----------- C physics engine -----------+
| integrate_motion()                     |
| resolve_collisions()                   |
| apply_boundaries()                     |
+----------------------------------------+
            |
            v  (same particle array, updated in place)
ParticleSimulation updates its clock
            |
            v
ParticlePlot.update() reads current state
```

The UI can request several fixed-duration physics steps per rendered frame.
The simulation time is independent of the wall-clock rendering interval.

## Native interface

The C function `update_positions()` receives a pointer to the first element
of a contiguous array of `Particle` structures and the number of elements.
The Python object is a ctypes array; the C function mutates its fields
directly. No per-particle Python-to-C copy is needed.

The Python definition in `simulator/native.py` must match the public C header:

| Field | C type | Meaning |
| --- | --- | --- |
| `x`, `y` | double | Position |
| `vx`, `vy` | double | Velocity |
| `radius` | double | Disk radius |
| `mass` | double | Positive mass |
| `charge` | double | Signed charge |

Field order and types are part of the application binary interface (ABI).
The caller owns the memory. The C engine does not allocate or retain it.

Function arguments after the array and particle count are the time step,
box width and height, signed y gravity, z magnetic field, and x/y electric
field components. The Python application currently fixes E_y to zero. The
native API returns void; the updated particle state is the result.

## Building and loading

`simulator/build.py` invokes GCC (or the compiler specified by `CC`) on
the four C compilation units. The compiler includes both the public header
and the internal declarations. It writes a shared library under `build/`:

- Linux / WSL: `engine.so`
- Windows: `engine.dll`
- macOS: `engine.dylib`

The build runs only if the target is missing or a source/header is newer.
Compilation uses a temporary output file, so failure does not replace
an existing library. Paths are derived from the module location rather
than the current working directory. `native.py` loads and binds the
library once per Python process. Changes to the native source require
restarting Python. Delete the generated library to force a clean build.

## Maintenance conventions

- Keep the entry points small; put reusable application logic in the package.
- Add new public native declarations to `engine.h`; keep implementation
  helpers in the internal header or make them file-local with `static`.
- Follow PEP 8 naming and formatting in Python: snake_case functions and
  variables, PascalCase classes, four-space indentation. Document contracts
  and non-obvious behavior with concise docstrings and comments.
- In C use descriptive snake_case identifiers, consistent braces and
  indentation, public header comments and short comments for mathematical
  intent or assumptions. Avoid comments that merely repeat statements.
- Keep generated binaries, virtual environments and editor-local settings
  out of version control.
- Add regression tests when changing physics or the C/Python interface.
