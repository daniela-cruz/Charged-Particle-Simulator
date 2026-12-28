"""Command-line interface for desktop and headless execution."""

import argparse
import sys

from .simulation import ParticleSimulation


def run_headless(sim: ParticleSimulation, output: str | None) -> None:
    """Exercise the engine without opening a window; optionally save a PNG."""
    sim.step(gravity=-9.8, magnetic=1.0, electric=1.0, steps=200)
    print(f"Simulation OK: {sim.num_particles} particles, t={sim.time:.2f}")
    if output:
        from matplotlib.figure import Figure
        from .visualization import ParticlePlot

        fig = Figure(figsize=(7, 7), layout="constrained")
        plot = ParticlePlot(fig.subplots(), sim)
        plot.update(-9.8, 1.0, 1.0)
        fig.savefig(output, dpi=120)
        print(f"Saved {output}")


def main() -> int:
    """Parse command-line options and dispatch the requested run mode."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headless", action="store_true", help="Run without a GUI")
    parser.add_argument("--output", help="Optional PNG filename for headless mode")
    args = parser.parse_args()
    if args.output and not args.headless:
        parser.error("--output requires --headless")
    try:
        sim = ParticleSimulation(seed=42 if args.headless else None)
        if args.headless:
            run_headless(sim, args.output)
        else:
            from .ui.desktop import run_desktop

            run_desktop(sim)
    except (RuntimeError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0

