import re

import pytest
from starlette.testclient import TestClient

from web.benchmarks import BENCHMARKS, COMPILED, LABELS, format_times
from web.endpoints.docs.performance import CASES, get_bars
from web.server import app


def test_data_has_every_library_in_every_case() -> None:
    assert BENCHMARKS.times_us.keys() == {"table", *CASES}
    for case, times in BENCHMARKS.times_us.items():
        assert times.keys() == LABELS.keys(), case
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


def test_homepage_links_to_the_performance_page() -> None:
    with TestClient(app) as client:
        assert 'href="/docs/performance"' in client.get("/").text


def test_times_of_one_chart_have_the_same_unit() -> None:
    assert format_times([0.5, 14.0, 227.2]) == ["0.5 µs", "14.0 µs", "227 µs"]
    assert format_times([620.0, 23119.1]) == ["0.62 ms", "23.1 ms"]
    assert format_times([12.6, 2032.2]) == ["12.6 µs", "2,032 µs"]
