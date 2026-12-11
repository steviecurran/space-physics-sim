"""Every page's explanation dropdowns have text to show."""
from pathlib import Path

import pytest

CONTENT = Path(__file__).resolve().parents[1] / "content"
HEADINGS = ["Background: why it matters", "The physics", "Things to try"]


@pytest.mark.parametrize("page", ["cannon", "rocket", "drag", "energy", "sail"])
def test_page_has_all_sections(page):
    text = (CONTENT / f"{page}.md").read_text(encoding="utf-8")
    for heading in HEADINGS:
        assert f"## {heading}\n" in text
