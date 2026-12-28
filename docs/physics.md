# Physical model and numerical method

## Equations of motion

Each disk has positive mass m, charge q, center position r and velocity v.
The external fields are uniform and prescribed. In vector form,

```text
dr/dt = v
dv/dt = (q/m) (E + v × B) + g
```

The native engine uses E = (E_x, E_y, 0), B = (0, 0, B_z)
and g = (0, g_y, 0). The front ends currently expose E_x, B_z and g_y.
The disk radius is 1.5 sqrt(m), giving constant areal density in the model.

## Time integration (`motion.c`)

For a time step h, define the acceleration from gravity and the electric
field as a = (q/m) E + g, and theta = (q/m) B_z h.

1. Apply a half-step velocity kick: v_minus = v_old + (h/2) a.
2. Apply the exact magnetic rotation:

   ```text
   v_rot,x =  cos(theta) v_minus,x + sin(theta) v_minus,y
   v_rot,y = -sin(theta) v_minus,x + cos(theta) v_minus,y
   ```

3. Apply the second half-step electric/gravity kick:
   v_new = v_rot + (h/2) a.
4. Advance position with the trapezoidal velocity average:
   r_new = r_old + (h/2) (v_old + v_new).

The splitting gives the exact magnetic velocity rotation for a uniform
pure magnetic field and preserves speed up to roundoff in that case.
The trapezoidal position update is approximate for circular motion; a
finite step can still cause trajectory/radius error.

## Particle collisions (`collisions.c`)

Once the positions are advanced, each unordered disk pair is examined.
A contact is detected when the center distance is smaller than the sum
of radii. The normal n points from the first disk to the second.
The centers are moved apart along n with inverse-mass weighting.

Let u = (v_a - v_b) dot n. For u > 0, the pair is approaching.
For an elastic collision the impulse magnitude is

```text
J = 2u / (1/m_a + 1/m_b)
v_a <- v_a - J n / m_a
v_b <- v_b + J n / m_b
```

This preserves the pair's total momentum and kinetic energy. An already
separating overlapping pair is corrected geometrically without receiving
another impulse. An exactly coincident pair uses a deterministic +x normal.

## Boundaries (`boundaries.c`)

Positions are clamped so that the disks remain inside the box.
Outward normal velocities reverse with restitution 0.8 at the side walls
and ceiling, and 0.5 at the floor. The floor additionally scales tangential
velocity by 0.95. These dissipative walls intentionally do not conserve
the particles' total kinetic energy.

## Assumptions and limitations

- Consistent simulation units are used, not calibrated physical SI values.
- External fields are uniform; there are no inter-particle Coulomb forces,
  radiation, or relativistic corrections.
- Contacts are checked at discrete time steps. Fast particles may tunnel
  through one another; sequential pair resolution in dense systems may
  leave overlaps after a single pass.
- Pairwise collision detection is O(n²).
- Energy and particle momentum are not generally conserved when external
  forces or dissipative walls act. Conservation tests isolate the relevant
  circumstances.
- The display refresh rate is not a guarantee of real-time physical speed.
