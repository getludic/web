import math
import re
from html import unescape

import pytest
from starlette.testclient import TestClient

from web.benchmarks import BENCHMARKS, COMPARED_LIBRARIES, COMPILED, LABELS
from web.endpoints.docs.comparison import get_average_bars, get_table_bars
from web.server import app


def get_text(html: str) -> str:
    return " ".join(unescape(re.sub("<[^>]+>", "", html)).split())


def get_page() -> str:
    with TestClient(app) as client:
        html: str = client.get("/docs/comparison").text
    return html


def get_speed_section() -> str:
    page = get_page()
    assert page.index('id="at-a-glance"') < page.index('id="speed"')
    return page.split('id="speed"')[1].split('id="the-same-component"')[0]


def test_both_charts_have_the_same_libraries() -> None:
    charts = [get_table_bars(), get_average_bars()]
    section = get_speed_section()
    figures = section.split("<figure")[1:]
    assert len(figures) == len(charts)
    for bars, figure in zip(charts, figures, strict=True):
        assert {bar.label for bar in bars} == {
            LABELS[key] for key in COMPARED_LIBRARIES
        }
        assert {bar.label: bar.highlight for bar in bars if bar.highlight} == {
            "Ludic with compiled": "first",
            "Ludic": "second",
        }
        assert figure.count("highlighted-first") == 1
        assert figure.count("highlighted-second") == 1
        assert [bar.value for bar in bars] == sorted(bar.value for bar in bars)
        for bar in bars:
            assert f">{bar.label}</span>" in figure
            assert f">{bar.text}</span>" in figure


def test_average_is_the_geometric_mean() -> None:
    names = {label: name for name, label in LABELS.items()}
    cases = BENCHMARKS.times_us.values()
    for bar in get_average_bars():
        product = math.prod(
            times[names[bar.label]] / times["jinja2"] for times in cases
        )
        assert bar.value == pytest.approx(product ** (1 / len(cases)))
        assert bar.text == f"{bar.value:.1f}×"


def test_every_compared_library_is_in_the_charts_or_named() -> None:
    glance = get_page().split('id="at-a-glance"')[1].split("</table>")[0]
    cells = re.findall(r"<tr[^>]*>\s*<td[^>]*>(.*?)</td>", glance, re.DOTALL)
    libraries = [get_text(cell).rsplit(" ", 1)[0] for cell in cells]
    assert {"Ludic", "tdom"} < {*libraries}
    text = get_text(get_speed_section())
    shown = {bar.label for bar in get_table_bars()}
    for library in libraries:
        assert (library in shown) != (f"We have not measured {library}." in text)


def test_text_names_every_faster_library_outside_of_the_charts() -> None:
    text = get_text(get_speed_section())
    [sentence] = re.findall(r"Not in the charts, but faster[^.]*\.", text)
    measured = BENCHMARKS.times_us["table"].keys()
    for name in measured - {*COMPARED_LIBRARIES, "handwritten"}:
        faster = any(
            times[name] < times[COMPILED] for times in BENCHMARKS.times_us.values()
        )
        assert (LABELS[name].split(" (")[0] in sentence) == faster, name


def test_texts_still_hold_for_the_data() -> None:
    """If a new file breaks this, the texts of the page need a change too."""
    ratios = {
        case: BENCHMARKS.ratio(case, "jinja2", COMPILED) for case in BENCHMARKS.times_us
    }
    slowest = sorted(ratios, key=ratios.__getitem__)[-2:]
    # Only these two are made of components of the catalog.
    assert {*slowest} == {"catalog", "page"}
    # "It depends on the page", and a small fragment is not worth a decision.
    assert min(ratios.values()) < 1 < max(ratios.values())
    fragment = BENCHMARKS.times_us["fragment"]
    assert max(fragment[name] for name in COMPARED_LIBRARIES) < 100


def test_charts_are_tables_in_markdown() -> None:
    with TestClient(app) as client:
        markdown = client.get("/docs/comparison.md").text
    assert "| | Time |\n" in markdown
    assert "| | Compared to Jinja2 |\n" in markdown
    for bar in [*get_table_bars(), *get_average_bars()]:
        assert f"| {bar.label} | {bar.text} |" in markdown


def test_links_lead_to_existing_parts() -> None:
    links = re.findall(r'href="/docs/performance#([\w-]+)"', get_speed_section())
    with TestClient(app) as client:
        performance = client.get("/docs/performance").text
    assert len(links) == 2
    for link in links:
        assert f'id="{link}"' in performance
    assert 'href="/docs/comparison#speed"' in performance
