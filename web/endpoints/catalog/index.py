from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.layouts import Cluster
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import (
    Message,
    Title,
)
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b, i
from ludic.web import Request

from web import config
from web.pages import Page

UTILITIES = (
    (("text-align-left", "text-align-center", "text-align-right"), "text-align"),
    (("justify-start", "justify-center", "justify-end"), "justify-content"),
    (
        ("justify-space-between", "justify-space-around", "justify-space-evenly"),
        "justify-content",
    ),
    (("align-start", "align-center", "align-end"), "align-items"),
    (("no-padding", "no-inline-padding", "no-block-padding"), "padding to 0"),
    (("no-margin", "no-inline-margin", "no-block-margin"), "margin to 0"),
    (("no-border",), "no border and no rounded corners"),
    (("no-border-radius",), "no rounded corners"),
)


def index(request: Request) -> Page:
    return Page(
        H1("Catalog"),
        Paragraph(
            t"The {Code('ludic.catalog')} module is a collection of components "
            t"designed to help build applications using the Ludic framework. It "
            t"serves as both a resource for building new web applications and also "
            t"as a showcase of ways to implement components. You can read {
                Link(
                    'the source of all of them',
                    to=f'{config.GITHUB_REPO_URL}/tree/main/ludic/catalog',
                )
            }."
        ),
        Paragraph(
            t"You do not need it for the look of tables, forms, buttons and texts. {
                Link(
                    'Plain elements',
                    to=request.url_path_for('catalog:plain_elements'),
                )
            } have the same one in an {Code('HtmlPage')}. The catalog adds what HTML "
            t"does not have, such as layouts, messages, cards, tabs and fields from a "
            t"class with types."
        ),
        Paragraph(
            t"Each item in the catalog is a reusable component that generates HTML "
            t"code and registers its own CSS styles. {Code('HtmlPage')} adds the "
            t"styles to your pages, as detailed in the "
            t"{Link('Styles', to=request.url_path_for('docs:styles'))} "
            t"section of the documentation. To change the colors, fonts and sizes "
            t"of the components, change the "
            t"{Link('theme', to=request.url_path_for('docs:themes'))} rather than "
            t"their CSS."
        ),
        Paragraph(
            t"The catalog components are like {b('Lego pieces')} you can assemble "
            t"together to build interactive and beautiful {b('HTML documents')} "
            t"with {b('minimalistic')} approach:"
        ),
        List(
            Item(
                "You write HTML in pure Python, so you do not need a template engine "
                "and a type checker can check the attributes you pass to components."
            ),
            Item(
                t"The generated CSS is simple, extensible, and easy to understand. "
                t"The layouts you can use for building your pages are responsive, "
                t"reusable, and robust. They are based on the amazing "
                t"{Link('Every Layout Book', to='https://every-layout.dev/')}."
            ),
        ),
        H2("How Do You Use The Catalog?"),
        Paragraph(
            t"In order for everything to work correctly, the first thing you usually "
            t"need to do is to create a {Code('Page')} component. This component is "
            t"important for two reasons:"
        ),
        List(
            Item(
                "It renders as a valid HTML document with (optionally) HTMX script "
                "loaded;"
            ),
            Item(
                "It links to the CSS styles collected from components in the catalog, "
                "or contains them."
            ),
        ),
        Message(
            Title("How does CSS loading work?"),
            t"The CSS styles for components are loaded when the component is imported "
            t"anywhere in your application. Ludic iterates over all imported "
            t"components and checks if they have any styles defined. Pages from "
            t"{Code('LudicApp')} {
                Link(
                    'link to the styles',
                    to=f'{request.url_path_for("docs:styles")}#linked-styles',
                )
            }, other pages contain them.",
        ),
        Paragraph(
            t"All rendered HTML documents will have this component as a base "
            t"similar to how all HTML pages in template engines like Jinja2 use the "
            t"{i('base')} template."
        ),
        Message(
            Title(
                t"How does a {Code('Page')} component differ from a regular component?"
            ),
            t"The only difference is that it renders as a valid HTML5 document "
            t"starting with the {Code('<!doctype html>')} declaration. You usually "
            t"need only one {Code('Page')} component in the whole application.",
        ),
        Paragraph(
            t"After you are done with setting up your {Code('Page')} component, you "
            t"can use it along with all the other components in the catalog."
        ),
        H3("HtmlPage Component"),
        Paragraph(
            t"This component has already been mentioned throughout the documentation "
            t"and can be used to create your {Code('Page')} component. The "
            t"{Code('HtmlPage')} component is just for convenience so that you can "
            t"quickly start and not worry about how to load e.g. CSS styles or HTMX. "
        ),
        Paragraph(
            t"Here is how you would use the {Code('HtmlPage')} component to "
            t"create your own {Code('Page')} component:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic.attrs import NoAttrs
            from ludic.html import link
            from ludic.catalog.pages import HtmlPage, Head, Body
            from ludic.catalog.layouts import Stack
            from ludic.components import Component
            from ludic.types import AnyChildren

            class Page(Component[AnyChildren, NoAttrs]):
                @override
                def render(self) -> HtmlPage:
                    return HtmlPage(
                        Head(
                            # add custom head elements
                            link(rel="icon", type="image/png", href="..."),

                            # here is a list of the Head's (optional) attributes
                            title="My Page",        # add custom title
                            favicon="favicon.ico",  # add favicon path
                            load_styles=True,       # load registered styles
                            style_plain_elements=True,  # style table, form, ...
                            viewport="width=device-width, initial-scale=1",
                            styles_url="/my.css",   # link to styles you serve
                            htmx_config=...,        # configure HTMX
                        ),
                        Body(
                            # here you can create a base layout where all children of
                            # this Page component will be placed, more about layouts
                            # in the layouts section
                            Stack(*self.children),

                            # here is a list of the Body's (optional) attributes
                            htmx_version="2.0.11",  # loads HTMX script from CDN
                            htmx_path="htmx.js",    # loads HTMX script from a path
                            htmx_enabled=True,      # enable HTMX
                        ),
                        lang="en",                  # language of the page
                    )
            """,
            language="python",
        ),
        Paragraph("Here are the default values:"),
        List(
            Item(Code("load_styles=True")),
            Item(Code("style_plain_elements=True")),
            Item(Code('charset="utf-8"')),
            Item(Code('viewport="width=device-width, initial-scale=1"')),
            Item(Code('htmx_config={"defaultSwapStyle": "outerHTML"}')),
        ),
        Paragraph(
            t"Without {Code('htmx_version')}, {Code('htmx_path')} or "
            t"{Code('htmx_enabled=True')}, the page does not load htmx."
        ),
        Paragraph(
            t"Now that you prepared your {Code('Page')} component, you can use it in "
            t"your code like here:"
        ),
        CodeBlock(
            """
            from ludic.web import LudicApp
            from ludic.catalog.buttons import Button
            from ludic.catalog.headers import H1
            from ludic.catalog.typography import Paragraph

            from your_app.pages import Page

            app = LudicApp()

            @app.get("/")
            def index(request: Request) -> Page:
                return Page(
                    H1("Hello, World!"),
                    Button("Click Me", hx_get=request.url_for("clicked").path),
                )

            @app.get("/clicked")
            def clicked(request: Request) -> Paragraph:
                return Paragraph("You clicked me!")
            """,
            language="python",
        ),
        Paragraph(
            t"The {Code('HtmlPage')} component comes also with default "
            t"{Code('styles')}. In fact, the following list of styles are "
            t"auto-loaded whenever you import anything from the {Code('ludic.catalog')}"
            t" module:"
        ),
        List(
            Item(Code("ludic.catalog.pages")),
            Item(Code("ludic.catalog.layouts")),
        ),
        H2("CSS Utilities"),
        Paragraph(
            t"For small changes of the layout, add one of these classes to any element "
            t"or component with {Code('classes')}:"
        ),
        CodeBlock(
            """
            from ludic.catalog.layouts import Box, Cluster
            from ludic.html import b, span

            Box(
                Cluster(b("Total"), span("$42"), classes=["justify-space-between"]),
                classes=["no-border"],
            )
            """,
            language="python",
        ),
        Table(
            TableHead("Classes", "What they set"),
            *(
                TableRow(Cluster(*map(Code, names), classes=["small"]), effect)
                for names, effect in UTILITIES
            ),
        ),
        Paragraph(
            t"They use {Code('!important')}, so they also override the styles of "
            t"components. They are a part of the page styles and do nothing with "
            t"{Code('Head(load_styles=False)')}. {Code('justify-*')} and "
            t"{Code('align-*')} work only in a flex or grid container, such as "
            t"{Code('Cluster')}."
        ),
        request=request,
        active_item="catalog:index",
    )
