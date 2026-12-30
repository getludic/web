import textwrap

from ludic.catalog.headers import H1, H2
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import MessageInfo, Title
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.html import b, span
from ludic.web import Request

from web.pages import Page
from web.plain_elements import (
    EXAMPLES,
    ExampleFrame,
    form_example,
    get_source,
    menu_example,
    search_example,
    text_example,
    whole_page,
)

WHOLE_PAGE = f"""
from ludic.catalog.pages import Body, Head, HtmlPage
from ludic.html import button, h1, main, p, table, tbody, td, th, thead, tr

HtmlPage(
    Head(title="Orders"),
    Body(
{textwrap.indent(get_source(whole_page), " " * 8)}
    ),
    lang="en",
)
"""


def plain_elements(request: Request) -> Page:
    def example(name: str) -> ExampleFrame:
        return ExampleFrame(
            src=request.url_path_for("frame", name=name),
            title=f"Live example: {EXAMPLES[name][1]}",
        )

    def catalog_link(text: str, name: str) -> Link:
        return Link(text, to=request.url_path_for(f"catalog:{name}"))

    styles_url = request.url_path_for("docs:styles")
    themes_url = request.url_path_for("docs:themes")
    return Page(
        H1("Plain Elements"),
        Paragraph(
            t"Elements from {Code('ludic.html')} look finished in an "
            t"{Code('HtmlPage')}, without a class and without CSS. This is a whole "
            t"page with its live result:"
        ),
        CodeBlock(WHOLE_PAGE, language="python", copy_button=True),
        example("page"),
        Paragraph(
            "The colors, fonts and sizes come from the theme, so plain elements look "
            "like the components of the catalog and fit next to them. There is a space "
            "between the elements and around the page. In a large window, texts, "
            "fields and forms stay easy to read, a table is as wide as its content "
            "needs, and a section fills its parent. On a phone, a wide table scrolls "
            "and the page does not."
        ),
        H2("Forms"),
        Paragraph(
            t"Put the field in its label. A {Code('small')}, {Code('p')} or "
            t"{Code('span')} after a field with {Code('aria_invalid="true"')} looks "
            t"like an error:"
        ),
        CodeBlock(get_source(form_example), language="python"),
        example("form"),
        Paragraph(
            t"One {Code('input')} or {Code('select')} without a label and a button "
            t"after it are a row. Give the field a name for screen readers:"
        ),
        CodeBlock(get_source(search_example), language="python"),
        example("search"),
        H2("Menus"),
        Paragraph(
            t"A {Code('nav')} with a list is a row of links. The items wrap when the "
            t"window is narrow:"
        ),
        CodeBlock(get_source(menu_example), language="python"),
        example("menu"),
        H2("Texts"),
        CodeBlock(get_source(text_example), language="python"),
        example("text"),
        H2("Your Own Theme"),
        Paragraph(
            t"Change the {Link('theme', to=themes_url)} to change all elements at "
            t"once. This is the first page of these examples with another theme:"
        ),
        CodeBlock(
            """
            from ludic.styles import themes
            from ludic.styles.types import ColorRange

            themes.set_default_theme(
                themes.LightTheme(
                    name="brand",
                    colors=themes.Colors(
                        primary=ColorRange(["#5b21b6", "#6d28d9", "#ede9fe"]),
                        light=ColorRange(["#c4b5fd", "#ddd6fe", "#ede9fe", "#f5f3ff"]),
                    ),
                    fonts=themes.Fonts(
                        primary="Verdana, sans-serif", secondary="Verdana, sans-serif"
                    ),
                )
            )
            """,
            language="python",
        ),
        example("theme"),
        H2("Your Own CSS"),
        Paragraph(
            t"Your rules win over the look of plain elements, also a short one such as "
            t"{Code('table')}. Only rules in a cascade layer ({Code('@layer')}) do "
            t"not. Where you use {Code('display: flex')} or {Code('grid')}, there is "
            t"only your {Code('gap')} between the elements. See {
                Link('Styles', to=styles_url)
            } for the ways to write CSS, and {
                Link('how to turn the look off', to=f'{styles_url}#turn-it-off')
            }."
        ),
        MessageInfo(
            Title("Elements with your own class"),
            Blank(
                t"An element with a class of your own is a component for Ludic. The "
                t"elements inside keep their look, but only paragraphs and the fields "
                t"of a plain {Code('form')} or {Code('fieldset')} get a space between "
                t"them. Set the other spaces in the styles of your component, or put a "
                t"{Code('Stack')} in it."
            ),
        ),
        H2("Plain Element or Component?"),
        Paragraph(
            "Start with a plain element. Take a component when it does something that "
            "the element cannot do:"
        ),
        Table(
            TableHead("You need", "Use"),
            TableRow(
                "A table, a form, a button, a menu, a quote or code in a text",
                "Plain elements.",
            ),
            TableRow(
                "Columns, a sidebar, boxes next to each other",
                span(t"The {catalog_link('layouts', 'layouts')}."),
            ),
            TableRow(
                "A colored message, a success or a danger button",
                span(
                    t"{catalog_link('Messages', 'messages')} and "
                    t"{catalog_link('buttons', 'buttons')}."
                ),
            ),
            TableRow(
                "Cards or tabs",
                span(
                    t"{Code('ludic.catalog.cards')} and {Code('ludic.catalog.tabs')}."
                ),
            ),
            TableRow(
                "Fields or rows from a class with types",
                span(
                    t"{Code('create_fields')} in {catalog_link('Forms', 'forms')} and "
                    t"{Code('create_rows')} in {catalog_link('Tables', 'tables')}."
                ),
            ),
            TableRow(
                "Highlighted code or headers with a link to themselves",
                span(
                    t"{Code('CodeBlock')} and {Code('H2(..., anchor=True)')} in "
                    t"{catalog_link('Typography', 'typography')}."
                ),
            ),
        ),
        H2("What Has No Look"),
        List(
            Item(
                t"{b('Some elements:')} {Code('dialog')}, {Code('progress')}, "
                t"{Code('meter')} and inputs of the types {Code('range')}, "
                t"{Code('color')} and {Code('file')} look as in the browser."
            ),
            Item(
                t"{b('Pages without HtmlPage:')} it adds the styles, so a page made "
                t"from {Code('html(...)')} has none. {
                    Link(
                        'Load them yourself',
                        to=f'{styles_url}#integration-in-a-page-component',
                    )
                }."
            ),
        ),
        request=request,
        active_item="plain_elements",
    )
