import re
import runpy
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from web.benchmarks import (
    BENCHMARKS,
    COMPILED,
    HOMEPAGE_LIBRARIES,
    LABELS,
    format_times,
)
from web.endpoints.docs.performance import CASES, get_bars
from web.endpoints.index import get_homepage_bars
from web.server import app


def test_data_has_every_library_in_every_case() -> None:
    assert BENCHMARKS.times_us.keys() == {"table", *CASES}
    for case, times in BENCHMARKS.times_us.items():
        assert LABELS.keys() - times.keys() <= {"django"}, case
        assert times.keys() == BENCHMARKS.times_us["table"].keys(), case
        assert min(times.values()) > 0


def test_texts_still_hold_for_the_data() -> None:
    """If a new file breaks this, the texts of the pages need a change too."""

    def ratio(case: str) -> float:
        return BENCHMARKS.ratio(case, COMPILED, "jinja2")

    # The homepage and the first paragraph show the table as a case for Ludic.
    assert ratio("table") > 1.15
    # The reasons on the page explain why these are slower or not faster.
    assert ratio("form") < 1
    assert ratio("catalog") < 1
    assert ratio("page") < 1


def test_bars_are_sorted_and_start_at_zero() -> None:
    bars = get_bars("table")
    values = [bar.value for bar in bars]
    assert values == sorted(values)
    assert [bar.label for bar in bars if bar.highlighted] == ["Ludic with compiled"]

    with TestClient(app) as client:
        html = client.get("/docs/performance").text
    closer = [bar.value for bar in get_bars("table", slowest="ludic")]
    for chart, expected in zip(
        html.split("<figure")[1:3], (closer, values), strict=True
    ):
        figure = chart.split("</figure>")[0]
        widths = re.findall(r"calc\(\(100% - 5rem\) \* ([\d.]+)\)", figure)
        assert [float(width) for width in widths] == pytest.approx(
            [value / expected[-1] for value in expected], abs=1e-4
        )


def test_first_chart_names_the_libraries_that_it_leaves_out() -> None:
    with TestClient(app) as client:
        first, second = client.get("/docs/performance").text.split("<figure")[1:3]
    caption = first.split("</figcaption>")[0]
    shown = {bar.label for bar in get_bars("table", slowest="ludic")}
    for bar in get_bars("table"):
        assert (bar.label in shown) or (bar.label in caption)
        assert f">{bar.label}</span>" in second


def test_every_time_is_text_in_html_and_markdown() -> None:
    with TestClient(app) as client:
        html = client.get("/docs/performance").text
        markdown = client.get("/docs/performance.md").text
    assert html.count("<figure") == len(CASES) + 2
    for case in BENCHMARKS.times_us:
        for bar in get_bars(case):
            assert f">{bar.text}</span>" in html
            assert f"| {bar.label} | {bar.text} |" in markdown


def test_page_loads_nothing_from_other_sites() -> None:
    with TestClient(app) as client:
        html = client.get("/docs/performance").text
    main = html.split('id="main-content"', 1)[1].split("</main>")[0]
    assert "<script" not in main
    assert not re.findall(r'(?:src|srcset)="https?:', main)


def get_homepage_section() -> str:
    with TestClient(app) as client:
        html: str = client.get("/").text
    return html.split('<div class="performance"')[1].split("</section>")[0]


def test_homepage_selection_hides_no_faster_library() -> None:
    """If this fails, change the selection or drop the chart, not the test."""
    times = BENCHMARKS.times_us["table"]
    for name in HOMEPAGE_LIBRARIES:
        if name in times:
            assert times[name] >= times[COMPILED], name


def test_homepage_chart_says_what_it_shows() -> None:
    section = get_homepage_section()
    assert "table with 1,000 rows" in section
    assert "One benchmark" in section
    assert 'href="/docs/performance"' in section
    assert "where Ludic is slower" in section
    assert min(BENCHMARKS.times_us["table"].values()) < get_homepage_bars()[0].value

    bars = get_homepage_bars()
    assert [bar.label for bar in bars if bar.highlighted] == ["Ludic with @compiled"]
    for bar in bars:
        assert f">{bar.label}</span>" in section
        assert f">{bar.text}</span>" in section
        assert f"* {bar.value / bars[-1].value:.4f})" in section


def test_django_appears_with_the_data(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delitem(BENCHMARKS.versions, "django", raising=False)
    for times in BENCHMARKS.times_us.values():
        monkeypatch.delitem(times, "django", raising=False)
    assert "Django templates" not in get_homepage_section()

    monkeypatch.setitem(BENCHMARKS.versions, "django", "1.2.3")
    for times in BENCHMARKS.times_us.values():
        monkeypatch.setitem(times, "django", times["jinja2"] * 2)
    assert "Django templates" in get_homepage_section()
    with TestClient(app) as client:
        html = client.get("/docs/performance").text
    assert html.count(">Django templates</span>") == len(CASES) + 2
    assert "Django 1.2.3" in html
    assert "minijinja,django,simple-html" in re.sub("<[^>]+>", "", html)


def test_script_accepts_django_and_no_unknown_names() -> None:
    script = Path(__file__).parent.parent / "scripts" / "save_benchmarks.py"
    module = runpy.run_path(str(script))

    def get_output(names: list[str]) -> str:
        rows = "".join(f"| {name} | 1.0 | 2.0 | 1,003.0 | +5% |\n" for name in names)
        return f"### table\n\n{rows}"

    names = [*module["PACKAGES"]]
    assert set(names) == LABELS.keys()
    assert module["parse_run"](get_output(names))["table"]["django"] == 1003
    names.remove("django")
    assert "django" not in module["parse_run"](get_output(names))["table"]
    for wrong in ([*names, "other"], names[1:]):
        with pytest.raises(SystemExit):
            module["parse_run"](get_output(wrong))


def test_times_of_one_chart_have_the_same_unit() -> None:
    assert format_times([0.5, 14.0, 227.2]) == ["0.5 µs", "14.0 µs", "227 µs"]
    assert format_times([620.0, 23119.1]) == ["0.62 ms", "23.1 ms"]
    assert format_times([12.6, 2032.2]) == ["12.6 µs", "2,032 µs"]
