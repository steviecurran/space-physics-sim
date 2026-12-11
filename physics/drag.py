"""Air resistance: skydivers, footballs and landing on Mars.

One function, `fly`, covers all three. Gravity is taken as constant (a flat
planet), which is fine for anything that stays within ~100 km of the ground.
"""
import numpy as np

from .core import Recorder, Run, get_planet, step


def terminal_velocity(m, Cd, A, rho, g):
    """Speed where drag balances weight: 0.5 rho Cd A v^2 = m g."""
    return np.sqrt(2 * m * g / (rho * Cd * A))


def range_no_drag(u, angle_deg, g):
    """Range of a projectile launched from the ground with no air."""
    return u**2 * np.sin(2 * np.radians(angle_deg)) / g


def fly(m, Cd, A, v0=0.0, angle_deg=0.0, h0=0.0, planet="Earth", thin_air=True,
        drag=True, chute=None, dt=0.01, t_max=1200.0):
    """Follow a body through the air until it reaches the ground.

    m, Cd, A:  mass [kg], drag coefficient and frontal area [m^2]
    v0, angle_deg: starting speed [m/s] and angle above the horizontal
               (negative means heading down)
    h0:        starting height [m]
    thin_air:  air density falls off with height; otherwise use the surface value
    chute:     optional dict(Cd=, A=, at_time= or at_height=, inflate=seconds)
               The parachute opens over `inflate` seconds rather than instantly.
    """
    p = get_planet(planet)
    g = p.g
    th = np.radians(angle_deg)
    x, h = 0.0, h0
    vx, vy = v0 * np.cos(th), v0 * np.sin(th)
    t, heat = 0.0, 0.0
    t_open = None

    rec = Recorder()

    def record(decel, CdA):
        rec.add(t=t, x=x, h=h, vx=vx, vy=vy, speed=np.hypot(vx, vy), heat=heat,
                decel=decel, CdA=CdA)

    record(0.0, Cd * A)
    while t < t_max:
        # Is the parachute open yet?
        CdA = Cd * A
        if chute is not None:
            if t_open is None:
                if ("at_time" in chute and t >= chute["at_time"]) or \
                   ("at_height" in chute and h <= chute["at_height"]):
                    t_open = t
            if t_open is not None:
                frac = min(1.0, (t - t_open) / max(chute.get("inflate", 0.0), 1e-9))
                CdA = Cd * A + frac * (chute["Cd"] * chute["A"] - Cd * A)

        rho = (p.density(h) if thin_air else p.rho0) if drag else 0.0
        v = np.hypot(vx, vy)
        k = 0.5 * rho * CdA * v / m                  # drag/(m v)
        ax = -k * vx                                 # drag opposes the velocity
        ay = -g - k * vy
        heat += k * v * v * dt                       # work against drag, per kg

        x, vx = step(x, vx, ax, dt)
        h, vy = step(h, vy, ay, dt)
        t = t + dt
        record(k * v / 9.81, CdA)                    # drag deceleration in Earth g's
        if h < 0:
            break

    s = rec.arrays()
    s["ke"] = 0.5 * s["speed"]**2
    s["pe"] = g * s["h"]                             # zero at the ground
    s["work"] = np.zeros_like(s["t"])

    info = dict(planet=p.name, g=g, t_open=t_open, landing_speed=s["speed"][-1],
                range=s["x"][-1], peak_decel=s["decel"].max(), flight_time=s["t"][-1])
    if t_open is not None:
        i = np.searchsorted(s["t"], t_open)
        info["speed_at_open"] = s["speed"][i]
        info["height_at_open"] = s["h"][i]
    return Run(s, info)
