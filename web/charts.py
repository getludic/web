"""Bar charts written as a list, so that the names and values are normal text."""

from dataclasses import dataclass
from typing import Literal, NotRequired, override

from ludic import Attrs, Component
from ludic.html import b, div, figcaption, figure, li, ol, p, span, style
from ludic.types import AnyChildren

# Two shades of the same color. The names and values of both are bold.
type Highlight = Literal["first", "second"]


@dataclass(frozen=True)
class Bar:
    label: str
    value: float
    text: str
    highlight: Highlight | None = None


class BarChartAttrs(Attrs):
    title: str
    bars: list[Bar]
    # The heading of the values in Markdown, where the chart is a table.
    heading: NotRequired[str]


class BarChart(Component[AnyChildren, BarChartAttrs]):
    """Horizontal bars that start at zero, with a description as the children."""

    classes = ["bar-chart"]
    styles = style.use(
        lambda theme: {
            "figure.bar-chart": {
                "margin-inline": "0",
                "padding": theme.sizes.l,
                "border": (
                    f"{theme.borders.thin} solid {theme.colors.light.darken(1)}"
                ),
                "border-radius": theme.rounding.normal,
                "font-size": theme.fonts.size * 0.9,
            },
            ".bar-chart figcaption": {
                "margin-block-end": theme.sizes.m,
            },
            ".bar-chart figcaption b": {
                "color": theme.colors.dark.darken(1),
                "font-size": theme.fonts.size * 1.1,
            },
            ".bar-chart figcaption p": {
                "margin-block-start": theme.sizes.xxxs,
                "color": theme.colors.dark.lighten(1),
            },
            "#main-content .bar-chart ol": {
                "display": "grid",
                "gap": theme.sizes.xs,
                "margin": "0",
                "padding": "0",
                "list-style": "none",
            },
            "#main-content .bar-chart li": {
                "display": "grid",
                "grid-template-columns": "10.5rem minmax(0, 1fr)",
                "gap": f"0 {theme.sizes.xs}",
                "align-items": "center",
                "margin": "0",
                "line-height": 1.3,
            },
            "#main-content .bar-chart .track": {
                "display": "flex",
                "margin": "0",
                "gap": theme.sizes.xxs,
                "align-items": "center",
            },
            ".bar-chart .bar": {
                "flex-shrink": "0",
                "block-size": "1rem",
                "border-radius": "0 4px 4px 0",
                "background-color": (
                    "#5c608c" if theme.color_scheme == "dark" else "#8f93b3"
                ),
                # The high contrast mode removes backgrounds, but shows outlines.
                "outline": "1px solid transparent",
            },
            ".bar-chart .value": {
                "white-space": "nowrap",
                "font-variant-numeric": "tabular-nums",
            },
            ".bar-chart .highlighted": {
                "color": theme.colors.dark.darken(1),
                "font-weight": "700",
            },
            ".bar-chart .highlighted .bar": {
                "background-color": theme.colors.primary,
            },
            ".bar-chart .highlighted-second .bar": {
                "background-color": (
                    "#5d9a6c" if theme.color_scheme == "dark" else "#3fa564"
                ),
            },
            "@media (max-width: 30rem)": {
                "figure.bar-chart": {
                    "padding": theme.sizes.m,
                },
                "#main-content .bar-chart li": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
        }
    )

    @override
    def render(self) -> figure:
        bars = self.attrs["bars"]
        longest = max(bar.value for bar in bars)
        return figure(
            figcaption(b(self.attrs["title"]), p(*self.children)),
            ol(
                *(
                    li(
                        span(bar.label),
                        span(
                            span(
                                classes=["bar"],
                                aria_hidden="true",
                                # The rest of the line is the place for the value.
                                style={
                                    "inline-size": (
                                        "calc((100% - 5rem) * "
                                        f"{bar.value / longest:.4f})"
                                    )
                                },
                            ),
                            span(bar.text, classes=["value"]),
                            classes=["track"],
                        ),
                        classes=(
                            ["highlighted", f"highlighted-{bar.highlight}"]
                            if bar.highlight
                            else []
                        ),
                    )
                    for bar in bars
                ),
                # Safari does not announce a list without markers otherwise.
                role="list",
            ),
        )


class ChartGrid(Component[BarChart, Attrs]):
    """Small charts next to each other."""

    classes = ["chart-grid"]
    styles = style.use(
        lambda theme: {
            ".chart-grid": {
                "display": "grid",
                "grid-template-columns": (
                    "repeat(auto-fit, minmax(min(22rem, 100%), 1fr))"
                ),
                "gap": theme.sizes.m,
            },
            # The bars of neighbours start at the same height.
            ".chart-grid > figure.bar-chart": {
                "display": "flex",
                "flex-direction": "column",
                "justify-content": "space-between",
                "margin-block": "0",
            },
            # The names are above the bars, which would be too short next to them.
            "#main-content .chart-grid .bar-chart li": {
                "grid-template-columns": "minmax(0, 1fr)",
            },
            ".chart-grid .bar-chart .bar": {
                "block-size": "0.75rem",
            },
        }
    )

    @override
    def render(self) -> div:
        return div(*self.children)
