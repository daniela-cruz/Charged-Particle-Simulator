#include "physics.h"

/* Coefficients of restitution for the existing inelastic wall model. */
static const double FLOOR_RESTITUTION = 0.5;
static const double WALL_RESTITUTION = 0.8;
static const double FLOOR_TANGENTIAL_DAMPING = 0.95;

void apply_boundaries(Particle *particles, int n, double width, double height)
{
    for (int i = 0; i < n; i++) {
        Particle *p = &particles[i];

        /*
         * Clamp positions to the box and reverse only outward velocities.
         * A particle already moving inward must not receive another bounce.
         */
        if (p->y < p->radius) {
            p->y = p->radius;
            if (p->vy < 0.0) {
                p->vy *= -FLOOR_RESTITUTION;
                p->vx *= FLOOR_TANGENTIAL_DAMPING;
            }
        } else if (p->y > height - p->radius) {
            p->y = height - p->radius;
            if (p->vy > 0.0) {
                p->vy *= -WALL_RESTITUTION;
            }
        }

        if (p->x < p->radius) {
            p->x = p->radius;
            if (p->vx < 0.0) {
                p->vx *= -WALL_RESTITUTION;
            }
        } else if (p->x > width - p->radius) {
            p->x = width - p->radius;
            if (p->vx > 0.0) {
                p->vx *= -WALL_RESTITUTION;
            }
        }
    }
}
