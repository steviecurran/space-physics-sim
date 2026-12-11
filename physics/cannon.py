"""Newton's cannon: fire a ball sideways from a very tall mountain."""
import numpy as np

from .core import Recorder, Run, get_planet, step


def circular_speed(GM, r):
    """Speed for a circular orbit: v^2/r = GM/r^2."""
    return np.sqrt(GM / r)


def escape_speed(GM, r):
    """Speed where kinetic energy equals the energy needed to climb out."""
    return np.sqrt(2 * GM / r)


def orbit_elements(GM, r0, v0, angle_deg):
    """Exact answers from energy and angular momentum (used to label the run)."""
    E = 0.5 * v0**2 - GM / r0                       # energy per kg
    L = r0 * v0 * np.cos(np.radians(angle_deg))     # angular momentum per kg
    e = np.sqrt(max(0.0, 1 + 2 * E * L**2 / GM**2))  # eccentricity
    if E >= 0:
        return dict(E=E, e=e, r_min=None, r_max=np.inf, period=np.inf)
    a = -GM / (2 * E)                               # semi-major axis
    return dict(E=E, e=e, r_min=a * (1 - e), r_max=a * (1 + e),
                period=2 * np.pi * np.sqrt(a**3 / GM))


def fire(v0_kms, angle_deg=0.0, h_km=200.0, planet="Earth", dt=1.0, t_max_h=None):
    """Fire the cannon and follow the ball.

    v0_kms:    launch speed [km/s]
    angle_deg: launch angle above the horizontal
    h_km:      height of the mountain [km]
    t_max_h:   how long to follow it [hours]; None picks a sensible time
    """
    p = get_planet(planet)
    GM = p.GM
    v0 = v0_kms * 1e3
    r0 = p.R + h_km * 1e3
    orbit = orbit_elements(GM, r0, v0, angle_deg)

    if orbit["E"] >= 0:
        outcome = "escapes"
    elif orbit["r_min"] < p.R:
        outcome = "lands"
    else:
        outcome = "orbit"

    if t_max_h is None:
        if outcome == "orbit":
            t_max_h = min(1.02 * orbit["period"] / 3600, 72)
        elif outcome == "escapes":
            t_max_h = 6
        else:
            t_max_h = 72  # stops when it hits the ground anyway
    t_max = t_max_h * 3600

    th = np.radians(angle_deg)
    x, y = 0.0, r0                                   # top of the mountain
    vx, vy = v0 * np.cos(th), v0 * np.sin(th)        # resolve the launch velocity
    t = 0.0
    rec = Recorder()

    def record():
        r = np.hypot(x, y)
        rec.add(t=t, x=x, y=y, r=r, h=r - p.R, a=GM / r**2, speed=np.hypot(vx, vy))

    record()
    while t < t_max:
        r = np.hypot(x, y)                           # distance from the centre
        a = GM / r**2                                # gravity is weaker further out
        ax, ay = -a * x / r, -a * y / r              # always points to the centre
        x, vx = step(x, vx, ax, dt)
        y, vy = step(y, vy, ay, dt)
        t = t + dt
        record()
        if np.hypot(x, y) < p.R:                     # hit the ground
            break

    s = rec.arrays()
    s["ke"] = 0.5 * s["speed"]**2
    s["pe"] = GM * (1 / p.R - 1 / s["r"])            # zero at the surface
    s["heat"] = np.zeros_like(s["t"])
    s["work"] = np.zeros_like(s["t"])

    info = dict(planet=p.name, outcome=outcome, v0=v0, angle=angle_deg, h0=h_km * 1e3,
                v_circ=circular_speed(GM, r0), v_esc=escape_speed(GM, r0), **orbit)
    return Run(s, info)
