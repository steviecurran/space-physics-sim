import numpy as np
import streamlit as st

from app_helpers import code_panel, explain, section, setup_page, show
from physics.cannon import fire
from physics.drag import fly
from physics.energy import budget, unit
from physics.rocket import Stage, launch
from physics.sail import sail
from physics.core import DAY
from plotting.style import FONT, LEGEND, figure, plt

setup_page("Energy budget")
st.title("Energy budget")
st.markdown("Where does the energy go? Everything is per kilogram of the moving body, so a rocket "
            "that drops its empty stages can be compared fairly.")
explain("energy", ["Background: why it matters", "The physics"])

scenario = st.selectbox("Simulation", ["Newton's cannon", "Rocket launch", "Skydiver",
                                       "Football", "Landing on Mars", "Solar sail"])
c1, c2 = st.columns(2)

if scenario == "Newton's cannon":
    v0 = c1.slider("Launch speed [km/s]", 2.0, 12.0, 7.0, step=0.1)
    dt = c2.select_slider("Time step dt [s]", [0.5, 1, 2, 5, 10, 20, 50], value=1)
    run = st.cache_data(fire)(v0, 0.0, 600.0, dt=float(dt))
    t, t_label = run["t"] / 3600, "Time, $t$ [h]"
elif scenario == "Rocket launch":
    rate = c1.slider("Burn rate [kg/s]", 1500, 6000, 2000, step=100)
    use_drag = c2.checkbox("Air drag", value=True)
    dt = c2.select_slider("Time step dt [s]", [0.01, 0.05, 0.1, 0.5, 1.0], value=0.1)
    run = st.cache_data(launch)([Stage(3e5, 1.9e5, rate, 3750.0)], 1e4, "Earth", use_drag,
                                dt=dt, coast_time=600.0)
    t, t_label = run["t"], "Time, $t$ [s]"
elif scenario == "Skydiver":
    t_open = c1.slider("Open the parachute after [s]", 5, 60, 40)
    dt = c2.select_slider("Time step dt [s]", [0.001, 0.01, 0.05, 0.1], value=0.01)
    run = st.cache_data(fly)(80, 0.7, 0.7, h0=4000, thin_air=False, dt=dt,
                             chute=dict(Cd=1.5, A=25, at_time=t_open, inflate=3.0))
    t, t_label = run["t"], "Time, $t$ [s]"
elif scenario == "Football":
    u = c1.slider("Kick speed [m/s]", 5.0, 40.0, 25.0, step=0.5)
    dt = c2.select_slider("Time step dt [s]", [0.0001, 0.001, 0.01, 0.05], value=0.001)
    run = st.cache_data(fly)(0.43, 0.25, np.pi * 0.11**2, v0=u, angle_deg=40, thin_air=False, dt=dt)
    t, t_label = run["t"], "Time, $t$ [s]"
elif scenario == "Landing on Mars":
    gamma = c1.slider("Entry angle below horizontal [°]", 5, 30, 12)
    dt = c2.select_slider("Time step dt [s]", [0.001, 0.01, 0.05], value=0.01)
    run = st.cache_data(fly)(3300, 1.7, np.pi * 2.25**2, v0=5800, angle_deg=-gamma, h0=125e3,
                             planet="Mars", dt=dt,
                             chute=dict(Cd=0.6, A=np.pi * 10.75**2, at_height=8e3, inflate=2.0))
    t, t_label = run["t"], "Time, $t$ [s]"
else:
    m = c1.slider("Sail mass [kg]", 1, 200, 10)
    dt = c2.select_slider("Time step dt [h]", [0.25, 1, 6, 24], value=1)
    run = st.cache_data(sail)(m, 1e6, years=2.0, dt=dt * 3600.0)
    t, t_label = run["t"] / DAY, "Time, $t$ [days]"

EFONT = FONT + 1           # a little larger: this plot sits beside the explanation
b = budget(run)
factor, name = unit(np.concatenate([b["total"], b["supplied"]]))
pe = np.maximum(b["pe"], 0.0)          # zero at the ground (ignore the last step dipping below it)
has_work = bool(np.any(b["work"] != 0))


