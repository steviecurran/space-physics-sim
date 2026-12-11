import numpy as np
import streamlit as st
from matplotlib.ticker import FixedLocator, NullFormatter

from app_helpers import planet_picker, code_panel, explain, section, setup_page, show
from physics.rocket import Stage, burns, ideal_dv, launch
from plotting.style import FONT, WFONT, WLEGEND, figure, log_ticks, plt, styled

setup_page("Rocket launch")
st.title("Rocket launch")
st.markdown("A rocket gets lighter as it burns fuel, so the same thrust gives a bigger "
            "acceleration as it climbs. Here it flies straight up.")
explain("rocket", ["Background: why it matters", "The physics"])


@st.cache_data
def run_launch(stage_tuples, payload, planet, use_drag, Cd, diameter, coast):
    stages = [Stage(*s) for s in stage_tuples]
    return launch(stages, payload, planet, use_drag, Cd, diameter, coast_time=coast)


# Default first stage = the lesson rocket: m0 = 500 t, burn 2000 kg/s, thrust 7.5 MN
DEFAULTS = [(300.0, 190.0, 2000.0, 3.75), (60.0, 6.0, 250.0, 4.4), (15.0, 1.5, 50.0, 4.4)]

with st.sidebar:
    planet = planet_picker("rocket", with_air=True)
    n_stages = st.radio("Number of stages", [1, 2, 3], horizontal=True)
    stage_tuples = []
    for k in range(n_stages):
        d = DEFAULTS[k]
        with st.expander(f"Stage {k + 1}", expanded=(k == 0)):
            prop = st.number_input("Propellant [t]", 1.0, 3000.0, d[0], key=f"p{k}")
            dry = st.number_input("Empty mass [t]", 0.1, 1000.0, d[1], key=f"d{k}")
            rate = st.number_input("Burn rate [kg/s]", 1.0, 20000.0, d[2], key=f"b{k}")
            u = st.number_input("Exhaust speed [km/s]", 0.5, 5.0, d[3], key=f"u{k}")
            st.caption(f"Thrust {rate * u / 1e3:.2f} MN · burns for {prop * 1e3 / rate:.0f} s")
            stage_tuples.append((prop * 1e3, dry * 1e3, rate, u * 1e3))
    payload = st.number_input("Payload [t]", 0.0, 500.0, 10.0) * 1e3
    use_drag = st.checkbox("Air drag (air thins with height)", value=True,
                           disabled=planet.rho0 == 0)
    Cd = st.slider("Drag coefficient, C_D", 0.1, 1.5, 0.5, step=0.05)
    diameter = st.slider("Diameter [m]", 1.0, 12.0, 6.0, step=0.5)
    coast = st.slider("Coast after burnout [min]", 1, 120, 30) * 60.0

tab1, tab2, tab3 = st.tabs(["Launch", "The rocket equation in n burns", "How much fuel?"])

with tab1:
    run = run_launch(tuple(stage_tuples), payload, planet, use_drag, Cd, diameter, coast)
    info, s = run.info, run.series
    bo = info["burnout"]

    if info["thrust_to_weight"] < 1:
        st.warning(f"Thrust-to-weight ratio at lift-off is {info['thrust_to_weight']:.2f}: "
                   "the rocket can't leave the pad until it has burned enough fuel.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Speed at burnout", f"{bo['v'] / 1e3:.2f} km/s")
    c2.metric("Height at burnout", f"{bo['h'] / 1e3:.0f} km")
    c3.metric("Highest point", "escapes" if np.isinf(info["h_max"]) else f"{info['h_max'] / 1e3:,.0f} km")
    c4.metric("Lift-off thrust/weight", f"{info['thrust_to_weight']:.2f}")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    styled(axes, font=WFONT)
    axes[0].plot(s["t"], s["v"] / 1e3, lw=2, c="r")
    axes[0].set_ylabel(r"Velocity, $v$ [km s$^{-1}$]", size=WFONT)
    axes[1].plot(s["t"], s["h"] / 1e3, lw=2, c="b")
    axes[1].set_ylabel(r"Height, $h$ [km]", size=WFONT)
    for ax in axes:
        ax.set_xlabel(r"Time, $t$ [s]", size=WFONT)
        for j, (t_ev, label) in enumerate(info["events"]):
            ax.axvline(t_ev, ls="dotted", c="k", lw=1.5, label="Stage burnout" if j == 0 else None)
    axes[0].legend(fontsize=WLEGEND, loc="upper right")
    plt.tight_layout()
    show(fig)

    section("Where the delta v went")
    names = ["Ideal (rocket equation)", "Gravity loss", "Drag loss", "Speed at burnout"]
    vals = np.array([info["dv_ideal"], info["grav_loss"], info["drag_loss"], bo["v"]]) / 1e3
    fig, ax = figure((8, 3), font=WFONT)
    ax.barh(names[::-1], vals[::-1], color=["g", "orange", "r", "b"][::-1])
    for y, val in enumerate(vals[::-1]):
        ax.text(val, y, f" {val:.2f}", va="center", size=0.8 * WFONT)
    ax.set_xlabel(r"$\Delta v$ [km s$^{-1}$]", size=WFONT)
    ax.tick_params(axis="y", which="minor", left=False, right=False)
    ax.set_xlim(0, 1.2 * vals.max())
    plt.tight_layout()
    show(fig)
    st.caption("Speed at burnout = ideal − gravity loss − drag loss. Gravity loss is g × burn time, "
               "so burning fast wastes less. Try a higher burn rate, or add stages.")

