"""Plot styling, taken from the course scripts so the app matches the slides."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import ticker  # noqa: E402

FONT = 14
WFONT = 16                        # wide multi-panel plots, which get shrunk to fit the page
AX_WIDTH = 2
LEGEND = 12.5                     # legend text size
WLEGEND = 14                      # legends on wide plots

plt.rcParams["legend.fontsize"] = LEGEND
plt.rcParams["legend.title_fontsize"] = LEGEND


def style_plot_axes(ax, plot_font=FONT, ax_width=AX_WIDTH, minor=True, grid=False):
    for spine in ax.spines.values():
        spine.set_linewidth(ax_width)

    ax.tick_params(
        axis="both", which="major", direction="in", top=True, right=True,
        pad=7, length=6, width=1.5, labelsize=plot_font,
    )
    ax.tick_params(
        axis="both", which="minor", direction="in", top=True, right=True,
        length=3, width=1.2,
    )
    if minor:
        ax.minorticks_on()
    ax.set_axisbelow(True)
    if grid:
        ax.grid(True, which="both", linestyle="--", alpha=0.30, linewidth=0.8)

    return plot_font


def exp_nice(p_in, whole=True, decimals=2, exp_limits=(-3, 4)):
    if p_in == 0:
        return "$0$" if whole else ""

    low, high = 10**exp_limits[0], 10**exp_limits[1]
    if low <= abs(p_in) < high:
        return rf"${p_in:.{decimals}f}$" if whole else ""

    p_string = f"{p_in:.{decimals}e}"
    mantissa, exp = p_string.split("e")
    exp = int(exp)
    if whole:
        return rf"${mantissa} \times 10^{{{exp}}}$"
    return rf"$\times 10^{{{exp}}}$"


def update_ticks(z, pos):
    """Log-axis labels: 1, 10 and 100 written out, everything else as a power of ten."""
    if z == 0:
        return "0"
    if 1 <= z < 10**3:
        return "%1.0f" % z
    return "$10^{%1.0f}$" % np.log10(z)


def log_ticks(ax, axis="x"):
    """Use update_ticks for the labels on a log axis (call after plotting)."""
    target = ax.xaxis if axis == "x" else ax.yaxis
    target.set_major_formatter(ticker.FuncFormatter(update_ticks))
    lo, hi = ax.get_xlim() if axis == "x" else ax.get_ylim()
    if hi / lo >= 10:             # at least one labelled power of ten: hide the in-between labels
        target.set_minor_formatter(ticker.NullFormatter())


def figure(figsize=(6, 4), grid=True, font=FONT):
    """A styled figure with one set of axes."""
    fig, ax = plt.subplots(figsize=figsize)
    style_plot_axes(ax, plot_font=font, grid=grid)
    return fig, ax


def styled(axes, grid=True, font=FONT):
    for ax in axes:
        style_plot_axes(ax, plot_font=font, grid=grid)
    return axes
