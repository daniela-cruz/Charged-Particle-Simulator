# Charged Particle Simulator

An educational 2D physics simulator by Daniela Goel. A C11 engine evolves
charged hard disks under uniform electric and magnetic fields and gravity.
Python manages the particle state and provides desktop and browser interfaces.

## Quick start

Requirements: Python 3.10+ and a GCC-compatible C compiler. The native
library is built automatically on the first run; no precompiled binary is
required.

### Linux / WSL (Ubuntu)

From the extracted project directory:

```bash
sudo apt update
sudo apt install build-essential python3-venv

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Check that the Python-to-C connection works without a graphical display:

```bash
python main.py --headless
```

Expected output: `Simulation OK: 40 particles, t=1.00`

Then choose an interface:

```bash
# Browser (recommended in WSL or on a remote machine)
python -m streamlit run app.py

# Desktop (requires a graphical display and interactive Matplotlib backend)
python main.py
```

For Streamlit, open the URL printed in the terminal (usually
http://localhost:8501). Press Ctrl+C to stop the server. The desktop
interface may require `sudo apt install python3-tk` on Ubuntu.

### Windows (native)

Install 64-bit Python and MinGW-w64 GCC (for example, MSYS2 UCRT64).
In the MSYS2 UCRT64 shell, install GCC:

```bash
pacman -S --needed mingw-w64-ucrt-x86_64-gcc
```

Add the GCC binary directory (typically `C:\msys64\ucrt64\bin`) to PATH and
confirm that `gcc --version` works in a new PowerShell terminal. Then run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --headless
.\.venv\Scripts\python.exe -m streamlit run app.py
```

For the desktop application, run `.\.venv\Scripts\python.exe main.py`.

On macOS, install the command-line developer tools with
`xcode-select --install` if needed, then follow the Linux Python commands
without the apt commands. Set `CC=clang` if necessary.

### GitHub Codespaces / Streamlit hosting

The dev container installs the required tools and starts Streamlit on
port 8501. For Streamlit Community Cloud, use `app.py` as the entry file;
`requirements.txt` and `packages.txt` specify dependencies.

## Controls

- Change the signed gravity (along y), electric field (along x) and magnetic
  field (along z). Positive B_z points out of the screen.
- Red, blue and gray disks represent positive, negative and neutral charges.
- Change mass and charge settings and select **Apply & reset** to initialize
  a new system. Pause and resume to inspect the state.

## Project structure

```text
Charged-Particle-Simulator/
├── main.py                     # Desktop/headless entry point
├── app.py                      # Browser entry point
├── simulator/                  # Python package
│   ├── __init__.py
│   ├── cli.py                  # Command-line parsing and headless mode
│   ├── build.py                # Compile the native shared library
│   ├── native.py               # ctypes definitions and native API binding
│   ├── simulation.py           # Particle initialization, state and clock
│   ├── visualization.py        # Shared Matplotlib rendering
│   └── ui/
│       ├── __init__.py
│       ├── desktop.py          # Desktop controls and animation
│       └── web.py              # Streamlit controls and session state
├── native/
│   ├── include/
│   │   └── engine.h            # Public C interface and particle structure
│   └── src/
│       ├── engine.c            # Coordinate one physics step
│       ├── physics.h           # Internal function declarations
│       ├── motion.c            # Lorentz force and numerical integration
│       ├── collisions.c        # Elastic hard-disk collisions
│       └── boundaries.c        # Inelastic box boundaries
├── tests/
│   ├── test_engine.py          # Native physics regression tests
│   ├── test_simulation.py      # Python state and initialization tests
│   └── test_cli.py             # Headless entry point and PNG smoke test
├── docs/
│   ├── architecture.md         # Data flow, ABI and build process
│   └── physics.md              # Equations, algorithm and limitations
├── requirements.txt
├── packages.txt
├── .devcontainer/
├── .gitignore
└── .gitattributes
```

The `build/` directory is generated automatically and ignored by Git.
For a technical code review, start with [architecture.md](docs/architecture.md),
then [physics.md](docs/physics.md) and the tests.

## Tests

Run the full test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

Optional headless image:

```bash
python main.py --headless --output preview.png
```

The tests exercise the actual compiled C engine, not a Python reimplementation.
They check free motion, constant acceleration, magnetic speed conservation,
elastic collisions, wall handling, initialization, reproducibility and the
headless entry point.

## Model scope

The model uses uniform prescribed fields and consistent simulation units
(not calibrated SI). Disks collide elastically with one another and
inelastically with the box. Pair detection is quadratic in particle count,
and the fixed time step does not resolve continuous collision times.
It does not include Coulomb interactions between particles, relativistic
effects or radiation. See [physics.md](docs/physics.md) for details.

## Troubleshooting

- Missing Python dependency: run `python -m pip install -r requirements.txt`
  using the same interpreter that runs the application.
- Missing compiler: check `gcc --version` and PATH.
- Could not load the native library: stop the application, check that the
  compiler and Python have matching architectures, and remove the generated
  library in `build/` before retrying.
- No graphical display: use the Streamlit browser interface.
- After editing native code, restart Python to rebuild and reload the library.

## Validation of this refactor

Validated on Linux with Python 3.12 and GCC 14.2. All 14 tests passed,
including headless PNG rendering from a different working directory.
The C sources also compiled with warnings treated as errors. Compared
against the repaired version before restructuring: the raw particle state
matched exactly at 45 checkpoints across nine seeded scenarios (13,500
time steps per version). The refactor does not intentionally change the
numerical method or user-interface controls.

The interactive desktop window, Streamlit runtime, native Windows and macOS
were not exercised in this validation environment. Streamlit was unavailable
locally; the web module was syntax-checked, and its existing UI logic was
retained while moving it into the package.
