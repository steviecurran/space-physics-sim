"""Figures for the Home page: the Newton's cannon picture and the page previews.

Everything is drawn from the real simulations, returned as PNG bytes so
Streamlit can cache them.
"""
import io

import numpy as np

from physics.cannon import fire
from physics.core import AU, DAY, PLANETS
from physics.drag import fly
from physics.energy import budget
from physics.rocket import Stage, launch
from physics.sail import sail
from plotting.style import plt, style_plot_axes


def _png(fig, dpi=150, **kwargs):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, **kwargs)
    plt.close(fig)
    return buf.getvalue()


def newton_picture():
    """Newton's thought experiment, drawn from the simulation, on a night sky."""
    earth = PLANETS["Earth"]
    R = earth.R / 1e3
    h = 1500.0                                       # a (very) tall mountain [km]
    shots = [(5.0, "#ffb347", "lands"), (6.4, "#ff6f61", "lands"),
             (7.11, "#7cfc00", "orbit"), (7.9, "#40e0d0", "ellipse"),
             (10.5, "#e0b0ff", "escapes")]

    fig, ax = plt.subplots(figsize=(7, 6.2))
    fig.patch.set_facecolor("#0b1026")
    ax.set_facecolor("#0b1026")

    rng = np.random.default_rng(3)                   # stars
    n = 260
    ax.scatter(rng.uniform(-2.6 * R, 2.6 * R, n), rng.uniform(-2.6 * R, 2.6 * R, n),
               s=rng.uniform(0.2, 3.0, n), c="white", alpha=0.8, lw=0, zorder=0)

    ax.add_patch(plt.Circle((0, 0), R * 1.04, color="#5aa9e6", alpha=0.25, zorder=1))  # atmosphere glow
    ax.add_patch(plt.Circle((0, 0), R, color="#2e6fbf", zorder=2))
    ax.add_patch(plt.Polygon([[-900, R - 200], [0, R + h], [900, R - 200]],
                             color="#8a7f72", zorder=3))                              # the mountain
    ax.add_patch(plt.Polygon([[-260, R + h - 430], [0, R + h], [260, R + h - 430]],
                             color="white", zorder=4))                                # snow cap

    for v0, col, label in shots:
        run = fire(v0, 0.0, h, "Earth", dt=5.0, t_max_h=4 if label == "escapes" else None)
        ax.plot(run["x"] / 1e3, run["y"] / 1e3, color=col, lw=2.2, zorder=5,
                label=f"{v0:.1f} km/s: {label}")
    ax.plot(0, R + h, "o", ms=6, color="white", zorder=6)

    ax.set_xlim(-2.6 * R, 2.6 * R)
    ax.set_ylim(-2.9 * R, 2.2 * R)
    ax.set_aspect("equal")
    ax.axis("off")
    leg = ax.legend(loc="lower left", fontsize=10, frameon=False, labelcolor="white",
                    title="Fired sideways from the mountain top")
    leg.get_title().set_color("white")
    fig.subplots_adjust(0, 0, 1, 1)
    return _png(fig, facecolor=fig.get_facecolor())


def _thumb():
    fig, ax = plt.subplots(figsize=(3.2, 2.3))
    style_plot_axes(ax, plot_font=10, ax_width=1.5, grid=False)
    return fig, ax


def previews():
    """One small plot per page, keyed by page name."""
    out = {}

    # Newton's cannon
    fig, ax = _thumb()
    R = PLANETS["Earth"].R / 1e3
    ax.add_patch(plt.Circle((0, 0), R, color="lightblue"))
    for v0, col in [(5.0, "orange"), (7.56, "r"), (9.0, "b")]:
        run = fire(v0, 0.0, 600.0, dt=5.0)
        ax.plot(run["x"] / 1e3, run["y"] / 1e3, lw=1.6, c=col)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xticklabels([]); ax.set_yticklabels([])
    fig.tight_layout()
    out["cannon"] = _png(fig)

    # Rocket launch
    fig, ax = _thumb()
    run = launch([Stage(3e5, 1.9e5, 2000.0, 3750.0)], 1e4, coast_time=300.0, dt=0.5)
    ax.plot(run["t"], run["h"] / 1e3, lw=1.6, c="b")
    ax.set_xlabel("Time [s]", size=10); ax.set_ylabel("Height [km]", size=10)
    fig.tight_layout()
    out["rocket"] = _png(fig)

    # Air drag
    fig, ax = _thumb()
    run = fly(80, 0.7, 0.7, h0=4000, thin_air=False, dt=0.05,
              chute=dict(Cd=1.5, A=25, at_time=40, inflate=3.0), t_max=120)
    ax.plot(run["t"], run["speed"], lw=1.6, c="b")
    ax.plot(run["t"], np.minimum(9.81 * run["t"], 75), "--", lw=1.4, c="r")
    ax.set_ylim(0, 75)
    ax.set_xlabel("Time [s]", size=10); ax.set_ylabel("Speed [m/s]", size=10)
    fig.tight_layout()
    out["drag"] = _png(fig)

    # Energy budget
    fig, ax = _thumb()
    b = budget(fire(8.4, 0.0, 600.0, dt=5.0))
    t = b["t"] / 3600
    ax.stackplot(t, b["ke"] / 1e6, b["pe"] / 1e6, colors=["#4c72b0", "#55a868"], alpha=0.85)
    ax.set_xlim(t[0], t[-1]); ax.set_ylim(0, None)
    ax.set_xlabel("Time [h]", size=10); ax.set_ylabel("MJ/kg", size=10)
    fig.tight_layout()
    out["energy"] = _png(fig)

    # Solar sail
    fig, ax = _thumb()
    run = sail(10.0, 1e6, years=1.0, dt=6 * 3600.0)
    ax.plot(run["t"] / DAY, run["v"] / 1e3, lw=1.6, c="b")
    ax.axhline(run.info["v_inf"] / 1e3, ls="dashed", c="k", lw=1.2)
    ax.set_xlabel("Time [days]", size=10); ax.set_ylabel("Speed [km/s]", size=10)
    fig.tight_layout()
    out["sail"] = _png(fig)
    return out
