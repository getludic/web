from typing import NotRequired, override

from ludic import Attrs, Component
from ludic.catalog.buttons import ButtonLink
from ludic.catalog.cards import Card
from ludic.catalog.layouts import Cluster
from ludic.catalog.tabs import Tab, Tabs
from ludic.catalog.typography import Code, CodeBlock, Link
from ludic.html import a, b, code, div, h1, h2, h3, p, section, style
from ludic.types import AnyChildren, NoChildren, Safe
from ludic.web import LudicApp, Request
from starlette.responses import FileResponse

from web import config
from web.benchmarks import (
    BENCHMARKS,
    COMPILED,
    HIGHLIGHTS,
    HOMEPAGE_LIBRARIES,
    LABELS,
    format_times,
)
from web.charts import Bar, BarChart
from web.components import Quote
from web.endpoints.demos.books import INDEX_CODE
from web.endpoints.docs.index import CounterPanel
from web.pages import HomePage
from web.plain_elements import ExampleFrame
from web.themes import INK, LEAF, field_color

app = LudicApp(debug=config.DEBUG)


class HeroLinkAttrs(Attrs):
    to: str


class HeroLink(Component[str, HeroLinkAttrs]):
    """The component from the hero code sample, rendered live below it."""

    @override
    def render(self) -> a:
        return a(*self.children, href=self.attrs["to"])


HERO_CODE = """
from typing import override

from ludic import Attrs, Component
from ludic.html import a, b, p

class LinkAttrs(Attrs):
    to: str

class Link(Component[str, LinkAttrs]):
    @override
    def render(self) -> a:
        return a(*self.children, href=self.attrs["to"])

p(t"Hello {b('Stranger')}! Click {Link('here', to='/docs/')}.")
"""

# Each line of app.py with the error mypy reports for it.
TYPE_ERRORS: list[tuple[str, str]] = [
    (
        'br("Hello, World!")',
        'Argument 1 to "br" has incompatible type "str"; expected "Never"',
    ),
    (
        'div("Test", href="test")',
        'Unexpected keyword argument "href" for "div"',
    ),
    (
        'button("Save", type="sumbit")',
        'Argument "type" to "button" has incompatible type "Literal[\'sumbit\']"; '
        "expected \"Literal['submit', 'reset', 'button'] | None\"",
    ),
    (
        'Link("here", too="/home")',
        'Unexpected keyword argument "too" for "Link"; did you mean "to"?',
    ),
    (
        'Link(div("here"), to="/home")',
        'Argument 1 to "Link" has incompatible type "div"; '
        'expected "str | Sequence[str] | Iterator[str]"',
    ),
    (
        'Link("here")',
        'Missing named argument "to" for "Link"',
    ),
]

# The element tree of the hero code sample, drawn as the tree from the logo.
HERO_TREE = Safe("""
<svg viewBox="0 0 600 500" role="img" aria-label="The sample as a tree: a p element
with the text Hello, a b element with Stranger, the text Click and an a element
with here">
<path class="crown" fill="currentColor"
transform="translate(16 14)" d="M180 372C85 378 28 315 42 240
22 165 78 108 150 112 168 45 240 14 300 16 360 14 432 45 450 112 522 108 578 165
558 240 572 315 515 378 420 372Z"/>
<path class="line" fill="none" stroke="currentColor" stroke-width="9"
stroke-linecap="round" stroke-linejoin="round"
d="M262 372H180C85 378 28 315 42 240 22 165 78 108 150 112 168 45
240 14 300 16 360 14 432 45 450 112 522 108 578 165 558 240 572 315 515 378 420 372
H338M300 488V340M300 340C300 260 215 280 215 190V95M300 340C300 250 385 270 385 160
M300 415C300 330 125 370 125 270M300 415C300 340 470 370 470 270V190"/>
<g class="tag" fill="currentColor"
text-anchor="middle">
<rect x="272" y="418" width="56" height="42" rx="21"/>
<rect x="187" y="164" width="56" height="42" rx="21"/>
<rect x="442" y="254" width="56" height="42" rx="21"/>
<text fill="currentColor" x="300" y="446">p</text>
<text fill="currentColor" x="215" y="192">b</text>
<text fill="currentColor" x="470" y="282">a</text></g>
<g class="text" fill="currentColor"
text-anchor="middle">
<rect x="78" y="245" width="94" height="42" rx="21"/>
<rect x="152" y="78" width="126" height="42" rx="21"/>
<rect x="333" y="132" width="104" height="42" rx="21"/>
<rect x="427" y="172" width="86" height="42" rx="21"/>
<text fill="currentColor" x="125" y="273">Hello</text>
<text fill="currentColor" x="215" y="106">Stranger</text>
<text fill="currentColor" x="385" y="160">! Click</text>
<text fill="currentColor" x="470" y="200">here</text></g>
</svg>
""")

