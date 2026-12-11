import streamlit as st

from app_helpers import image, section, setup_page
from plotting.home_figures import newton_picture, previews

setup_page("Space physics simulator")

newton_png = st.cache_data(newton_picture)
preview_pngs = st.cache_data(previews)

PAGES = [
    ("cannon", "pages/1_Newtons_Cannon.py", "Newton's cannon",
     "Fire a cannonball from a mountain on Earth, the Moon or Mars. Does it land, orbit or escape?"),
    ("rocket", "pages/2_Rocket_Launch.py", "Rocket launch",
     "Set thrust, burn rate and stages, switch on air drag, and see where the delta v goes."),
    ("drag", "pages/3_Air_Drag.py", "Air drag",
     "A skydiver with a parachute, a kicked football, and landing a capsule on Mars."),
    ("energy", "pages/4_Energy_Budget.py", "Energy budget",
     "Kinetic energy, potential energy and drag heating, added up for every simulation."),
    ("sail", "pages/5_Solar_Sail.py", "Solar sail",
     "Push a sail with sunlight and race Voyager 1 to Alpha Centauri."),
]

st.title("Space physics simulator")

intro, picture = st.columns([1.1, 1], gap="large")
with intro:
    st.markdown(
        """
<p style='font-size: 19px; line-height: 1.6;'>
How do you get into orbit, and why does it take a rocket that's mostly fuel?
Why can't a parachute land a rover on Mars? How fast could sunlight push a sail?
</p>
<p style='font-size: 17px; line-height: 1.6;'>
Every page here answers questions like these with a simulation you can steer.
Move the sliders and watch what happens. Each page also explains the background
and the physics, with ideas to try.
</p>
""",
        unsafe_allow_html=True,
    )
    section("One loop runs everything")
    st.markdown("Work out the forces, take a small step in time, repeat:")
    st.code(
        """
while t < t_max:
    a = force / m          # Newton's 2nd law
    v = v + a*dt           # delta v = a delta t
    s = s + v*dt           # delta s = v delta t
    t = t + dt
""".strip("\n"),
        language="python",
    )
    st.markdown(
        "Only the force changes from page to page: gravity that weakens with distance, "
        "thrust from a rocket that gets lighter, drag from air that thins with height, "
        "or the push of sunlight."
    )

with picture:
    image(newton_png(), caption="Newton's cannon, simulated: the same mountain, five launch speeds.")

section("Simulations")
thumbs = preview_pngs()
cards = st.columns(len(PAGES))
for col, (key, path, label, blurb) in zip(cards, PAGES):
    with col:
        with st.container(border=True):
            image(thumbs[key])
            st.page_link(path, label=f"**{label}** →")
            st.caption(blurb)

with st.expander("About this app"):
    st.markdown(
        """
The simulations were written for a space physics course. The physics lives in the `physics/`
folder as plain Python, separate from the app, and is checked by tests against the exact
answers from the lessons: circular and escape speeds, terminal velocity, the rocket equation
and the solar sail's top speed. Each page has a **Show the code** panel with the loop it uses.
"""
    )
