"""Shared Matplotlib view for both the desktop and browser front ends."""

from matplotlib.lines import Line2D
from matplotlib.patches import Circle


def charge_color(charge: float) -> str:
    """Map the sign of a charge to its display color."""
    if charge > 0:
        return "#cf4149"
    if charge < 0:
        return "#2876bc"
    return "#858b93"


class ParticlePlot:
    """Draw and update a simulation without evolving its physical state."""

    def __init__(self, ax, sim):
        """Create plot artists once for reuse in subsequent animation frames."""
        self.ax = ax
        self.sim = sim
        ax.set(xlim=(0, sim.width), ylim=(0, sim.height),
               xlabel="x", ylabel="y")
        ax.set_aspect("equal", adjustable="box")
        ax.grid(alpha=0.15)
        self.circles = [Circle((p.x, p.y), p.radius,
                               facecolor=charge_color(p.charge),
                               edgecolor="#20252b", linewidth=0.6)
                        for p in sim.particles]
        for circle in self.circles:
            ax.add_patch(circle)
        ax.legend(handles=[
            Line2D([], [], marker="o", linestyle="", color=charge_color(q), label=label)
            for q, label in [(1, "Positive"), (-1, "Negative"), (0, "Neutral")]
        ], loc="upper right", fontsize=8)
        self.title = ax.set_title("", fontsize=10)
        self.update(0.0, 0.0, 0.0)

    def update(self, gravity, electric, magnetic):
        """Refresh particle artists and field labels from the current state."""
        for circle, p in zip(self.circles, self.sim.particles):
            circle.center = (p.x, p.y)
            circle.set_radius(p.radius)
            circle.set_facecolor(charge_color(p.charge))
        g_direction = "↑" if gravity > 0 else "↓" if gravity < 0 else "–"
        e_direction = "→" if electric > 0 else "←" if electric < 0 else "–"
        b_direction = "⊙" if magnetic > 0 else "⊗" if magnetic < 0 else "–"
        self.title.set_text(
            f"t = {self.sim.time:.2f}   |   g_y = {gravity:.1f} {g_direction}"
            f"   |   E_x = {electric:.1f} {e_direction}"
            f"   |   B_z = {magnetic:.1f} {b_direction}",
        )
        return (*self.circles, self.title)
