#include <math.h>

#include "physics.h"

void integrate_motion(Particle *particles, int n, double dt,
                      double gravity, double mag_field,
                      double elec_field_x, double elec_field_y)
{
    for (int i = 0; i < n; i++) {
        Particle *p = &particles[i];
        const double qm = p->charge / p->mass;
        const double ax = qm * elec_field_x;
        const double ay = gravity + qm * elec_field_y;
        const double old_vx = p->vx;
        const double old_vy = p->vy;

        /* First half-kick from electric force and gravity. */
        const double vx = old_vx + 0.5 * ax * dt;
        const double vy = old_vy + 0.5 * ay * dt;

        /*
         * For B = B_z e_z, the Lorentz force rotates velocity by -theta
         * in the xy plane. Rotation preserves speed in a pure B field.
         */
        const double theta = qm * mag_field * dt;
        const double c = cos(theta);
        const double s = sin(theta);

        /* Rotate, then apply the second electric/gravity half-kick. */
        p->vx = c * vx + s * vy + 0.5 * ax * dt;
        p->vy = -s * vx + c * vy + 0.5 * ay * dt;

        /* Trapezoidal position update using both endpoint velocities. */
        p->x += 0.5 * (old_vx + p->vx) * dt;
        p->y += 0.5 * (old_vy + p->vy) * dt;
    }
}
