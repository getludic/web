"""Live examples of plain elements, which are pages of their own in a frame.

The pages of this site have more styles than a new app with Ludic, and an element
inside of a component gets no space around it. So the examples would look different
directly in the documentation.
"""

import inspect
import textwrap
from collections.abc import Callable
from typing import NotRequired, override

from ludic.attrs import Attrs
from ludic.catalog.pages import (
    COLOR_SCHEME_KEY,
    DARK_STYLES_ID,
    Body,
    Head,
    HtmlPage,
)
from ludic.components import Component
from ludic.html import (
    a,
    blockquote,
    button,
    code,
    dd,
    details,
    div,
    dl,
    dt,
    fieldset,
    form,
    h1,
    h2,
    iframe,
    input,
    kbd,
    label,
    legend,
    li,
    main,
    mark,
    meta,
    nav,
    option,
    p,
    script,
    select,
    small,
    style,
    summary,
    table,
    tbody,
    td,
    textarea,
    th,
    thead,
    tr,
    ul,
)
from ludic.styles import format_styles, from_components, themes
from ludic.styles.collect import get_loaded_components
from ludic.styles.types import ColorRange
from ludic.types import AnyChildren, JavaScript, NoChildren
from ludic.web import Request

LIGHT = themes.LightTheme()
DARK = themes.DarkTheme()
BRAND = themes.LightTheme(
    name="brand",
    colors=themes.Colors(
        primary=ColorRange(["#5b21b6", "#6d28d9", "#ede9fe"]),
        light=ColorRange(["#c4b5fd", "#ddd6fe", "#ede9fe", "#f5f3ff"]),
    ),
    fonts=themes.Fonts(primary="Verdana, sans-serif", secondary="Verdana, sans-serif"),
)
THEMES: dict[str, themes.Theme] = {theme.name: theme for theme in (LIGHT, DARK, BRAND)}

# The frame is as high as its page, and the page follows the color scheme that the
# visitor picks in the page around.
FRAME_SCRIPT = JavaScript(
    "new ResizeObserver(() => {"
    "if (frameElement) frameElement.style.height ="
    " `${document.documentElement.getBoundingClientRect().height}px`;"
    "}).observe(document.documentElement);"
    'addEventListener("storage", (event) => {'
    f'const styles = document.getElementById("{DARK_STYLES_ID}");'
    f'if (styles && event.key === "{COLOR_SCHEME_KEY}")'
    ' styles.media = event.newValue === "dark" ? "all" : "not all";'
    "});"
)


def whole_page() -> main:
    return main(
        h1("Orders"),
        p("Two orders wait for a delivery."),
        table(
            thead(tr(th("Number"), th("Customer"), th("Total"))),
            tbody(
                tr(td("1129"), td("Ann"), td("$42")),
                tr(td("1130"), td("Bob"), td("$17")),
            ),
        ),
        button("Send all"),
    )


def form_example() -> form:
    return form(
        label("Name", input(name="name", placeholder="Ann Smith")),
        label("Email", input(name="email", value="ann", aria_invalid="true")),
        small("Enter an email address."),
        label("Size", select(option("Small"), option("Large"), name="size")),
        label("Note", textarea(name="note", rows=2)),
        fieldset(
            legend("Delivery"),
            label(input(type="radio", name="delivery", checked=True), "By post"),
            label(input(type="radio", name="delivery"), "In the shop"),
        ),
        p(label(input(type="checkbox", name="news"), "Send me the news")),
        button("Order"),
    )


def search_example() -> form:
    return form(
        input(type="search", name="q", aria_label="Search the orders"),
        button("Search"),
    )


def menu_example() -> nav:
    return nav(
        ul(
            li(a("Orders", href="#orders", aria_current="page")),
            li(a("Customers", href="#customers")),
            li(a("Settings", href="#settings")),
        ),
        aria_label="Main",
    )


def text_example() -> main:
    return main(
        h2("Returns"),
        p(
            t"Write the number of the order, such as {code('1129')}, on the box. "
            t"Press {kbd('Ctrl')} + {kbd('P')} to print the label. The return is "
            t"{mark('free of charge')}."
        ),
        blockquote("The shoes came back in two days, and the money in three."),
        dl(dt("Address"), dd("Long Street 5, Brno"), dt("Open"), dd("9 to 17")),
        details(
            summary("What if the box is damaged?"),
            p("Use any other one."),
        ),
    )


def get_source(example: Callable[[], object]) -> str:
    """Get the code of the element that an example returns."""
    lines = inspect.getsource(example).splitlines()[1:]
    return textwrap.dedent("\n".join(lines)).removeprefix("return ")


# The names of the examples in the address, with their titles and themes.
EXAMPLES: dict[str, tuple[Callable[[], AnyChildren], str, themes.Theme]] = {
    "page": (whole_page, "Orders", LIGHT),
    "form": (form_example, "Order", LIGHT),
    "search": (search_example, "Search", LIGHT),
    "menu": (menu_example, "Menu", LIGHT),
    "text": (text_example, "Returns", LIGHT),
    "theme": (whole_page, "Orders", BRAND),
}


def get_styles(theme: themes.Theme) -> str:
    """Get the styles of an app that imports nothing but ``ludic.catalog.pages``."""
    components = [
        component
        for component in get_loaded_components()
        if component.__module__ in ("ludic.catalog.pages", "ludic.catalog.layouts")
    ]
    return format_styles(from_components(*components, theme=theme))


class FramedPageAttrs(Attrs):
    request: Request
    title: str
    theme: NotRequired[themes.Theme]
    htmx_path: NotRequired[str]


class FramedPage(Component[AnyChildren, FramedPageAttrs]):
    """A page with only the styles of Ludic, for an ``ExampleFrame``."""

    @override
    def render(self) -> HtmlPage:
        theme = self.attrs.get("theme", LIGHT)
        head = Head(
            meta(name="robots", content="noindex"),
            script(FRAME_SCRIPT),
            title=self.attrs["title"],
            styles_url=self.attrs["request"].url_path_for("frame_styles"),
            theme=theme,
            dark_theme=DARK if theme is LIGHT else None,
        )
        body = Body(*self.children, htmx_path=self.attrs.get("htmx_path"))
        return HtmlPage(head, body, lang="en")


class ExampleFrameAttrs(Attrs):
    src: str
    title: str


class ExampleFrame(Component[NoChildren, ExampleFrameAttrs]):
    """A frame around a live example."""

    classes = ["example-frame"]
    styles = style.use(
        lambda theme: {
            ".example-frame": {
                "overflow": "hidden",
                "border": f"{theme.borders.thin} solid {theme.colors.light.darken(1)}",
                "border-radius": theme.rounding.normal,
            },
            ".example-frame iframe": {
                "display": "block",
                "inline-size": "100%",
                "max-inline-size": "none",
                "block-size": "24rem",
                "border": "0",
            },
        }
    )

    @override
    def render(self) -> div:
        # The attribute title could show a tooltip over the whole example.
        return div(
            iframe(
                src=self.attrs["src"], aria_label=self.attrs["title"], loading="lazy"
            )
        )
