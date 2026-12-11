# Space physics simulator

Interactive simulations for a space physics course, built with Streamlit.
Fire Newton's cannon, launch a staged rocket through the atmosphere, open a parachute
on Mars, follow the energy, and race a solar sail to Alpha Centauri.

<img src="docs/img/home_picture.png" width="420" alt="Newton's cannon, simulated">

**[▶ Try the streamlit app - https://space-physics-sim.streamlit.app](https://space-physics-sim.streamlit.app)** 

## Pages

| Page | What you can try |
|---|---|
| **Newton's cannon** | Launch speed, angle and mountain height on Earth, the Moon, Mars or any body you define by its mass and radius. The result is labelled *lands*, *orbit* or *escapes*, with altitude, gravity and speed against time. |
| **Rocket launch** | Any planet or moon (including your own), up to three stages (propellant, empty mass, burn rate, exhaust speed), air drag in an atmosphere that thins with height, and a breakdown of the delta v into gravity loss and drag loss. Also: the rocket equation built from *n* small burns, and how much of a rocket must be fuel. |
| **Air drag** | A skydiver whose parachute opens after a set time, a football kicked with and without air, and a capsule entering Mars's atmosphere (with an Earth comparison). |
| **Energy budget** | Kinetic energy, potential energy and drag heating for any simulation, as stacked layers or separate lines, with a guide to reading the plot, a walkthrough of what's happening, and a time-step slider to show the numerical error. |
| **Solar sail** | Sail mass, size and release distance, with and without the Sun's gravity, and a race against Voyager 1 to Alpha Centauri. |

| | |
|---|---|
| ![Newton's cannon](docs/img/cannon.png) | ![Delta v budget](docs/img/rocket_dv.png) |
| ![Race to Alpha Centauri](docs/img/sail_race.png) | ![Energy budget](docs/img/energy.png) |
| ![Landing on Mars](docs/img/mars.png) | |

## One loop runs everything

Every simulation takes the same small step, the one used in the lessons:

```python
v = v + a*dt     # delta v = a delta t
s = s + v*dt     # delta s = v delta t, using the new v
```

Updating `v` first (the Euler–Cromer method) keeps orbits closed. Only the force
changes from page to page. Each page has a **Show the code** panel with the student
version of its loop, and dropdowns explaining the background, the physics and things to try.

## Layout

```
Home.py               Streamlit entry page
pages/                one page per topic
content/              the text for each page's dropdowns (Markdown, easy to edit)
physics/              the physics: plain Python + NumPy, no Streamlit
    core.py           the shared step, constants, planets
    cannon.py         Newton's cannon and orbit elements
    rocket.py         staged launch, rocket equation, delta v losses
    drag.py           skydiver, football, Mars entry
    energy.py         energy bookkeeping for any run
    sail.py           solar sail
plotting/style.py     the course's plot style
plotting/home_figures.py   the Home page picture and preview plots
tests/                checks against exact answers
```

## Run it locally

```bash
pip install -r requirements.txt
streamlit run Home.py
```

## Tests

```bash
pip install pytest
pytest
```

The tests compare the simulations with the exact results from the lessons:
circular speed √(gR²/r), escape speed √(2gR²/r), terminal velocity √(2mg/ρC_DA),
the rocket equation u ln(m₀/m_f), the range u² sin 2θ/g, and the sail's top speed √(2a₀r₀).
They also check that energy is conserved in every simulation.


## Deploy your own copy

Fork this repository, then on [Streamlit Community Cloud](https://streamlit.io/cloud)
create a new app from your fork with `Home.py` as the main file.


## Further reading

The solar sail page uses the same physics as S. J. Curran,
["'Oumuamua as a light sail: Evidence against artificial origin"](https://doi.org/10.1051/0004-6361/202141283),
*Astronomy & Astrophysics* **649**, L17 (2021).

## Simplifications

- Rockets fly straight up; real launches turn over to build horizontal speed.
- Drag uses a constant drag coefficient and an exponential atmosphere.
- The Mars capsule falls without lift. Real landers use lift to stay high for longer.
- The solar sail starts at rest and is a perfect mirror facing the Sun.