def fmt(x):
    """A single energy per kg, in whichever unit suits it."""
    f, u = unit(np.array([x]))
    return f"{x / f:.3g} {u}/kg"


def pct(part, whole):
    return f"{100 * part / whole:.0f}%" if whole else "0%"


ke0, pe0, start = b["ke"][0], pe[0], b["total"][0]
ke1, pe1, heat1 = b["ke"][-1], pe[-1], b["heat"][-1]
work1, supplied1 = b["work"][-1], b["supplied"][-1]
TNT = 4.2e6   # J per kg of TNT

def rocket_story():
    i = int(np.searchsorted(b["t"], run.info["burnout"]["t"]))
    ke_b, pe_b, heat_b, sup_b = b["ke"][i], pe[i], b["heat"][i], b["supplied"][i]
    text = f"""
While the engines burn (the first {b["t"][i]:.0f} s), they do work on the rocket, so the dashed
line climbs to **{fmt(sup_b)}**. At burnout, **{pct(ke_b, sup_b)}** of that is in speed (blue),
**{pct(pe_b, sup_b)}** is in height (green), and only **{pct(heat_b, sup_b)}** has gone into
heat from pushing through the air (orange).

Then the engines stop and the dashed line goes flat. The rocket coasts upwards, slowing down
as kinetic energy turns into potential energy.
"""
    if run["h"][-1] <= 0:
        text += f"""
It isn't fast enough to stay up, so it falls back. On the way down, potential energy turns
back into speed, and then the thick lower air turns that speed into heat. By the time it
reaches the ground, **{pct(heat1, supplied1)}** of all the energy the engines supplied has
become heat. Try a faster burn rate on the Rocket launch page to see what it takes to escape.
"""
    else:
        text += f"""
By the end of the run, **{pct(heat1, supplied1)}** of the energy has gone into heat.
"""
    return text + """
Everything is per kilogram of *what's left* of the rocket, so throwing away burnt fuel doesn't
look like losing energy.
"""


STORIES = {
    "Newton's cannon": lambda: f"""
The ball starts with **{fmt(ke0)}** of kinetic energy and **{fmt(pe0)}** of potential energy
(it starts on a 600 km mountain). There's no air, so nothing turns into heat: the top of the
stack stays flat at **{fmt(start)}**.

As the ball climbs, it slows down, so kinetic energy (blue) turns into potential energy (green).
As it falls, the reverse happens. The total never changes, which is exactly why an orbit
can go on forever. {"This ball doesn't have enough energy to stay up, so it hits the ground with all its potential energy turned into speed." if run.info["outcome"] == "lands" else ""}
""",
    "Rocket launch": lambda: rocket_story(),
    "Skydiver": lambda: f"""
The skydiver starts with **{fmt(start)}** of potential energy and no speed.

- **First ~10 seconds:** height turns into speed. Green shrinks, blue grows.
- **At terminal velocity:** the speed stops changing, so the blue band stops growing. From
  now on, every joule of height lost goes straight into heating the air (orange).
- **Parachute opens:** the speed drops sharply. Most of the kinetic energy turns into heat
  in a few seconds.

At landing, **{pct(heat1, start)}** of the starting energy has become heat. Only
**{fmt(ke1)}** is left as kinetic energy.
""",
    "Football": lambda: f"""
The ball starts with **{fmt(start)}**, all of it kinetic energy from the kick.

On the way up, kinetic energy turns into potential energy (green). On the way down it turns
back. Without air, the ball would land as fast as it was kicked. But drag takes a share the
whole time (orange), and that share never comes back.

The ball lands with **{fmt(ke1)}** of kinetic energy. **{pct(heat1, start)}** of the kick has
gone into heat.
""",
    "Landing on Mars": lambda: f"""
The capsule arrives with **{fmt(ke0)}** of kinetic energy, plus **{fmt(pe0)}** of potential
energy from its height.

High up, the air is so thin that almost nothing happens. Then, as the capsule reaches thicker
air, the orange band swallows the blue: in about a minute, nearly all its speed turns into
heat. That's the heat the heat shield has to survive.

By landing, **{pct(heat1, start)}** of the energy has become heat: about **{heat1 / TNT:.1f}
times** the energy in the same mass of TNT.
""",
    "Solar sail": lambda: f"""
Sunlight does work on the sail, so the dashed line rises. There's no air in space, so nothing
turns into heat.

Almost all the energy goes into speed (blue). A small part (green) is spent climbing away
from the Sun's gravity. The dashed line rises steeply at first, then levels off: the push
from sunlight falls off as $1/r^2$, so the sail gets most of its energy in the first few
months, while it's still close to the Sun.

After this run, the sail has **{fmt(ke1)}** of kinetic energy.
""",
}

