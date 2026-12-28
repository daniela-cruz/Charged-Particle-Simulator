"""Own the particle state and advance the simulation through the native API."""

import numpy as np

from .native import Particle, load_engine

CHARGE_MODES = ("Mixed (+/-)", "All Positive", "All Neutral")


class ParticleSimulation:
    """Represent hard disks moving in a 2D box under uniform external fields."""

    def __init__(
        self,
        num_particles: int = 40,
        width: float = 100.0,
        height: float = 100.0,
        dt: float = 0.005,
        seed: int | None = None,
    ) -> None:
        """Initialize a system; an optional seed makes its state reproducible."""
        if num_particles <= 0 or min(width, height, dt) <= 0:
            raise ValueError("Particle count, dimensions and dt must be positive.")
        self.num_particles = num_particles
        self.width, self.height, self.dt = width, height, dt
        self.rng = np.random.default_rng(seed)
        self.lib = load_engine()
        self.particles = (Particle * num_particles)()
        self.time = 0.0
        self.reset()

    def reset(
        self,
        mass: float = 1.0,
        charge_mode: str = "Mixed (+/-)",
        random_masses: bool = False,
    ) -> None:
        """Generate non-overlapping particles and reset the simulation clock."""
        if not np.isfinite(mass) or mass <= 0:
            raise ValueError("Mass must be finite and positive.")
        if charge_mode not in CHARGE_MODES:
            raise ValueError("Invalid charge mode.")

        # Build a new array before replacing the active state. If placement
        # fails, the previous particles and simulation time remain intact.
        new_particles = (Particle * self.num_particles)()
        for i, particle in enumerate(new_particles):
            particle.mass = (
                mass * self.rng.uniform(0.5, 3.0) if random_masses else mass
            )
            # Constant areal density: particle area is proportional to mass.
            particle.radius = 1.5 * np.sqrt(particle.mass)
            particle.charge = self._initial_charge(i, charge_mode)

            self._place_particle(particle, new_particles[:i])
            particle.vx, particle.vy = self.rng.uniform(-8, 8, 2)

        self.particles = new_particles
        self.time = 0.0

    @staticmethod
    def _initial_charge(index: int, charge_mode: str) -> float:
        """Return the particle charge for the chosen initialization mode."""
        if charge_mode == "All Neutral":
            return 0.0
        if charge_mode == "All Positive":
            return 1.0
        return 1.0 if index % 2 == 0 else -1.0

    def _place_particle(self, particle: Particle, placed: list[Particle]) -> None:
        """Sample a position inside the box that does not overlap prior disks."""
        if 2 * particle.radius >= min(self.width, self.height):
            raise ValueError("Particles are too large for the simulation box.")

        # Rejection sampling is simple for this small, sparsely filled box.
        # Bound the number of attempts to avoid hanging in dense configurations.
        for _ in range(5000):
            particle.x = self.rng.uniform(
                particle.radius, self.width - particle.radius
            )
            particle.y = self.rng.uniform(
                particle.radius, self.height - particle.radius
            )
            if all(
                (particle.x - other.x) ** 2 + (particle.y - other.y) ** 2
                >= (particle.radius + other.radius) ** 2
                for other in placed
            ):
                return
        raise ValueError("Could not place particles. Reduce mass or count.")

    def step(
        self,
        gravity: float = -9.8,
        magnetic: float = 0.0,
        electric: float = 0.0,
        steps: int = 1,
    ) -> None:
        """Advance fixed time steps with E=(electric, 0) and B=(0, 0, magnetic)."""
        for _ in range(steps):
            self.lib.update_positions(
                self.particles, self.num_particles, self.dt,
                self.width, self.height, gravity, magnetic, electric, 0.0,
            )
        self.time += steps * self.dt
