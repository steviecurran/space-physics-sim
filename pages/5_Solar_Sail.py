import numpy as np
import streamlit as st

from app_helpers import code_panel, explain, section, setup_page, show
from physics.core import AU, DAY, YEAR
from physics.sail import sail, speed_at
from plotting.style import FONT, WFONT, WLEGEND, figure, log_ticks, plt, styled

setup_page("Solar sail")
st.title("Solar sail")
st.markdown("Light carries momentum. A mirror bounces it back and gets twice the push. "
            "It's tiny, but it never runs out.")
explain("sail", ["Background: why it matters", "The physics"])

with st.sidebar:
    m = st.slider("Sail + payload mass [kg]", 1, 1000, 10)
    side = st.slider("Sail side length [m]", 50, 3000, 1000, step=50)
    r0_au = st.slider("Released from rest at [AU]", 0.2, 5.0, 1.0, step=0.1)
    gravity = st.checkbox("Include the Sun's gravity", value=True)
    years = st.slider("Simulate for [years]", 1, 10, 3)
    A = float(side)**2
    st.caption(f"Area {A / 1e6:.2f} km² · {1e3 * m / A:.2f} g per m²")

run = st.cache_data(sail)(m, A, r0_au, gravity, float(years))
s, info = run.series, run.info

c1, c2, c3, c4 = st.columns(4)
c1.metric("Starting push", f"{info['a0']:.3g} m/s²")
c2.metric("Push ÷ Sun's pull", f"{info['lightness']:.1f}" if gravity else "no gravity")
c3.metric(f"Speed after {years} years", f"{info['v_end'] / 1e3:.0f} km/s")
c4.metric("Top speed far away", f"{info['v_inf'] / 1e3:.0f} km/s")

if info["v_inf"] == 0:
    st.error("The Sun's gravity beats the push from light. Make the sail bigger or lighter.")
else:
    t_d = s["t"] / DAY
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    styled(axes, font=WFONT)
    axes[0].plot(t_d, s["v"] / 1e3, lw=2, c="b", label="Simulation")
    axes[0].plot(t_d, speed_at(s["r"], info["a0"], info["g0"], r0_au * AU) / 1e3, ":", lw=2,
                 c="orange", label="Exact, from energy")
    axes[0].axhline(info["v_inf"] / 1e3, ls="dashed", c="k", lw=1.5,
                    label=rf"Top speed $\sqrt{{2a_0r_0}}$ = {info['v_inf'] / 1e3:.0f} km s$^{{-1}}$")
    axes[0].set_ylabel(r"Speed [km s$^{-1}$]", size=WFONT)
    axes[0].legend(fontsize=WLEGEND, loc="lower right")

    axes[1].plot(t_d, s["r"] / AU, lw=2, c="r")
    axes[1].set_yscale("log")
    for name, d in [("Mars", 1.52), ("Jupiter", 5.2), ("Saturn", 9.5), ("Neptune", 30.1),
                    ("Heliopause", 120)]:
        if s["r"].min() / AU < d < s["r"].max() / AU:
            axes[1].axhline(d, ls="dotted", c="grey", lw=1)
            axes[1].text(t_d[-1], d, f" {name}", va="center", size=0.75 * WFONT)
    log_ticks(axes[1], "y")
    axes[1].set_ylabel("Distance from the Sun [AU]", size=WFONT)
    for ax in axes:
        ax.set_xlabel(r"Time [days]", size=WFONT)
    plt.tight_layout()
    show(fig)

    section("Race to Alpha Centauri (4.37 light years)")
    names = ["Light", "Your sail", "Voyager 1 (17 km/s)"]
    vals = [info["light_years"], info["t_alpha_years"], info["voyager_years"]]
    fig, ax = figure((8, 2.8), font=WFONT)
    ax.barh(names[::-1], vals[::-1], color=["grey", "b", "gold"][::-1])
    for y, val in enumerate(vals[::-1]):
        ax.text(val, y, f"  {val:,.0f} years", va="center", size=0.8 * WFONT)
    ax.set_xscale("log")
    ax.set_xlim(1, 50 * max(vals))
    log_ticks(ax, "x")
    ax.set_xlabel("Travel time [years]", size=WFONT)
    ax.tick_params(axis="y", which="minor", left=False, right=False)
    plt.tight_layout()
    show(fig)
    st.caption("The sail gets almost all its speed in the first few months, while it's close "
               "to the Sun. Release it closer in for a faster trip.")

explain("sail", ["Things to try"])
code_panel("""
L = 3.83e26             # Sun's luminosity [W]
c = 3.0e8               # speed of light [m/s]
A = 1.0e6               # sail area, 1 km x 1 km [m^2]
m = 10.0                # sail mass [kg]
r, v, t = AU, 0.0, 0.0  # start at Earth's distance, at rest
dt = 3600.0             # one-hour steps
while t < 365*24*3600:
    a = L*A/(2*np.pi*m*c*r**2)  # push from sunlight
    v = v + a*dt
    r = r + v*dt
    t = t + dt
""")
