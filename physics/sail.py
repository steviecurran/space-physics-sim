"""Solar sails: pushed outwards by sunlight.

A perfect mirror facing the Sun feels a force
    F = 2 x (L / 4 pi r^2 c) x A = L A / (2 pi r^2 c)
so the push falls off as 1/r^2, just like the Sun's gravity.
"""
import numpy as np

from .core import AU, C_LIGHT, GM_SUN, L_SUN, LIGHT_YEAR, YEAR, Recorder, Run, step

VOYAGER_1_SPEED = 17.0e3          # roughly, relative to the Sun [m/s]
ALPHA_CEN = 4.37 * LIGHT_YEAR     # distance to Alpha Centauri [m]


def light_push(m, A, r):
    """Acceleration from sunlight on a perfectly reflecting sail."""
    return L_SUN * A / (2 * np.pi * m * C_LIGHT * r**2)


def top_speed(a0, g0, r0):
    """Speed far from the Sun: v^2 = 2 (a0 - g0) r0, or 0 if gravity wins."""
    return np.sqrt(2 * (a0 - g0) * r0) if a0 > g0 else 0.0


def speed_at(r, a0, g0, r0):
    """Exact speed at distance r, starting from rest at r0 (energy conservation)."""
    return np.sqrt(np.maximum(0.0, 2 * (a0 - g0) * r0 * (1 - r0 / r)))


def sail(m, A, r0_au=1.0, gravity=True, years=5.0, dt=3600.0):
    """Release a sail from rest at r0 and push it straight out from the Sun."""
    r0 = r0_au * AU
    a0 = light_push(m, A, r0)
    g0 = GM_SUN / r0**2 if gravity else 0.0
    r, v, t = r0, 0.0, 0.0
    rec = Recorder()
    rec.add(t=t, r=r, v=v)
    while t < years * YEAR:
        a = light_push(m, A, r) - (GM_SUN / r**2 if gravity else 0.0)   # push - pull
        r, v = step(r, v, a, dt)
        t = t + dt
        rec.add(t=t, r=r, v=v)
        if r < 0.05 * AU:                         # fell into the Sun
            break

    s = rec.arrays()
    s["speed"] = np.abs(s["v"])
    s["ke"] = 0.5 * s["v"]**2
    gm = GM_SUN if gravity else 0.0
    s["pe"] = gm * (1 / r0 - 1 / s["r"])          # zero at the start
    s["work"] = light_push(m, A, r0) * r0**2 * (1 / r0 - 1 / s["r"])   # work by light
    s["heat"] = np.zeros_like(s["t"])

    v_inf = top_speed(a0, g0, r0)
    v_end, r_end, t_end = s["v"][-1], s["r"][-1], s["t"][-1]
    t_alpha = t_end + (ALPHA_CEN - r_end) / v_end if v_end > 0 else np.inf
    info = dict(a0=a0, g0=g0, lightness=a0 / g0 if g0 else np.inf, v_inf=v_inf,
                v_end=v_end, r_end=r_end, t_alpha_years=t_alpha / YEAR,
                voyager_years=ALPHA_CEN / VOYAGER_1_SPEED / YEAR,
                light_years=ALPHA_CEN / LIGHT_YEAR)
    return Run(s, info)
