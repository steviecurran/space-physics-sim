"""Rockets: a vehicle that gets lighter as it climbs."""
from dataclasses import dataclass

import numpy as np

from .core import Recorder, Run, get_planet, step


@dataclass
class Stage:
    propellant: float   # fuel + oxidiser [kg]
    dry: float          # empty tanks and engines, dropped at burnout [kg]
    burn_rate: float    # [kg/s]
    u: float            # exhaust speed [m/s]

    @property
    def thrust(self):
        return self.burn_rate * self.u

    @property
    def burn_time(self):
        return self.propellant / self.burn_rate


def burns(u, m0, mf, n):
    """The rocket equation built up from n small burns: dv = u dm / m."""
    dm = (m0 - mf) / n
    m, v = m0, 0.0
    for _ in range(n):
        v = v + u * dm / m
        m = m - dm
    return v


def ideal_dv(u, m0, mf):
    """Tsiolkovsky: the limit of `burns` as n goes to infinity."""
    return u * np.log(m0 / mf)


def staged_ideal_dv(stages, payload):
    """Add up u ln(m0/mf) for each stage, dropping the empty stage each time."""
    total = 0.0
    above = payload + sum(s.propellant + s.dry for s in stages)
    for s in stages:
        m0 = above
        mf = above - s.propellant
        total += ideal_dv(s.u, m0, mf)
        above = mf - s.dry
    return total


def launch(stages, payload, planet="Earth", drag=True, Cd=0.5, diameter=6.0,
           dt=0.1, coast_time=1800.0):
    """Launch straight up, burning each stage in turn, then coast.

    Keeps a running count of where the delta v goes:
        gravity loss = sum of g dt while the engines burn
        drag loss    = sum of (drag/m) dt while the engines burn
    so that  speed at burnout = ideal delta v - gravity loss - drag loss.
    """
    p = get_planet(planet)
    A = np.pi * (diameter / 2)**2
    m = payload + sum(s.propellant + s.dry for s in stages)
    i, fuel = 0, stages[0].propellant
    t, h, v = 0.0, 0.0, 0.0
    grav_loss = drag_loss = heat = work = 0.0
    events, burnout = [], None

    rec = Recorder()

    def record():
        rec.add(t=t, h=h, v=v, m=m, heat=heat, work=work,
                grav_loss=grav_loss, drag_loss=drag_loss)

    record()
    t_end = sum(s.burn_time for s in stages) + coast_time
    while t < t_end:
        burning = i < len(stages)
        r = p.R + h
        g = p.GM / r**2                                    # gravity is weaker further out
        thrust = stages[i].thrust if burning else 0.0
        rho = p.density(h) if drag else 0.0
        D = 0.5 * rho * Cd * A * v * abs(v)                # drag opposes the motion
        a = (thrust - D) / m - g                           # Newton's 2nd law, mass m right now
        if h <= 0 and v <= 0 and a < 0:                    # still sitting on the pad
            a, v = 0.0, 0.0

        if burning:
            grav_loss += g * dt if (h > 0 or a > 0) else 0.0
            drag_loss += D / m * dt
        heat += D / m * v * dt                        # work against drag, per kg
        work += thrust / m * v * dt                   # work by the engines, per kg

        h, v = step(h, v, a, dt)
        t = t + dt

        if burning:
            dm = stages[i].burn_rate * dt
            fuel -= dm
            m -= dm
            if fuel <= 0:                                  # stage empty: drop it
                m += -fuel                                 # undo any overshoot
                m -= stages[i].dry
                events.append((t, f"Stage {i + 1} burnout"))
                i += 1
                if i < len(stages):
                    fuel = stages[i].propellant
                else:
                    burnout = dict(t=t, h=h, v=v)
        record()
        if t > 1 and h < 0:                                # fell back down
            break

    s = rec.arrays()
    s["ke"] = 0.5 * s["v"]**2
    s["pe"] = p.GM * (1 / p.R - 1 / (p.R + s["h"]))
    s["speed"] = np.abs(s["v"])

    if burnout is None:  # coast_time too short to finish burning; use the last point
        burnout = dict(t=t, h=h, v=v)
    r_bo = p.R + burnout["h"]
    E = 0.5 * burnout["v"]**2 - p.GM / r_bo
    if E >= 0:
        outcome, h_max = "escapes", np.inf
    else:
        h_max = 1 / (1 / r_bo - burnout["v"]**2 / (2 * p.GM)) - p.R if burnout["v"] > 0 else burnout["h"]
        h_max = max(h_max, s["h"].max())
        outcome = "falls back"

    info = dict(planet=p.name, outcome=outcome, events=events, burnout=burnout,
                dv_ideal=staged_ideal_dv(stages, payload), grav_loss=grav_loss,
                drag_loss=drag_loss, h_max=h_max,
                thrust_to_weight=stages[0].thrust / ((payload + sum(x.propellant + x.dry for x in stages)) * p.g))
    return Run(s, info)
