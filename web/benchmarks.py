"""The measured times on the Performance page and the homepage.

Everything comes from one file, see ``scripts/save_benchmarks.py``. The texts with
numbers are made from it too, so they always say what was measured.
"""

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from statistics import geometric_mean

from web.charts import Highlight

DATA_FILE = Path(__file__).parent / "data" / "benchmarks.json"

COMPILED = "compiled"
LABELS = {
    "ludic": "Ludic",
    COMPILED: "Ludic with compiled",
    "handwritten": "Handwritten f-strings",
    "jinja2": "Jinja2",
    "django": "Django templates",
    "minijinja": "MiniJinja (Rust)",
    "simple_html": "simple-html (mypyc)",
    "htpy": "htpy",
    "fasthtml": "FastHTML",
    "tdom": "tdom",
}
# Both are Ludic, so both stand out in the charts.
HIGHLIGHTS: dict[str, Highlight] = {COMPILED: "first", "ludic": "second"}
# The chart on the homepage shows only these. A test fails if one of them is faster
# than Ludic with compiled, because the selection would then hide it.
HOMEPAGE_LIBRARIES = (COMPILED, "jinja2", "django", "htpy", "fasthtml")
# Smaller differences than this are not worth a claim.
SIMILAR = 0.15


@dataclass(frozen=True)
class Benchmarks:
    date: str
    computer: str
    python: str
    ludic: str
    versions: dict[str, str]
    runs: int
    largest_difference: float
    times_us: dict[str, dict[str, float]]

    @property
    def day(self) -> str:
        day = date.fromisoformat(self.date)
        return f"{day.day} {day:%B %Y}"

    def ratio(self, case: str, name: str, other: str) -> float:
        """Get how many times longer the other one takes."""
        times = self.times_us[case]
        return times[other] / times[name]

    def average(self, name: str, other: str) -> float:
        """Get how many times as long as the other one it takes, over all pages."""
        return geometric_mean(self.ratio(case, other, name) for case in self.times_us)

    def compare(self, case: str, name: str, other: str) -> str:
        """Describe the time of one library next to another one in words."""
        ratio = self.ratio(case, name, other)
        if 1 / (1 + SIMILAR) < ratio < 1 + SIMILAR:
            return f"takes about as long as {LABELS[other]}"
        if ratio > 1:
            return f"is {ratio:.1f} times as fast as {LABELS[other]}"
        return f"takes {1 / ratio:.1f} times as long as {LABELS[other]}"


def format_times(times_us: list[float]) -> list[str]:
    """Format times in the same unit, so that they can be compared at a glance."""
    if min(times_us) < 100:
        # The benchmarks print tenths of a microsecond, not more.
        return [f"{time:,.{0 if time >= 100 else 1}f} µs" for time in times_us]
    values = [time / 1000 for time in times_us]
    return [f"{value:,.{1 if value >= 10 else 2}f} ms" for value in values]


BENCHMARKS = Benchmarks(**json.loads(DATA_FILE.read_text()))
# The charts on the comparison page show these, and its text names the others. The
# benchmarks have tdom only since Ludic 1.6, so older data do not contain it.
COMPARED_LIBRARIES = tuple(
    name
    for name in (COMPILED, "jinja2", "ludic", "django", "htpy", "fasthtml", "tdom")
    if name in BENCHMARKS.times_us["table"]
)
