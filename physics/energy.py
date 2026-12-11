"""Energy bookkeeping for any run, per kilogram of the moving body.

    kinetic + potential + heat (drag) = starting energy + work by the engines/light

Each simulation records ke, pe, heat and work as it goes. `budget` adds them
up and reports how far the numbers drift: with the small-step method the
drift is a numerical error that shrinks as dt shrinks.
"""
import numpy as np


def budget(run):
    s = run.series
    total = s["ke"] + s["pe"] + s["heat"]
    supplied = total[0] + s["work"]
    scale = max(np.abs(total).max(), np.abs(supplied).max(), 1e-30)
    drift = np.abs(total - supplied).max() / scale
    return dict(t=s["t"], ke=s["ke"], pe=s["pe"], heat=s["heat"], work=s["work"],
                total=total, supplied=supplied, drift=drift)


def unit(values):
    """Pick J, kJ, MJ or GJ per kg so the numbers stay readable."""
    peak = np.abs(values).max()
    for factor, name in ((1e9, "GJ"), (1e6, "MJ"), (1e3, "kJ")):
        if peak >= factor:
            return factor, name
    return 1.0, "J"