with tab2:
    st.markdown("Split the fuel into *n* equal burns, each giving dv = u dm/m. "
                "As *n* grows the answer settles on u ln(m₀/m_f).")
    cc1, cc2 = st.columns(2)
    u = cc1.slider("Exhaust speed u [km/s]", 1.0, 5.0, 5.0, step=0.1)
    fuel_pc = cc2.slider("Fuel as % of launch mass", 10, 99, 90)
    m0, mf = 1.0, 1 - fuel_pc / 100
    ns = np.unique(np.logspace(0, 4, 60).astype(int))
    vs = [burns(u, m0, mf, n) for n in ns]
    fig, ax = figure((7, 4))
    ax.plot(ns, vs, lw=2, c="r", label=rf"$u = {u:.1f}$ km s$^{{-1}}$, {fuel_pc}% fuel")
    ax.axhline(ideal_dv(u, m0, mf), ls="dashed", c="k", lw=1.5,
               label=rf"Theoretical, $\Delta v = {ideal_dv(u, m0, mf):.2f}$ km s$^{{-1}}$")
    ax.set_xscale("log")
    log_ticks(ax, "x")
    ax.set_xlabel(r"Number of increments, $n$", size=FONT)
    ax.set_ylabel(r"$\Delta v$ [km s$^{-1}$]", size=FONT)
    ax.legend(loc="lower right")
    plt.tight_layout()
    show(fig)

with tab3:
    v_orbit = st.slider("Delta v needed [km/s]", 1.0, 12.0, 9.4, step=0.1)
    fig, ax = figure((7, 4.5))
    v = np.linspace(0, 12, 200)
    for u_ex, col, name in [(4.4, "b", "Hydrogen/oxygen"), (3.0, "r", "Kerosene/oxygen")]:
        pc_used = 100 * (1 - np.exp(-v / u_ex))
        need = 100 * (1 - np.exp(-v_orbit / u_ex))
        ax.plot(pc_used, v, lw=2, c=col,
                label=rf"{name}, $u = {u_ex:.1f}$ km s$^{{-1}}$: {need:.0f}% fuel")
    ax.axhline(v_orbit, ls="dotted", c="k", lw=1.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Fuel as a fraction of the launch mass [%]", size=FONT)
    ax.set_ylabel(r"Velocity, $\Delta v$ [km s$^{-1}$]", size=FONT)
    ax.legend(loc="upper left", handlelength=1.5)
    ax.tick_params(which="both", top=False)
    def to_ratio(p):
        return 1 / (1 - np.clip(p, 0, 99.99) / 100)

    def to_percent(r):
        return 100 * (1 - 1 / np.clip(r, 1e-6, None))

    secax = ax.secondary_xaxis("top", functions=(to_ratio, to_percent))
    secax.xaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 25]))
    secax.xaxis.set_minor_locator(FixedLocator([1.5, 3, 4, 6, 7, 8, 9, 15, 20]))
    secax.xaxis.set_minor_formatter(NullFormatter())
    secax.tick_params(direction="in", length=6, width=1.5, pad=7, labelsize=FONT, which="major")
    secax.tick_params(direction="in", length=3, width=1.2, which="minor")
    secax.set_xlabel(r"Mass ratio, $m_i/m_f$", labelpad=8, size=FONT)
    plt.tight_layout()
    show(fig)

explain("rocket", ["Things to try"])
code_panel("""
g, dt = 9.81, 0.1
t, v, m = 0.0, 0.0, m0
while t < duration:
    m = m0 - burn*t                # lighter as the fuel burns
    a = thrust/m - g               # Newton's 2nd law
    v = v + a*dt                   # delta v = a delta t
    t = t + dt
""")