view = st.radio("Show as", ["Stacked layers", "Separate lines"], horizontal=True)
plot_col, text_col = st.columns([1.5, 1], gap="large")

with plot_col:
    fig, ax = figure((7, 4.2), font=EFONT)
    layers = [(b["ke"], "Kinetic", "#4c72b0"), (pe, "Potential", "#55a868"),
              (b["heat"], "Heat (drag)", "#dd8452")]
    if view == "Stacked layers":
        ax.stackplot(t, *[y / factor for y, _, _ in layers], labels=[n for _, n, _ in layers],
                     colors=[c for _, _, c in layers], alpha=0.85)
    else:
        for y, n, c in layers:
            ax.plot(t, y / factor, lw=2.5, c=c, label=n)
    if has_work:
        ax.plot(t, b["supplied"] / factor, "k--", lw=2,
                label="Energy supplied (start + engines/light)")
    else:
        ax.plot(t, b["total"] / factor, "k--", lw=1.5, label="Total")
    ax.set_xlabel(t_label, size=EFONT)
    ax.set_ylabel(f"Energy per kg [{name} kg$^{{-1}}$]", size=EFONT)
    ax.set_xlim(t[0], t[-1])
    ax.set_ylim(0, None)
    ax.legend(loc="best", fontsize=LEGEND + 0.5)
    plt.tight_layout()
    show(fig)

    rows = [("Kinetic", ke0, ke1), ("Potential", pe0, pe1), ("Heat from drag", 0.0, heat1)]
    if has_work:
        rows.append(("Work done by engines / light", 0.0, work1))
    table = "| | At the start | At the end |\n|---|---|---|\n"
    table += "".join(f"| {r} | {a / factor:.3g} | {z / factor:.3g} |\n" for r, a, z in rows)
    table += f"\n*All in {name} per kg.*"
    st.markdown(table)

with text_col:
    with st.container(border=True):
        section("How to read this plot")
        st.markdown(f"""
- Each coloured {"band" if view == "Stacked layers" else "line"} is one kind of energy,
  per kilogram of the moving body:
  **blue** = kinetic (movement), **green** = potential (height),
  **orange** = heat (energy taken by drag, which never comes back).
{"- The bands sit on top of each other, so the **top of the stack** is the total energy." if view == "Stacked layers" else "- Watch one line fall while another rises: that's energy changing form."}
- The **dashed line** is the energy available: the starting energy, plus anything added by
  engines or sunlight. With nothing adding energy, it's flat.
- If the physics is right, the total always sits on the dashed line. Energy changes form,
  but none appears or disappears.
""")
    section(f"What's happening: {scenario.lower()}")
    st.markdown(STORIES[scenario]())

k1, k2 = st.columns(2)
k1.metric("Energy drift (numerical error)", f"{100 * b['drift']:.3f}%")
k2.metric("Final heat from drag", fmt(b["heat"][-1]))
st.caption("Any gap between the total and the dashed line is error from taking finite steps. "
           "Make dt bigger and watch it grow.")

explain("energy", ["Things to try"])
code_panel("""
ke = 0.5*v**2                  # kinetic energy per kg
pe = g*h                       # potential energy per kg (near the ground)
heat = heat + drag/m * v*dt    # work done against drag per kg
total = ke + pe + heat         # stays the same, step after step
""")
