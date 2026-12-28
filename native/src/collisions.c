#include <math.h>

#include "physics.h"

/* Resolve one overlapping pair of hard disks. */
static void resolve_pair(Particle *a, Particle *b)
{
    const double dx = b->x - a->x;
    const double dy = b->y - a->y;
    const double dist2 = dx * dx + dy * dy;
    const double min_dist = a->radius + b->radius;
    if (dist2 >= min_dist * min_dist) {
        return;
    }

    const double dist = sqrt(dist2);
    /* Normal points from a to b; choose +x if their centers coincide. */
    const double nx = dist > 0.0 ? dx / dist : 1.0;
    const double ny = dist > 0.0 ? dy / dist : 0.0;
    const double inv_a = 1.0 / a->mass;
    const double inv_b = 1.0 / b->mass;
    const double inv_sum = inv_a + inv_b;

    /*
     * Remove penetration using inverse-mass weighting. A lighter particle
     * moves farther than a heavier one, preserving the pair's center of mass.
     */
    const double overlap = min_dist - dist;
    a->x -= overlap * inv_a / inv_sum * nx;
    a->y -= overlap * inv_a / inv_sum * ny;
    b->x += overlap * inv_b / inv_sum * nx;
    b->y += overlap * inv_b / inv_sum * ny;

    /*
     * Positive (v_a - v_b) dot n means the particles are approaching.
     * Apply an elastic impulse only then; separating pairs need no impulse.
     */
    const double approach = (a->vx - b->vx) * nx + (a->vy - b->vy) * ny;
    if (approach > 0.0) {
        const double impulse = 2.0 * approach / inv_sum;
        a->vx -= impulse * inv_a * nx;
        a->vy -= impulse * inv_a * ny;
        b->vx += impulse * inv_b * nx;
        b->vy += impulse * inv_b * ny;
    }
}

void resolve_collisions(Particle *particles, int n)
{
    /* Visit each unordered pair once (O(n^2)). */
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            resolve_pair(&particles[i], &particles[j]);
        }
    }
}