FRAMEWORKS: list[tuple[str, str, str]] = [
    (
        "Starlette",
        "app.py",
        """
        from ludic.html import b, p
        from ludic.web import LudicApp

        app = LudicApp()


        @app.get("/")
        async def homepage() -> p:
            return p(t"Hello {b('Stranger')}!")
        """,
    ),
    (
        "FastAPI",
        "main.py",
        """
        from fastapi import FastAPI

        from ludic.contrib.fastapi import LudicRoute
        from ludic.html import p

        app = FastAPI()
        app.router.route_class = LudicRoute


        @app.get("/")
        async def homepage() -> p:
            return p("Hello, World!")
        """,
    ),
    (
        "Django",
        "views.py",
        """
        from django.http import HttpRequest

        from ludic.contrib.django import LudicResponse
        from ludic.html import p


        def index(request: HttpRequest) -> LudicResponse:
            return LudicResponse(p("Hello, World!"))
        """,
    ),
    (
        "Anything else",
        "render.py",
        """
        from ludic.html import b, p

        html = p(t"Hello {b('World')}!").to_html()
        # '<p>Hello <b>World</b>!</p>'
        """,
    ),
]

COUNTER_CODE = """
class Counter(Endpoint[CounterAttrs]):
    @classmethod
    def get(cls, number: int) -> Self:
        return cls(number=number)

    @override
    def render(self) -> Cluster:
        number = self.attrs["number"]
        return Cluster(
            ButtonDanger(
                "Decrement",
                disabled=number <= 0,
                hx_get=self.url_for(Counter, number=number - 1).path,
                hx_target="#counter",
            ),
            b(number),
            ButtonSuccess(
                "Increment",
                hx_get=self.url_for(Counter, number=number + 1).path,
                hx_target="#counter",
            ),
            id="counter",
        )
"""

FEATURES: list[tuple[str, str, str]] = [
    (
        "Type-guided HTML",
        "Every element has typed attributes, and some also limit their children, "
        "so mypy catches many markup mistakes.",
        'img(src="/logo.png", alt="Ludic")',
    ),
    (
        "Components",
        "Compose pages from small Python classes, like in React, with typed "
        "children and attributes.",
        "class Link(Component[str, LinkAttrs]): ...",
    ),
    (
        "t-strings",
        "Mix text and elements with Python 3.14 template strings, no template "
        "language needed.",
        "p(t\"Hello {b('Stranger')}!\")",
    ),
    (
        "Escaped by default",
        "Text is always escaped. Trusted markup is marked explicitly with Safe.",
        'p("<script>")  # &lt;script&gt;',
    ),
    (
        "htmx attributes",
        "Typed hx-* attributes make dynamic pages with almost no JavaScript.",
        'button("Load", hx_get="/rows")',
    ),
    (
        "Any framework",
        "Use the Starlette based web framework, FastAPI, Django, or just call "
        ".to_html().",
        'p("Hello").to_html()',
    ),
    (
        "Themes",
        "Components declare their CSS and read colors and sizes from the theme. "
        "This site's dark mode is a second theme.",
        'style.use(lambda theme: {"a": {"color": theme.colors.primary}})',
    ),
    (
        "Layouts",
        "Responsive layouts adopted from the Every Layout book, ready in the catalog.",
        "Grid(Card(...), Card(...), Card(...))",
    ),
]


class SectionAttrs(Attrs):
    title: str
    lead: NotRequired[AnyChildren]
    id: NotRequired[str]
    classes: NotRequired[list[str]]


