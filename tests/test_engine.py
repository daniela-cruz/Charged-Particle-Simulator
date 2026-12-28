"""Physics regression tests against the compiled C engine."""

import math
import unittest

from simulator.native import Particle, load_engine


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = load_engine()

    def update(self, particles, dt=0.005, gravity=0.0, magnetic=0.0, electric=0.0):
        """Advance explicitly configured particles without a graphical interface."""
        self.lib.update_positions(
            particles, len(particles), dt,
            100.0, 100.0, gravity, magnetic, electric, 0.0,
        )

    def test_free_particle(self):
        particles = (Particle * 1)(Particle(50, 50, 3, -2, 1, 1, 1))
        self.update(particles, dt=0.1)
        p = particles[0]
        self.assertAlmostEqual(p.x, 50.3)
        self.assertAlmostEqual(p.y, 49.8)
        self.assertAlmostEqual(p.vx, 3)
        self.assertAlmostEqual(p.vy, -2)

    def test_constant_force(self):
        particles = (Particle * 1)(Particle(50, 50, 0, 0, 1, 2, 1))
        self.update(particles, dt=0.1, gravity=-10, electric=4)
        p = particles[0]
        self.assertAlmostEqual(p.vx, 0.2)
        self.assertAlmostEqual(p.vy, -1.0)
        self.assertAlmostEqual(p.x, 50.01)
        self.assertAlmostEqual(p.y, 49.95)

    def test_uniform_magnetic_field_conserves_speed_and_rotates(self):
        particles = (Particle * 1)(Particle(50, 50, 3, 4, 1, 1, 1))
        self.update(particles, dt=0.1, magnetic=3)
        p = particles[0]
        self.assertAlmostEqual(p.vx, 3 * math.cos(0.3) + 4 * math.sin(0.3))
        self.assertAlmostEqual(p.vy, -3 * math.sin(0.3) + 4 * math.cos(0.3))
        for _ in range(10000):
            self.update(particles, magnetic=3)
        self.assertAlmostEqual(math.hypot(p.vx, p.vy), 5, places=9)

    def test_neutral_particle_ignores_em_fields(self):
        particles = (Particle * 1)(Particle(50, 50, 3, 4, 1, 1, 0))
        self.update(particles, magnetic=10, electric=10)
        self.assertAlmostEqual(particles[0].vx, 3)
        self.assertAlmostEqual(particles[0].vy, 4)

    def test_equal_mass_collision_swaps_velocities(self):
        particles = (Particle * 2)(Particle(49, 50, 2, 0, 1, 1, 0),
                                   Particle(51, 50, -1, 0, 1, 1, 0))
        self.update(particles, dt=0.1)
        self.assertAlmostEqual(particles[0].vx, -1)
        self.assertAlmostEqual(particles[1].vx, 2)

    def test_unequal_mass_collision_conserves_momentum_and_energy(self):
        particles = (Particle * 2)(Particle(49, 50, 2, 0, 1, 1, 0),
                                   Particle(51, 50, -1, 0, 1, 3, 0))

        def conserved():
            return (sum(p.mass * p.vx for p in particles),
                    sum(0.5 * p.mass * (p.vx**2 + p.vy**2) for p in particles))

        before = conserved()
        self.update(particles, dt=0.1)
        after = conserved()
        for x, y in zip(before, after):
            self.assertAlmostEqual(x, y)
        self.assertAlmostEqual(particles[0].vx, -2.5)
        self.assertAlmostEqual(particles[1].vx, 0.5)

    def test_separating_particles_do_not_collide(self):
        particles = (Particle * 2)(Particle(49.5, 50, -1, 0, 1, 1, 0),
                                   Particle(50.5, 50, 1, 0, 1, 1, 0))
        self.update(particles)
        self.assertAlmostEqual(particles[0].vx, -1)
        self.assertAlmostEqual(particles[1].vx, 1)

    def test_wall_bounce(self):
        particles = (Particle * 1)(Particle(1.01, 50, -2, 0, 1, 1, 0))
        self.update(particles, dt=0.1)
        self.assertAlmostEqual(particles[0].x, 1)
        self.assertAlmostEqual(particles[0].vx, 1.6)

    def test_wall_does_not_reverse_inward_velocity(self):
        particles = (Particle * 1)(Particle(0.5, 50, 1, 0, 1, 1, 0))
        self.update(particles)
        self.assertAlmostEqual(particles[0].x, 1)
        self.assertAlmostEqual(particles[0].vx, 1)
