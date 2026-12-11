"""Small helpers shared by the Streamlit pages."""
import io
import struct
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

from physics.core import PLANETS, Planet

SCREEN_DPI = 100
CONTENT_DIR = Path(__file__).resolve().parent / "content"

# Tone down Streamlit's large metric values so the label and value sit together.
CSS = """
<style>
[data-testid="stMetricLabel"] { font-size: 17px; font-weight: 600; }
[data-testid="stMetricValue"] { font-size: 26px; font-weight: 500; }
[data-testid="stExpander"] summary p { font-size: 17px; font-weight: 600; }
</style>
"""


def setup_page(title):
    """Page config and shared styling. Call first on every page."""
    st.set_page_config(page_title=title, layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)


def section(text):
    """A section heading, a step down from st.subheader."""
    st.markdown(f"<p style='font-size: 20px; font-weight: bold; margin: 12px 0 5px 0;'>{text}</p>",
                unsafe_allow_html=True)


def show(fig):
    """Draw a matplotlib figure at a fixed scale, then free it.

    The figure is rendered at 200 dpi (sharp on high-resolution screens) and shown
    at 100 pixels per inch, so text is the same size in every plot however big the
    figure is, rather than growing with the figure or the window.
    """
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=2 * SCREEN_DPI, bbox_inches="tight")
    plt.close(fig)
    data = buf.getvalue()
    width_px = struct.unpack(">I", data[16:20])[0]      # PNG header: image width
    st.image(data, width=width_px // 2)


def image(data, caption=None):
    """Show an image across the width of its column."""
    try:
        st.image(data, caption=caption, width="stretch")      # Streamlit >= 1.46
    except TypeError:
        st.image(data, caption=caption, use_container_width=True)


OTHER = "Other body…"


def planet_picker(key, with_air=False):
    """Choose Earth, the Moon, Mars, or any body given by its mass and radius.

    Returns a Planet. Call inside the sidebar.
    """
    choice = st.selectbox("Planet or moon", list(PLANETS) + [OTHER], key=f"{key}_body")
    if choice != OTHER:
        return PLANETS[choice]

    name = st.text_input("Name", "My planet", key=f"{key}_name")
    mass = st.number_input("Mass [kg]", min_value=1e15, max_value=1e30, value=5.972e24,
                           format="%.3e", key=f"{key}_mass")
    radius_km = st.number_input("Radius [km]", min_value=1.0, max_value=200000.0, value=6371.0,
                                step=100.0, key=f"{key}_radius")
    rho0, H = 0.0, 1e4
    if with_air:
        rho0 = st.number_input("Surface air density [kg/m³] (0 = no air)", min_value=0.0,
                               max_value=100.0, value=1.225, format="%.4f", key=f"{key}_rho")
        H = st.number_input("Scale height of the air [km]", min_value=0.1, max_value=500.0,
                            value=8.5, key=f"{key}_H") * 1e3
    body = Planet.from_mass(name, mass, radius_km * 1e3, rho0, H)
    st.caption(f"Surface gravity: {body.g:.3g} m/s² ({body.g / 9.81:.2g} × Earth)")
    return body


def load_sections(page):
    """Read content/<page>.md and split it into {heading: text} at each '## ' heading."""
    sections, heading, lines = {}, None, []
    for line in (CONTENT_DIR / f"{page}.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if heading:
                sections[heading] = "\n".join(lines).strip()
            heading, lines = line[3:].strip(), []
        else:
            lines.append(line)
    if heading:
        sections[heading] = "\n".join(lines).strip()
    return sections


def explain(page, headings):
    """Show the named sections of content/<page>.md as closed dropdowns."""
    sections = load_sections(page)
    for heading in headings:
        with st.expander(heading):
            st.markdown(sections[heading])


def code_panel(code, title="Show the code"):
    """The student version of the loop, as used in the lessons."""
    with st.expander(title):
        st.code(code.strip("\n"), language="python")


def fmt_time(seconds):
    """Seconds -> a readable duration."""
    if seconds < 120:
        return f"{seconds:.0f} s"
    if seconds < 2 * 3600:
        return f"{seconds / 60:.1f} min"
    if seconds < 2 * 86400:
        return f"{seconds / 3600:.1f} h"
    return f"{seconds / 86400:.1f} days"
