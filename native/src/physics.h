#ifndef CHARGED_PARTICLE_PHYSICS_H
#define CHARGED_PARTICLE_PHYSICS_H

#include "engine.h"

/* Internal stages of a simulation step; not part of the Python-facing API. */
void integrate_motion(Particle *particles, int n, double dt,
                      double gravity, double mag_field,
                      double elec_field_x, double elec_field_y);
void resolve_collisions(Particle *particles, int n);
void apply_boundaries(Particle *particles, int n, double width, double height);

#endif
