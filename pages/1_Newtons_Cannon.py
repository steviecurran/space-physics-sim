import numpy as np
import streamlit as st
from matplotlib.ticker import MaxNLocator

from app_helpers import planet_picker, code_panel, explain, fmt_time, section, setup_page, show
from physics.cannon import fire
from plotting.style import FONT, WFONT, WLEGEND, figure, plt, styled

setup_page("Newton's cannon")
st.title("Newton's cannon")
st.markdown("Fire a cannonball sideways from the top of a very tall mountain. "
            "Fast enough, and the ground curves away beneath it as quickly as it falls.")
explain("cannon", ["Background: why it matters", "The physics"])

run_fire = st.cache_data(fire)

with st.sidebar:
    p = planet_picker("cannon")
    R_km = p.R / 1e3
    h_max = float(min(2000.0, 0.5 * R_km))                 # keep the mountain smaller than the planet
    h_km = st.slider("Mountain height [km]", 0.0, h_max, float(min(600.0, 0.1 * R_km)),
                     step=h_max / 40, format="%.0f" if h_max >= 100 else "%.2f")
    r0 = p.R + h_km * 1e3
    v_circ = np.sqrt(p.GM / r0) / 1e3
    # Slider range up to 1.6 x escape speed, in steps that suit this planet
    v_top = 1.6 * np.sqrt(2) * v_circ
    v_step = next(x for x in (0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0)
                  if x >= v_top / 200)
    v_max = float(np.ceil(v_top / v_step) * v_step)
    decimals = max(0, -int(np.floor(np.log10(v_step))))
    v0 = st.slider("Launch speed [km/s]", v_step, v_max,
                   float(max(v_step, round(v_circ / v_step) * v_step)), step=v_step,
                   format=f"%.{decimals}f")
    angle = st.slider("Launch angle above horizontal [°]", 0, 90, 0)
    st.caption(f"Circular speed here: {v_circ:.2f} km/s · "
               f"escape speed: {np.sqrt(2) * v_circ:.2f} km/s")

tab1, tab2 = st.tabs(["One launch", "Several speeds"])

with tab1:
    run = run_fire(v0, angle, h_km, p)
    info, s = run.info, run.series

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Result", info["outcome"].capitalize())
    c2.metric("Circular speed", f"{info['v_circ'] / 1e3:.2f} km/s")
    c3.metric("Escape speed", f"{info['v_esc'] / 1e3:.2f} km/s")
    if info["outcome"] == "orbit":
        c4.metric("Orbital period", fmt_time(info["period"]))
    elif info["outcome"] == "lands":
        c4.metric("Flight time", fmt_time(s["t"][-1]))
    else:
        c4.metric("Speed far away", f"{np.sqrt(2 * info['E']) / 1e3:.2f} km/s")

    t_h = s["t"] / 3600
    fig = plt.figure(figsize=(12, 5))
    ax1 = plt.subplot2grid((3, 15), (0, 0), colspan=7, rowspan=3)
    ax2 = plt.subplot2grid((3, 15), (0, 9), colspan=6, rowspan=1)
    ax3 = plt.subplot2grid((3, 15), (1, 9), colspan=6, rowspan=1)
    ax4 = plt.subplot2grid((3, 15), (2, 9), colspan=6, rowspan=1)
    styled((ax1, ax2, ax3, ax4), font=WFONT)

    ax1.add_patch(plt.Circle((0, 0), p.R / 1e3, color=p.colour))
    ax1.plot(s["x"] / 1e3, s["y"] / 1e3, lw=2, c="r",
             label=rf"$v_{{\rm launch}} = {v0:.1f}$ km s$^{{-1}}$, $\theta = {angle}^\circ$")
    ax1.set_aspect("equal", adjustable="datalim")
    ax1.set_xlabel(r"$x$ [km]", size=WFONT)
    ax1.set_ylabel(r"$y$ [km]", size=WFONT)
    ax1.xaxis.set_major_locator(MaxNLocator(5))
    ax1.yaxis.set_major_locator(MaxNLocator(6))
    ax1.legend(fontsize=WLEGEND, loc="lower left", framealpha=0.9, handlelength=1.5)

    ax2.plot(t_h, s["a"], lw=2, c="b")
    ax2.set_ylabel(r"$a$ [m s$^{-2}$]", size=WFONT)
    ax2.xaxis.set_ticklabels([])

    ax3.plot(t_h, s["h"] / 1e3, lw=2, c="lime")
    ax3.set_ylabel(r"$h$ [km]", size=WFONT)
    ax3.xaxis.set_ticklabels([])

    ax4.plot(t_h, s["speed"] / 1e3, lw=2, c="orange")
    ax4.set_ylabel(r"$v$ [km s$^{-1}$]", size=WFONT)
    ax4.set_xlabel(r"Time, $t$ [h]", size=WFONT)
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.11, top=0.97, hspace=0.15)
    show(fig)

with tab2:
    # Speeds as fractions of the circular speed, so the choices suit any planet
    fractions = [0.3, 0.5, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5]
    options = [round(f * v_circ, 2) for f in fractions]
    speeds = st.multiselect("Launch speeds [km/s]", options,
                            default=[options[i] for i in (1, 3, 5, 7)],
                            key=f"speeds_{p.name}_{p.GM:.4g}_{p.R:.4g}_{h_km:.4g}")
    fig, ax = figure((5.5, 5.5))
    ax.add_patch(plt.Circle((0, 0), p.R / 1e3, color=p.colour))
    for v in sorted(speeds):
        r = run_fire(v, angle, h_km, p)
        ax.plot(r["x"] / 1e3, r["y"] / 1e3, lw=2,
                label=rf"$v = {v:.2f}$ km s$^{{-1}}$: {r.info['outcome']}")
    lim = 2 * p.R / 1e3
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x$ [km]", size=FONT)
    ax.set_ylabel(r"$y$ [km]", size=FONT)
    ax.legend(loc="lower left")
    plt.tight_layout()
    show(fig)

explain("cannon", ["Things to try"])
code_panel("""
g, R = 9.81, 6.37e6                      # surface gravity [m/s^2], radius [m]
x, y = 0.0, R + h                        # top of the mountain
vx, vy = v0, 0.0                         # fired sideways
dt = 1.0
for step in range(12000):
    r = (x**2 + y**2)**0.5               # distance from the centre
    if r < R: break                      # hit the ground
    a = g*R**2/r**2                      # gravity is weaker further out
    ax, ay = -a*x/r, -a*y/r              # always points to the centre
    vx, vy = vx + ax*dt, vy + ay*dt      # delta v = a delta t
    x, y = x + vx*dt, y + vy*dt          # delta s = v delta t
""")
