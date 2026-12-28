"""Tests for Python-side initialization and simulation state."""

import math
import unittest

from simulator.simulation import ParticleSimulation


class SimulationTests(unittest.TestCase):
    def test_seeded_simulation_remains_finite_and_bounded(self):
        sim = ParticleSimulation(seed=42)
        for _ in range(100):
            sim.step(gravity=-9.8, magnetic=10, electric=20, steps=10)
        for p in sim.particles:
            self.assertTrue(all(math.isfinite(v) for v in (p.x, p.y, p.vx, p.vy)))
            self.assertLessEqual(p.radius, p.x)
            self.assertLessEqual(p.x, sim.width - p.radius)
            self.assertLessEqual(p.radius, p.y)
            self.assertLessEqual(p.y, sim.height - p.radius)
        self.assertAlmostEqual(sim.time, 5)

    def test_reset_mass_charge_and_initial_overlap(self):
        sim = ParticleSimulation(seed=5)
        sim.reset(mass=3, random_masses=True, charge_mode="All Neutral")
        self.assertTrue(all(1.5 <= p.mass <= 9 and p.charge == 0
                            for p in sim.particles))
        for i, p in enumerate(sim.particles):
            for q in sim.particles[i+1:]:
                self.assertGreaterEqual(math.hypot(p.x-q.x, p.y-q.y),
                                        p.radius+q.radius)

    def test_same_seed_produces_same_state(self):
        first = ParticleSimulation(seed=42)
        second = ParticleSimulation(seed=42)
        self.assertEqual(bytes(first.particles), bytes(second.particles))

    def test_failed_reset_preserves_state(self):
        sim = ParticleSimulation(seed=42)
        sim.step(steps=10)
        before = bytes(sim.particles)
        time_before = sim.time
        with self.assertRaises(ValueError):
            sim.reset(mass=10000.0)
        self.assertEqual(bytes(sim.particles), before)
        self.assertEqual(sim.time, time_before)
