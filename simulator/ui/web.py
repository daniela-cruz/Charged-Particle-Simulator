"""Streamlit browser controls and rendering."""

import streamlit as st
from matplotlib.figure import Figure

from ..simulation import CHARGE_MODES, ParticleSimulation
from ..visualization import ParticlePlot


def main() -> None:
    """Render controls and schedule incremental simulation frames."""
    st.set_page_config(page_title="Charged Particle Simulator", layout="wide")
    st.title("Charged Particle Simulator")
    st.caption(
        "C physics engine · uniform electric and magnetic fields · hard-disk collisions"
    )
    # Streamlit reruns the script after input changes, so state is session-local.
    if "sim" not in st.session_state:
        try:
            st.session_state.sim = ParticleSimulation()
        except (RuntimeError, OSError) as exc:
            st.error(str(exc))
            st.stop()

    sim = st.session_state.sim
    with st.sidebar:
        st.header("Fields")
        gravity = st.slider("Gravity (g_y)", -20.0, 20.0, -9.8)
        electric = st.slider("Electric field (E_x)", -30.0, 30.0, 0.0)
        magnetic = st.slider("Magnetic field (B_z)", -15.0, 15.0, 0.0)
        st.header("Particles")
        mass = st.slider("Base mass", 0.1, 5.0, 1.0)
        random_masses = st.checkbox("Random masses")
        charges = st.radio("Charge mode", CHARGE_MODES)
        if st.button("Apply & reset", use_container_width=True):
            try:
                sim.reset(mass, charges, random_masses)
            except ValueError as exc:
                st.error(str(exc))
        running = st.toggle("Running", value=True)
        st.caption("Mass and charge settings apply when you reset.")

    # A Streamlit fragment reruns only this region between UI interactions.
    # Avoid a blocking loop and keep each render local to its frame.
    @st.fragment(run_every=0.10 if running else None)
    def render_frame():
        if running:
            sim.step(gravity, magnetic, electric, steps=10)
        fig = Figure(figsize=(6.5, 6.0), layout="constrained")
        plot = ParticlePlot(fig.subplots(), sim)
        plot.update(gravity, electric, magnetic)
        st.pyplot(fig, clear_figure=True)

    render_frame()
