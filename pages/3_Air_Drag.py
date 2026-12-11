import numpy as np
import streamlit as st

from app_helpers import code_panel, explain, fmt_time, section, setup_page, show
from physics.core import PLANETS
from physics.drag import fly, range_no_drag, terminal_velocity
from plotting.style import FONT, WFONT, WLEGEND, figure, plt, styled

setup_page("Air drag")
st.title("Air drag")
st.markdown(r"Drag grows with the square of the speed, $F = \frac{1}{2}\rho C_D A v^2$, "
            "and always points against the motion.")
explain("drag", ["Background: why it matters", "The physics"])

run_fly = st.cache_data(fly)
tab1, tab2, tab3 = st.tabs(["Skydiver", "Football", "Landing on Mars"])

# ---------------------------------------------------------------- skydiver
with tab1:
    c1, c2, c3 = st.columns(3)
    m = c1.slider("Mass [kg]", 40, 150, 80)
    h0 = c1.slider("Jump height [m]", 1000, 6000, 4000, step=100)
    Cd1 = c2.slider("Body C_D", 0.3, 1.3, 0.7, step=0.05)
    A1 = c2.slider("Body area [m²]", 0.2, 1.2, 0.7, step=0.05)
    t_open = c2.slider("Open the parachute after [s]", 5, 90, 40)
    Cd2 = c3.slider("Parachute C_D", 0.5, 2.0, 1.5, step=0.1)
    A2 = c3.slider("Parachute area [m²]", 5, 60, 25)
    thin = c3.checkbox("Air thins with height", value=False)
    show_s = st.radio("Plot", ["Speed", "Height"], horizontal=True)

    run = run_fly(m, Cd1, A1, h0=h0, thin_air=thin,
                  chute=dict(Cd=Cd2, A=A2, at_time=t_open, inflate=3.0))
    s, info = run.series, run.info
    rho = PLANETS["Earth"].rho0
    vt1 = terminal_velocity(m, Cd1, A1, rho, 9.81)
    vt2 = terminal_velocity(m, Cd2, A2, rho, 9.81)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Terminal velocity, free fall", f"{vt1:.1f} m/s")
    k2.metric("Terminal velocity, parachute", f"{vt2:.1f} m/s")
    k3.metric("Landing speed", f"{info['landing_speed']:.1f} m/s")
    k4.metric("Time to the ground", fmt_time(info["flight_time"]))
    if info["t_open"] is None:
        st.error("The skydiver reached the ground before the parachute opened!")

    fig, ax = figure((7, 4))
    label = rf"$m = {m}$ kg, $C_D = {Cd1:.2f}/{Cd2:.2f}$, $A = {A1:.1f}/{A2}$ m$^2$"
    if show_s == "Speed":
        ax.plot(s["t"], s["speed"], lw=2, c="b", label=label)
        ax.plot(s["t"], np.minimum(9.81 * s["t"], 1.1 * s["speed"].max()), "--", lw=2, c="r",
                label=r"Without air drag: $v = gt$")
        ax.axhline(vt1, ls="dotted", c="k", lw=1.5)
        ax.set_ylabel(r"Speed, $v$ [m s$^{-1}$]", size=FONT)
        ax.set_ylim(0, 1.1 * s["speed"].max())
    else:
        ax.plot(s["t"], s["h"], lw=2, c="r", label=label)
        ax.set_ylabel(r"Height, $h$ [m]", size=FONT)
        ax.set_ylim(0, None)
    if info["t_open"] is not None:
        ax.axvline(info["t_open"], ls="dotted", c="grey", lw=1.5)
    ax.set_xlabel(r"Time, $t$ [s]", size=FONT)
    ax.legend(loc="upper right")
    plt.tight_layout()
    show(fig)

