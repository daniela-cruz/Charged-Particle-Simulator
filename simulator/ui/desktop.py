"""Matplotlib desktop controls and animation."""

from ..simulation import CHARGE_MODES, ParticleSimulation
from ..visualization import ParticlePlot


def run_desktop(sim: ParticleSimulation) -> None:
    """Create the interactive desktop view and start its animation."""
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    from matplotlib.widgets import Button, RadioButtons, Slider

    if plt.get_backend().lower() in ("agg", "pdf", "ps", "svg", "cairo", "template"):
        raise RuntimeError(
            "No interactive display detected. Use 'python -m streamlit run app.py' "
            "to open the browser version, or 'python main.py --headless'."
        )

    # Keep all widget references alive for the life of the window.
    fig, ax = plt.subplots(figsize=(10.5, 7.6))
    fig.canvas.manager.set_window_title("Charged Particle Simulator")
    fig.subplots_adjust(left=0.09, right=0.76, bottom=0.32, top=0.93)
    plot = ParticlePlot(ax, sim)
    gravity = Slider(fig.add_axes([0.16, 0.23, 0.48, 0.025]),
                     "Gravity", -20.0, 20.0, valinit=-9.8)
    electric = Slider(fig.add_axes([0.16, 0.18, 0.48, 0.025]),
                      "Electric Eₓ", -30.0, 30.0, valinit=0.0)
    magnetic = Slider(fig.add_axes([0.16, 0.13, 0.48, 0.025]),
                      "Magnetic Bz", -15.0, 15.0, valinit=0.0)
    mass = Slider(fig.add_axes([0.16, 0.08, 0.48, 0.025]),
                  "Base mass", 0.1, 5.0, valinit=1.0)
    charges = RadioButtons(fig.add_axes([0.76, 0.53, 0.23, 0.18]),
                           CHARGE_MODES)
    masses = RadioButtons(fig.add_axes([0.76, 0.37, 0.23, 0.12]),
                          ("Equal Mass", "Random Masses"))
    reset = Button(fig.add_axes([0.77, 0.28, 0.20, 0.06]), "Apply & reset")
    pause = Button(fig.add_axes([0.77, 0.20, 0.20, 0.06]), "Pause")
    status = fig.text(0.76, 0.15, "", fontsize=9, wrap=True)
    is_paused = False

    # Event callbacks close over the current simulation and its widgets.
    def update(_frame):
        if not is_paused:
            sim.step(gravity.val, magnetic.val, electric.val, steps=4)
        return plot.update(gravity.val, electric.val, magnetic.val)

    def on_reset(_event):
        try:
            sim.reset(mass.val, charges.value_selected,
                      masses.value_selected == "Random Masses")
            status.set_text("")
        except ValueError as exc:
            status.set_text(str(exc))
        plot.update(gravity.val, electric.val, magnetic.val)
        fig.canvas.draw_idle()

    def on_pause(_event):
        nonlocal is_paused
        is_paused = not is_paused
        pause.label.set_text("Resume" if is_paused else "Pause")
        fig.canvas.draw_idle()

    reset.on_clicked(on_reset)
    pause.on_clicked(on_pause)
    animation = FuncAnimation(fig, update, interval=20,
                              cache_frame_data=False, blit=False)
    # Matplotlib needs a live animation reference until the window closes.
    fig._particle_animation = animation
    plt.show()
