"""Shared pieces used by every simulation.

Every lesson uses the same loop:

    work out the acceleration from the forces
    v = v + a*dt        (delta v = a delta t)
    s = s + v*dt        (delta s = v delta t)
    t = t + dt

`step` below is that loop body. Updating v first and then using the *new* v
to move (the Euler-Cromer method) keeps orbits closed, which the plain
Euler method does not.
"""
from dataclasses import dataclass, field

import numpy as np

# Constants
AU = 1.496e11            # Earth-Sun distance [m]
C_LIGHT = 3.0e8          # speed of light [m/s]
L_SUN = 3.83e26          # Sun's luminosity [W]
GM_SUN = 1.327e20        # Sun's G*M [m^3/s^2]
LIGHT_YEAR = 9.461e15    # [m]
DAY = 86400.0            # [s]
G = 6.674e-11            # gravitational constant [N m^2/kg^2]
YEAR = 365.25 * DAY      # [s]


def step(s, v, a, dt):
    """One small step: delta v = a dt, then delta s = v dt (with the new v)."""
    v = v + a * dt
    s = s + v * dt
    return s, v


@dataclass(frozen=True)
class Planet:
    name: str
    g: float          # surface gravity [m/s^2]
    R: float          # radius [m]
    rho0: float       # air density at the surface [kg/m^3]
    H: float          # scale height of the atmosphere [m]
    colour: str       # for drawing the planet

    @property
    def GM(self):
        """g = GM/R^2, so GM = g R^2."""
        return self.g * self.R**2

    def gravity(self, r):
        """Gravity at distance r from the centre: weaker further out."""
        return self.GM / r**2

    @property
    def mass(self):
        return self.GM / G

    @classmethod
    def from_mass(cls, name, mass, R, rho0=0.0, H=1e4, colour="#c9b8a6"):
        """Any body from its mass [kg] and radius [m]: surface gravity g = GM/R^2."""
        return cls(name, G * mass / R**2, R, rho0, H, colour)

    def density(self, h):
        """Air density at height h: thins out exponentially."""
        if self.rho0 == 0:
            return 0.0
        return self.rho0 * np.exp(-max(h, 0.0) / self.H)


PLANETS = {
    "Earth": Planet("Earth", 9.81, 6.37e6, 1.225, 8.5e3, "lightblue"),
    "Moon": Planet("Moon", 1.62, 1.737e6, 0.0, 1.0, "lightgrey"),
    "Mars": Planet("Mars", 3.71, 3.39e6, 0.020, 11.1e3, "#e8a87c"),
}


def get_planet(planet):
    """Accept a name from PLANETS or a Planet (e.g. one made with Planet.from_mass)."""
    return planet if isinstance(planet, Planet) else PLANETS[planet]


class Recorder:
    """Collects values at each step, then hands them back as numpy arrays."""

    def __init__(self):
        self._data = {}

    def add(self, **values):
        for key, value in values.items():
            self._data.setdefault(key, []).append(value)

    def arrays(self):
        return {key: np.array(vals) for key, vals in self._data.items()}


@dataclass
class Run:
    """The result of one simulation.

    series: arrays against time, always including t and the energies per kg
            ke (kinetic), pe (potential, zero at the ground or start),
            heat (work done against drag so far), work (work done by thrust).
    info:   single numbers and labels describing the run.
    """
    series: dict
    info: dict = field(default_factory=dict)

    def __getitem__(self, key):
        return self.series[key]