class HomeSection(Component[AnyChildren, SectionAttrs]):
    """A section of the homepage with a title and a lead next to it."""

    classes = ["home-section"]
    styles = style.use(
        lambda theme: {
            "section.home-section": {
                "padding-block": theme.sizes.xxxxl * 1.6,
            },
            "section.home-section.tinted": {
                "background-color": theme.colors.light.lighten(1),
            },
            "section.home-section.field": {
                "background-color": field_color(theme),
            },
            ".home-section.field .section-header .lead": {
                "color": theme.colors.dark,
            },
            ".home-section.field .btn:not(.primary)": {
                "background-color": theme.colors.white,
                "color": theme.colors.dark,
            },
            # The three buttons fit in one row, or they are all in one column.
            "@media (max-width: 36rem)": {
                ".home-section.field .cluster": {
                    "flex-direction": "column",
                    "align-items": "flex-start",
                },
            },
            ".home-section > .section-content": {
                "max-inline-size": "72rem",
                "margin-inline": "auto",
                "padding-inline": theme.sizes.l,
            },
            ".home-section .section-header": {
                "display": "grid",
                "grid-template-columns": "minmax(0, 1.5fr) minmax(0, 1fr)",
                "gap": f"{theme.sizes.s} {theme.sizes.xxl}",
                "align-items": "flex-end",
                "margin-block-end": theme.sizes.xxl,
            },
            ".home-section .section-header h2": {
                "font-size": "clamp(1.9rem, 1.4rem + 1.8vw, 2.9rem)",
                "line-height": 1.15,
            },
            "@media (max-width: 58rem)": {
                ".home-section .section-header": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
            ".home-section .section-header .lead": {
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 1.1,
            },
        }
    )

    @override
    def render(self) -> section:
        header: list[h2 | p] = [h2(self.attrs["title"])]
        if lead := self.attrs.get("lead"):
            header.append(p(lead, classes=["lead"]))
        attrs = self.attrs_for(section)
        attrs.pop("title", None)  # It would be a tooltip over the whole section
        return section(
            div(
                div(*header, classes=["section-header"]),
                *self.children,
                classes=["section-content"],
            ),
            **attrs,
        )


class Hero(Component[AnyChildren, Attrs]):
    classes = ["hero"]
    styles = style.use(
        lambda theme: {
            "section.hero": {
                "padding-block": theme.sizes.xl,
                # The green ends behind the code sample, which overlaps its edge.
                "background-image": (
                    f"linear-gradient(to top, transparent 9rem, {field_color(theme)} 0)"
                ),
            },
            ".hero > .hero-content": {
                "display": "grid",
                "grid-template-columns": "minmax(0, 1.1fr) minmax(0, 1fr)",
                "gap": f"{theme.sizes.xxl} {theme.sizes.xxl}",
                "align-items": "center",
                "max-inline-size": "72rem",
                "margin-inline": "auto",
                "padding-inline": theme.sizes.l,
            },
            ".hero a.badge": {
                "color": theme.colors.dark,
                "font-size": theme.fonts.size * 0.95,
                "font-weight": "600",
                "text-decoration": "underline",
                "text-underline-offset": "0.25em",
            },
            ".hero .btn:not(.primary)": {
                "background-color": theme.colors.white,
                "color": theme.colors.dark,
            },
            ".hero svg": {
                "display": "block",
                "max-inline-size": "36rem",
                "margin-inline": "auto",
            },
            ".hero svg .crown": {
                "color": "#2f6151" if theme.color_scheme == "dark" else "#d3edd4",
            },
            (".hero svg .line", ".hero svg .tag rect"): {
                "color": LEAF if theme.color_scheme == "dark" else INK,
            },
            ".hero svg .tag text": {
                "color": INK if theme.color_scheme == "dark" else "#ffffff",
            },
            ".hero svg .text rect": {
                "color": "#ffffff",
            },
            ".hero svg .text text": {
                "color": INK,
            },
            ".hero svg text": {
                "font-family": theme.fonts.monospace,
                "font-size": "19px",
                "font-weight": "600",
            },
            ".hero h1": {
                "margin-block-start": theme.sizes.m,
                "font-size": "clamp(2.6rem, 1.6rem + 3.8vw, 4.5rem)",
                "line-height": 1.05,
            },
            ".hero .lead": {
                "max-inline-size": "34rem",
                "margin-block-start": theme.sizes.l,
                "color": theme.colors.dark,
                "font-size": theme.fonts.size * 1.2,
            },
            ".hero .cluster": {
                "margin-block-start": theme.sizes.xl,
            },
            ".hero .install": {
                "max-inline-size": "22rem",
                "margin-block-start": theme.sizes.l,
            },
            ".hero .hero-demo": {
                "display": "grid",
                "grid-column": "1 / -1",
                "grid-template-columns": "minmax(0, 1.35fr) minmax(0, 1fr)",
                "gap": theme.sizes.m,
            },
            ".hero .hero-output": {
                "display": "grid",
                "grid-template-rows": "auto 1fr",
                "gap": theme.sizes.m,
            },
            ".hero .hero-output pre": {
                "white-space": "pre-wrap",
                "overflow-wrap": "anywhere",
            },
            ".hero .result": {
                "display": "flex",
                "flex-direction": "column",
                "justify-content": "center",
                "padding": theme.sizes.l,
                "border": (
                    f"{theme.borders.thin} solid {theme.colors.light.darken(1)}"
                ),
                "border-radius": theme.rounding.normal,
                "background-color": theme.colors.white,
                "font-size": theme.fonts.size * 1.35,
            },
            ".hero .result-label": {
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 0.7,
            },
            "@media (max-width: 60rem)": {
                ".hero > .hero-content": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
                ".hero .hero-demo": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
        }
    )

    @override
    def render(self) -> section:
        return section(div(*self.children, classes=["hero-content"]))


class FeatureListAttrs(Attrs):
    features: list[tuple[str, str, str]]


class FeatureList(Component[NoChildren, FeatureListAttrs]):
    """Features in rows, each with a line of code which shows it."""

    classes = ["feature-list"]
    styles = style.use(
        lambda theme: {
            ".feature-list > .feature": {
                "display": "grid",
                "grid-template-columns": (
                    "minmax(0, 0.7fr) minmax(0, 1.25fr) minmax(0, 1.25fr)"
                ),
                "gap": f"{theme.sizes.xxs} {theme.sizes.xl}",
                "align-items": "center",
                "padding-block": theme.sizes.m,
                "border-block-start": (
                    f"{theme.borders.thin} solid {theme.colors.light.darken(1)}"
                ),
            },
            ".feature-list h3": {
                "font-size": theme.fonts.size * 1.25,
            },
            ".feature-list p": {
                "color": theme.colors.dark.lighten(1),
            },
            ".feature-list code": {
                "justify-self": "start",
                "overflow-wrap": "anywhere",
            },
            "@media (max-width: 50rem)": {
                ".feature-list > .feature": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
        }
    )

    @override
    def render(self) -> div:
        return div(
            *(
                div(h3(title), p(text), code(sample), classes=["feature"])
                for title, text, sample in self.attrs["features"]
            )
        )


class TypeErrorsAttrs(Attrs):
    errors: list[tuple[str, str]]


class TypeErrors(Component[NoChildren, TypeErrorsAttrs]):
    """Lines of code, each next to the error mypy reports for it."""

    classes = ["type-errors"]
    styles = style.use(
        lambda theme: {
            ".type-errors": {
                "overflow": "hidden",
                "border-radius": theme.rounding.more,
                "background-color": theme.code.background_color,
                "color": theme.code.color,
                "font-size": theme.fonts.size * 0.9,
            },
            ".type-errors > .row": {
                "display": "grid",
                "grid-template-columns": "minmax(0, 1fr) minmax(0, 1.5fr)",
                "gap": f"{theme.sizes.xxxs} {theme.sizes.l}",
                "align-items": "center",
                "padding": f"{theme.sizes.s} {theme.sizes.l}",
            },
            ".type-errors > .row + .row": {
                "border-block-start": f"{theme.borders.thin} solid #ffffff1f",
            },
            (".type-errors .file", ".type-errors .total"): {
                "color": theme.code.line_number_color,
            },
            ".type-errors p": {
                "font-family": theme.fonts.monospace,
                "max-inline-size": "none",
            },
            ".type-errors .error": {
                "color": "#ffaba3",
            },
            ".type-errors .code-block": {
                "border": "0",
                "padding": "0",
                "background": "none",
                "font-size": "1em",
                "white-space": "pre-wrap",
            },
            "@media (max-width: 48rem)": {
                ".type-errors > .row": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
        }
    )

    @override
    def render(self) -> div:
        errors = self.attrs["errors"]
        return div(
            div(
                p("app.py", classes=["file"]),
                p("$ mypy app.py", classes=["file"]),
                classes=["row"],
            ),
            *(
                div(
                    CodeBlock(line, language="python"),
                    p(f"error: {message}", classes=["error"]),
                    classes=["row"],
                )
                for line, message in errors
            ),
            div(
                p(
                    f"Found {len(errors)} errors in 1 file (checked 1 source file)",
                    classes=["total"],
                ),
                classes=["row"],
            ),
        )


class TwoColumns(Component[AnyChildren, Attrs]):
    classes = ["two-columns"]
    styles = style.use(
        lambda theme: {
            ".home .code-block.wrap pre": {
                "white-space": "pre-wrap",
                "overflow-wrap": "anywhere",
            },
            ".two-columns": {
                "display": "grid",
                "grid-template-columns": (
                    "repeat(auto-fit, minmax(min(26rem, 100%), 1fr))"
                ),
                "gap": theme.sizes.xl,
                "align-items": "stretch",
            },
        }
    )

    @override
    def render(self) -> div:
        return div(*self.children)


class AppPreview(Component[AnyChildren, Attrs]):
    """The code of an app next to its page, which looks like a window."""

    classes = ["app-preview"]
    styles = style.use(
        lambda theme: {
            ".app-preview": {
                "display": "grid",
                "grid-template-columns": "minmax(0, 1.35fr) minmax(0, 1fr)",
                "gap": theme.sizes.m,
            },
            ".app-preview .window": {
                "display": "grid",
                "grid-template-rows": "auto 1fr",
                "overflow": "hidden",
                "border": f"{theme.borders.thin} solid {theme.colors.light.darken(1)}",
                "border-radius": theme.rounding.normal,
            },
            ".app-preview .address": {
                "padding": f"{theme.sizes.xs} {theme.sizes.m}",
                "background-color": theme.colors.light,
                "color": theme.colors.dark,
                "font-family": theme.fonts.monospace,
                "font-size": theme.fonts.size * 0.8,
            },
            ".app-preview .example-frame": {
                "border": "0",
                "border-radius": "0",
            },
            ".app-preview iframe": {
                # The height of the page, so that nothing moves when it loads.
                "block-size": "34rem",
                "min-block-size": "100%",
            },
            ".app-preview + p": {
                "margin-block-start": theme.sizes.l,
            },
            "@media (max-width: 60rem)": {
                ".app-preview": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
        }
    )

    @override
    def render(self) -> div:
        return div(*self.children)


class DemoPanel(Component[AnyChildren, Attrs]):
    classes = ["demo-panel"]
    styles = style.use(
        lambda theme: {
            ".demo-panel": {
                "display": "flex",
                "flex-direction": "column",
                "gap": theme.sizes.m,
                "justify-content": "center",
                "align-items": "center",
                "padding": theme.sizes.xl,
                "border-radius": theme.rounding.more,
                "background-color": field_color(theme),
                "text-align": "center",
            },
            ".demo-panel .box": {
                "inline-size": "fit-content",
                "margin-inline": "auto",
            },
            ".demo-panel .demo-note": {
                "max-inline-size": "32ch",
                "color": theme.colors.dark,
                "font-size": theme.fonts.size * 0.9,
            },
        }
    )

    @override
    def render(self) -> div:
        return div(*self.children)


def get_homepage_bars() -> list[Bar]:
    times = BENCHMARKS.times_us["table"]
    names = sorted(HOMEPAGE_LIBRARIES, key=times.__getitem__)
    texts = format_times([times[name] for name in names])
    return [
        Bar(
            "Ludic with @compiled" if name == COMPILED else LABELS[name],
            times[name],
            text,
            highlight=HIGHLIGHTS.get(name),
        )
        for name, text in zip(names, texts, strict=True)
    ]


class PerformanceAttrs(Attrs):
    bars: list[Bar]
    url: str


class Performance(Component[NoChildren, PerformanceAttrs]):
    """The last row of the features, with a chart instead of a line of code."""

    classes = ["performance"]
    styles = style.use(
        lambda theme: {
            ".performance": {
                "display": "grid",
                "grid-template-columns": "minmax(0, 0.7fr) minmax(0, 1.25fr)",
                "gap": f"{theme.sizes.m} {theme.sizes.xl}",
                "align-items": "center",
                "padding-block-start": theme.sizes.l,
                "border-block-start": (
                    f"{theme.borders.thin} solid {theme.colors.light.darken(1)}"
                ),
            },
            ".performance h3": {
                "font-size": theme.fonts.size * 1.25,
            },
            ".performance .about p": {
                "margin": f"{theme.sizes.xs} 0 0",
                "color": theme.colors.dark.lighten(1),
            },
            ".performance figure.bar-chart": {
                "background-color": theme.colors.white,
            },
            "@media (max-width: 50rem)": {
                ".performance": {
                    "grid-template-columns": "minmax(0, 1fr)",
                },
            },
        }
    )

    @override
    def render(self) -> div:
        return div(
            div(
                h3("Compiled functions"),
                p(
                    t"Decorate a function with {Code('@compiled')} and Ludic writes "
                    t"its constant HTML only once. It helps most with long lists and "
                    t"tables."
                ),
                p(
                    Link(
                        "All results, including libraries and pages where Ludic is "
                        "slower →",
                        to=self.attrs["url"],
                    )
                ),
                classes=["about"],
            ),
            BarChart(
                "One benchmark on one computer, shorter is better.",
                title="Time to render a table with 1,000 rows",
                bars=self.attrs["bars"],
            ),
        )


@app.get("/")
def index(request: Request) -> HomePage:
    docs_url = request.url_for("docs:index").path
    hero_result = p(t"Hello {b('Stranger')}! Click {HeroLink('here', to=docs_url)}.")

    return HomePage(
        Hero(
            div(
                a(
                    "HTML with t-strings in Python 3.14 →",
                    href=request.url_for("docs:t_strings").path,
                    classes=["badge"],
                ),
                h1("Typed HTML components in pure Python"),
                p(
                    "Write HTML as Python components. Your type checker catches "
                    "unknown attributes, missing arguments and children of the "
                    "wrong type before a page ever renders.",
                    classes=["lead"],
                ),
                Cluster(
                    ButtonLink(
                        "Get started",
                        to=request.url_for("docs:getting_started").path,
                        classes=["primary", "large"],
                    ),
                    ButtonLink(
                        "Star on GitHub",
                        to=config.GITHUB_REPO_URL,
                        classes=["large"],
                    ),
                    classes=["small"],
                ),
                CodeBlock("pip install ludic", copy_button=True, classes=["install"]),
            ),
            div(HERO_TREE),
            div(
                CodeBlock(
                    HERO_CODE,
                    language="python",
                    label="components.py",
                    copy_button=True,
                ),
                div(
                    CodeBlock(hero_result.to_html(), language="html", label="HTML"),
                    div(
                        p("Rendered by this page", classes=["result-label"]),
                        hero_result,
                        classes=["result"],
                    ),
                    classes=["hero-output"],
                ),
                classes=["hero-demo"],
            ),
        ),
        HomeSection(
            AppPreview(
                CodeBlock(
                    INDEX_CODE, language="python", label="app.py", copy_button=True
                ),
                div(
                    div("127.0.0.1:8000", classes=["address"]),
                    ExampleFrame(
                        src=request.url_path_for("books_frame"),
                        title="The page that the code returns",
                    ),
                    classes=["window"],
                ),
            ),
            p(
                t"Add a book. htmx sends the form, and the row from the server goes to "
                t"the end of the table. This page does not store it. {
                    Link(
                        'See the whole app',
                        to=f'{config.GITHUB_REPO_URL}/blob/main/examples/books.py',
                    )
                }, which is one short file."
            ),
            title="A finished page in plain Python",
            lead=(
                "There is no template, and no CSS or JavaScript of your own. Plain "
                "HTML elements look like this as soon as they are in a page."
            ),
        ),
        HomeSection(
            TypeErrors(errors=TYPE_ERRORS),
            title="Many markup mistakes are type errors",
            lead=(
                "Elements and components declare the attributes and the types of "
                "children they accept, and mypy with the Ludic plugin reports calls "
                "that do not match. This is not a full HTML validator: elements such "
                "as p and div accept any children, so a div inside a p passes."
            ),
        ),
        HomeSection(
            FeatureList(features=FEATURES),
            Performance(
                bars=get_homepage_bars(),
                url=request.url_for("docs:performance").path,
            ),
            title="Everything you need to render HTML, nothing more",
            lead=(
                "At its core Ludic only renders HTML, so it fits into the web "
                "framework you already use."
            ),
            classes=["tinted"],
        ),
        HomeSection(
            Tabs(
                *(
                    Tab(
                        CodeBlock(code, language="python", label=label),
                        label=name,
                    )
                    for name, label, code in FRAMEWORKS
                ),
                id="frameworks",
            ),
            title="Use it with your framework",
            lead=t"Return elements from Starlette, FastAPI or Django views, or "
            t"render a string with {Code('.to_html()')} anywhere else.",
        ),
        HomeSection(
            TwoColumns(
                CodeBlock(COUNTER_CODE, language="python", label="counter.py"),
                DemoPanel(
                    CounterPanel(),
                    p(
                        "This is the counter from the code, running on our server. "
                        "Each click asks it for the new HTML and htmx swaps it in.",
                        classes=["demo-note"],
                    ),
                ),
            ),
            title="Interactive pages without writing JavaScript",
            lead=(
                "Endpoints render themselves as components, and typed hx-* "
                "attributes wire them together."
            ),
            classes=["tinted"],
        ),
        HomeSection(
            TwoColumns(
                Card(
                    h3("Agent skill"),
                    p(
                        "One skill for coding agents: writing components and "
                        "building web apps."
                    ),
                    CodeBlock(
                        "npx skills add https://github.com/getludic/ludic "
                        "--skill ludic",
                        copy_button=True,
                        classes=["wrap"],
                    ),
                ),
                Card(
                    h3("Claude Code plugin"),
                    p("Install the skill from the Ludic plugin marketplace."),
                    CodeBlock(
                        "/plugin marketplace add getludic/ludic\n"
                        "/plugin install ludic@ludic",
                        copy_button=True,
                    ),
                ),
                Card(
                    h3("Context7"),
                    p(
                        t"Agents that look up docs with Context7 get the Ludic "
                        t"docs and rules from {Code('/getludic/ludic')}."
                    ),
                    Link(
                        "Open on Context7 →", to="https://context7.com/getludic/ludic"
                    ),
                ),
                Card(
                    h3("llms.txt"),
                    p(
                        "The docs, catalog and examples have Markdown versions, "
                        "listed in llms.txt, or all in one file."
                    ),
                    Cluster(
                        a("llms.txt", href=request.url_for("llms_txt").path),
                        a(
                            "llms-full.txt",
                            href=request.url_for("llms_full_txt").path,
                        ),
                        classes=["small"],
                    ),
                ),
            ),
            title="Guides for coding agents",
            lead=(
                "Ludic ships instructions for coding agents that show how to write "
                "typed components and check them with mypy."
            ),
            id="agents",
        ),
        section(
            Quote(
                "I've just composed my first PageLayout component and I have no words!",
                source="Igor Davydenko",
            ),
            classes=["home-section", "tinted"],
        ),
        HomeSection(
            Cluster(
                ButtonLink(
                    "Read the docs",
                    to=docs_url,
                    classes=["primary", "large"],
                ),
                ButtonLink(
                    "Browse the catalog",
                    to=request.url_for("catalog:index").path,
                    classes=["large"],
                ),
                ButtonLink(
                    "See examples",
                    to=request.url_for("examples:index").path,
                    classes=["large"],
                ),
                classes=["small"],
            ),
            title="Build your next page with Ludic",
            lead=t"Install it with {Code('pip install ludic')} and follow the guide.",
            classes=["field"],
        ),
        request=request,
    )


@app.get("/favicon.ico")
def favicon() -> FileResponse:
    return FileResponse("static/favicon.ico")
