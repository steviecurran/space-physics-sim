"""Check the simulations against the exact answers from the lessons."""
import numpy as np
import pytest

from physics import cannon, drag, energy, rocket, sail
from physics.core import AU, PLANETS, step


def test_step_is_euler_cromer():
    # v is updated first, then the new v moves the body
    s, v = step(0.0, 1.0, 2.0, 0.5)
    assert v == pytest.approx(2.0)
    assert s == pytest.approx(1.0)


# ---------------------------------------------------------------- Newton's cannon
@pytest.mark.parametrize("planet", ["Earth", "Moon", "Mars"])
def test_circular_orbit_stays_circular(planet):
    p = PLANETS[planet]
    h = 600.0
    v_circ = np.sqrt(p.GM / (p.R + h * 1e3))          # sqrt(g R^2 / r)
    run = cannon.fire(v_circ / 1e3, 0.0, h, planet)
    assert run.info["outcome"] == "orbit"
    r = run["r"]
    assert (r.max() - r.min()) / r.mean() < 0.002
    # one full orbit takes 2 pi r / v
    assert run.info["period"] == pytest.approx(2 * np.pi * (p.R + h * 1e3) / v_circ, rel=1e-6)


def test_escape_speed_splits_orbit_from_escape():
    p = PLANETS["Earth"]
    v_esc = np.sqrt(2 * p.GM / (p.R + 600e3)) / 1e3
    assert cannon.fire(0.99 * v_esc, 0, 600).info["outcome"] == "orbit"
    assert cannon.fire(1.01 * v_esc, 0, 600).info["outcome"] == "escapes"


def test_slow_cannonball_lands():
    run = cannon.fire(4.0, 0, 600)
    assert run.info["outcome"] == "lands"
    assert run["h"][-1] < 0


def test_cannon_energy_conserved():
    assert energy.budget(cannon.fire(9.0, 0, 600))["drift"] < 1e-3


# ---------------------------------------------------------------- rockets
def test_many_small_burns_give_rocket_equation():
    u, m0, mf = 5.0, 1.0, 0.1
    assert rocket.burns(u, m0, mf, 1) == pytest.approx(u * (m0 - mf) / m0)
    assert rocket.burns(u, m0, mf, 100_000) == pytest.approx(u * np.log(m0 / mf), rel=1e-4)


def test_rocket_in_empty_space_matches_tsiolkovsky():
    stage = rocket.Stage(propellant=9e3, dry=500.0, burn_rate=100.0, u=3000.0)
    run = rocket.launch([stage], payload=500.0, planet="Moon", drag=False, dt=0.01)
    # On the Moon gravity is weak but not zero: speed = ideal - gravity loss
    bo = run.info["burnout"]["v"]
    assert run.info["dv_ideal"] == pytest.approx(3000 * np.log(10e3 / 1e3))
    assert bo == pytest.approx(run.info["dv_ideal"] - run.info["grav_loss"], rel=2e-3)


def test_delta_v_losses_add_up():
    stage = rocket.Stage(3e5, 1.9e5, 2000.0, 3750.0)      # the lesson rocket
    run = rocket.launch([stage], 1e4, drag=True, dt=0.01)
    i = run.info
    assert i["burnout"]["v"] == pytest.approx(i["dv_ideal"] - i["grav_loss"] - i["drag_loss"], rel=2e-3)
    assert i["drag_loss"] > 0


def test_staging_beats_one_big_stage():
    one = [rocket.Stage(4e5, 4e4, 2000.0, 3500.0)]
    two = [rocket.Stage(3e5, 3e4, 2000.0, 3500.0), rocket.Stage(1e5, 1e4, 500.0, 3500.0)]
    assert rocket.staged_ideal_dv(two, 5e3) > rocket.staged_ideal_dv(one, 5e3)


def test_rocket_energy_budget():
    run = rocket.launch([rocket.Stage(3e5, 1.9e5, 2000.0, 3750.0)], 1e4, dt=0.01)
    assert energy.budget(run)["drift"] < 2e-3


# ---------------------------------------------------------------- drag
def test_skydiver_reaches_terminal_velocity():
    m, Cd, A = 80.0, 0.7, 0.7
    run = drag.fly(m, Cd, A, h0=4000, thin_air=False, t_max=40)
    v_t = drag.terminal_velocity(m, Cd, A, 1.225, 9.81)
    assert run["speed"][-1] == pytest.approx(v_t, rel=1e-3)


def test_parachute_slows_to_new_terminal_velocity():
    chute = dict(Cd=1.5, A=25.0, at_time=40.0, inflate=3.0)
    run = drag.fly(80.0, 0.7, 0.7, h0=4000, thin_air=False, chute=chute)
    assert run.info["landing_speed"] == pytest.approx(
        drag.terminal_velocity(80.0, 1.5, 25.0, 1.225, 9.81), rel=1e-3)


def test_football_without_drag_matches_range_formula():
    run = drag.fly(0.43, 0.25, 0.038, v0=25, angle_deg=40, drag=False, dt=1e-4)
    assert run.info["range"] == pytest.approx(drag.range_no_drag(25, 40, 9.81), rel=1e-3)


def test_drag_shortens_the_kick():
    with_air = drag.fly(0.43, 0.25, 0.038, v0=25, angle_deg=40, thin_air=False, dt=1e-3)
    assert with_air.info["range"] < 0.8 * drag.range_no_drag(25, 40, 9.81)


def test_drag_energy_budget():
    run = drag.fly(3300, 1.7, 15.9, v0=5800, angle_deg=-12, h0=125e3, planet="Mars",
                   chute=dict(Cd=0.6, A=363, at_height=8e3, inflate=2.0))
    assert energy.budget(run)["drift"] < 1e-3


# ---------------------------------------------------------------- solar sail
def test_sail_top_speed():
    run = sail.sail(10.0, 1e6, gravity=False, years=5)
    a0 = sail.light_push(10.0, 1e6, AU)
    assert run.info["v_inf"] == pytest.approx(np.sqrt(2 * a0 * AU))
    # after 5 years it's within 1% of the top speed sqrt(2 a0 r0)
    assert run.info["v_end"] == pytest.approx(run.info["v_inf"], rel=1e-2)


def test_sail_speed_matches_energy_at_every_distance():
    run = sail.sail(10.0, 1e6, gravity=True, years=1)
    exact = sail.speed_at(run["r"], run.info["a0"], run.info["g0"], AU)
    assert np.allclose(run["v"][100:], exact[100:], rtol=5e-3)


def test_heavy_sail_falls_into_the_sun():
    run = sail.sail(1000.0, 2500.0, gravity=True, years=1)
    assert run.info["v_inf"] == 0
    assert run.info["v_end"] < 0
