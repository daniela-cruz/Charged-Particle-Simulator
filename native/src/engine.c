#include "engine.h"
#include "physics.h"

void update_positions(Particle *particles, int n, double dt,
                      double width, double height,
                      double gravity, double mag_field,
                      double elec_field_x, double elec_field_y)
{
    /*
     * Preserve this order: integrate external forces, resolve particle
     * contacts, then enforce the box boundaries.
     */
    integrate_motion(particles, n, dt, gravity, mag_field,
                     elec_field_x, elec_field_y);
    resolve_collisions(particles, n);
    apply_boundaries(particles, n, width, height);
}
