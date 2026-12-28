#ifndef CHARGED_PARTICLE_ENGINE_H
#define CHARGED_PARTICLE_ENGINE_H

#ifdef _WIN32
#define ENGINE_API __declspec(dllexport)
#else
#define ENGINE_API
#endif

/*
 * Public C/Python interface. Keep the field order and types synchronized with
 * Particle in simulator/native.py; ctypes accesses the same memory layout.
 */
typedef struct {
    double x, y;
    double vx, vy;
    double radius;
    double mass;
    double charge;
} Particle;

/*
 * Advance n particles in place by one time step.
 *
 * The box spans [0, width] x [0, height]. Gravity is the signed y
 * acceleration, mag_field is B_z, and elec_field_x/y are E_x and E_y.
 * The caller supplies positive masses, radii, dimensions and time step,
 * and a valid array of at least n particles. All quantities use simulation
 * units. The caller owns the particle array.
 */
ENGINE_API void update_positions(Particle *particles, int n, double dt,
                                 double width, double height,
                                 double gravity, double mag_field,
                                 double elec_field_x, double elec_field_y);

#endif