# ---------------------------------------------------------------- football
with tab2:
    c1, c2, c3 = st.columns(3)
    u = c1.slider("Kick speed [m/s]", 5.0, 40.0, 25.0, step=0.5)
    angle = c1.slider("Kick angle [°]", 5, 85, 40)
    mass_g = c2.slider("Ball mass [g]", 50, 1000, 430, step=10)
    r_cm = c2.slider("Ball radius [cm]", 2.0, 20.0, 11.0, step=0.5)
    Cd = c3.slider("C_D", 0.05, 0.6, 0.25, step=0.01)
    A = np.pi * (r_cm / 100)**2

    with_drag = run_fly(mass_g / 1e3, Cd, A, v0=u, angle_deg=angle, thin_air=False, dt=0.001)
    no_drag = run_fly(mass_g / 1e3, Cd, A, v0=u, angle_deg=angle, drag=False, dt=0.001)

    k1, k2, k3 = st.columns(3)
    k1.metric("Range without air", f"{range_no_drag(u, angle, 9.81):.1f} m")
    k2.metric("Range with air", f"{with_drag.info['range']:.1f} m")
    k3.metric("Lost to drag", f"{100 * (1 - with_drag.info['range'] / no_drag.info['range']):.0f}%")

    fig, ax = figure((8, 3.8))
    ax.plot(no_drag["x"], no_drag["h"], "--", lw=2, c="r",
            label=rf"No air resistance: $R$ = {no_drag.info['range']:.1f} m")
    ax.plot(with_drag["x"], with_drag["h"], lw=2, c="b",
            label=rf"$m = {mass_g}$ g, $C_D = {Cd:.2f}$, $A = {A:.3f}$ m$^2$: "
                  rf"$R$ = {with_drag.info['range']:.1f} m")
    ax.set_ylim(0, None)
    ax.set_xlabel(r"Horizontal distance, $s_x$ [m]", size=FONT)
    ax.set_ylabel(r"Height, $s_y$ [m]", size=FONT)
    ax.legend()
    plt.tight_layout()
    show(fig)
    st.caption("Drag doesn't just shorten the flight: the way down is steeper than the way up. "
               "Try a ping-pong ball (2.7 g, 2 cm) or a shot put (4000 g, 5 cm).")

# ---------------------------------------------------------------- Mars
with tab3:
    st.markdown("Mars's air is about 60 times thinner than Earth's. Enough to heat a capsule, "
                "not enough to slow it down gently.")
    c1, c2, c3 = st.columns(3)
    v_entry = c1.slider("Entry speed [km/s]", 3.0, 7.5, 5.8, step=0.1)
    gamma = c1.slider("Entry angle below horizontal [°]", 5, 30, 12)
    m = c2.slider("Capsule mass [kg]", 500, 5000, 3300, step=100)
    d_shield = c2.slider("Heat shield diameter [m]", 2.0, 6.0, 4.5, step=0.1)
    d_chute = c3.slider("Parachute diameter [m]", 5.0, 40.0, 21.5, step=0.5)
    h_open = c3.slider("Open parachute at height [km]", 2.0, 20.0, 8.0, step=0.5)
    compare = st.checkbox("Compare: same capsule arriving at Earth", value=False)

    def entry(planet):
        return run_fly(m, 1.7, np.pi * (d_shield / 2)**2, v0=v_entry * 1e3, angle_deg=-gamma,
                       h0=125e3, planet=planet,
                       chute=dict(Cd=0.6, A=np.pi * (d_chute / 2)**2,
                                  at_height=h_open * 1e3, inflate=2.0))

    mars = entry("Mars")
    i = mars.info
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Peak deceleration", f"{i['peak_decel']:.0f} g")
    k2.metric("Speed when the chute opens",
              f"{i.get('speed_at_open', float('nan')):.0f} m/s" if i["t_open"] else "never opened")
    k3.metric("Touchdown speed", f"{i['landing_speed']:.0f} m/s")
    k4.metric("Entry to touchdown", fmt_time(i["flight_time"]))

    runs = [("Mars", mars, "r")] + ([("Earth", entry("Earth"), "b")] if compare else [])
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    styled(axes, font=WFONT)
    for name, r, col in runs:
        axes[0].plot(r["speed"] / 1e3, r["h"] / 1e3, lw=2, c=col, label=name)
        axes[1].plot(r["t"], r["decel"], lw=2, c=col, label=name)
    axes[0].axhline(h_open, ls="dotted", c="k", lw=1.5)
    axes[0].text(0.03, h_open, " parachute opens", transform=axes[0].get_yaxis_transform(),
                 va="bottom", size=0.8 * WFONT)
    axes[0].invert_xaxis()           # fast on the left, so the descent reads left to right
    axes[0].set_xlabel(r"Speed, $v$ [km s$^{-1}$] (slowing down $\rightarrow$)", size=WFONT)
    axes[0].set_ylabel(r"Height, $h$ [km]", size=WFONT)
    axes[1].set_xlabel(r"Time since entry, $t$ [s]", size=WFONT)
    axes[1].set_ylabel(r"Deceleration [$g_{\rm Earth}$]", size=WFONT)
    for ax in axes:
        ax.legend(fontsize=WLEGEND)
    plt.tight_layout()
    show(fig)
    st.caption("This capsule falls ballistically. Real landers fly with a little lift to stay high "
               "for longer, open the parachute at around 400 m/s, and still need rockets "
               "for the last part of the descent.")

explain("drag", ["Things to try"])
code_panel("""
g, rho = 9.81, 1.225               # gravity [m/s^2], air density [kg/m^3]
dt = 0.01
t, v = 0.0, 0.0
while t < 40:
    drag = 0.5*rho*Cd*A*v**2       # drag force [N], points up
    a = g - drag/m                 # Newton's 2nd law: (weight - drag)/m
    v = v + a*dt
    t = t + dt
""")
