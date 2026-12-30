from ludic.catalog.headers import H1, H2, H3, H4
from ludic.catalog.lists import Item, List, NumberedList
from ludic.catalog.messages import Message, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b, i
from ludic.web import Request

from web.pages import Page


def styles(request: Request) -> Page:
    themes_url = request.url_path_for("docs:themes")
    return Page(
        H1("Styles"),
        H2("Start Without CSS"),
        Paragraph(
            t"Most apps need no CSS at first. In an {Code('HtmlPage')}, plain elements "
            t"such as {Code('table')}, {Code('form')}, {Code('button')} and "
            t"{Code('nav')} look like the components of the catalog, also on a phone "
            t"and on paper. {
                Link(
                    'Plain Elements',
                    to=request.url_path_for('catalog:plain_elements'),
                )
            } has live examples."
        ),
        Paragraph(
            t"To change the colors, fonts and sizes of everything at once, change the "
            t"{Link('theme', to=themes_url)}. Write CSS for the rest. Your rules win "
            t"over the look of plain elements, except for rules in a cascade layer "
            t"({Code('@layer')})."
        ),
        H3("Turn It Off"),
        Paragraph(
            "If you have your own stylesheet for plain elements, turn their look off "
            "for one page or for the whole app. The components of the catalog keep "
            "theirs:"
        ),
        CodeBlock(
            """
            from ludic.catalog.pages import Head
            from ludic.styles.themes import LightTheme, set_default_theme

            # One page
            Head(title="My App", style_plain_elements=False)

            # All pages
            set_default_theme(LightTheme(style_plain_elements=False))
            """,
            language="python",
        ),
        H3("Flex and Grid"),
        Paragraph(
            t"Plain elements have a space between them. Where you use "
            t"{Code('display: flex')} or {Code('grid')}, there is only your "
            t"{Code('gap')}:"
        ),
        CodeBlock(
            """
            from ludic.catalog.pages import Head
            from ludic.html import style

            Head(style({".toolbar": {"display": "flex", "gap": "1rem"}}))
            """,
            language="python",
        ),
        Paragraph(
            t"This works for the styles of components, for {Code('style(...)')} in "
            t"{Code('Head')}, for the attribute {Code('style')}, and for classes with "
            t"{Code('flex')} or {Code('grid')} in the name. Ludic cannot see into a "
            t"CSS file, so take the space away there yourself:"
        ),
        CodeBlock(
            """
            .toolbar { display: flex; gap: 1rem; }
            .toolbar > * { margin: 0; }
            """,
            language="css",
        ),
        H3("With Tailwind CSS"),
        Paragraph(
            t"Tailwind 4 works together with the catalog. Add its script to "
            t"{Code('Head')}, and its classes win over the styles of Ludic:"
        ),
        CodeBlock(
            """
            from ludic.catalog.buttons import ButtonPrimary
            from ludic.catalog.layouts import Box
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.html import script

            HtmlPage(
                Head(script(src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4")),
                Body(
                    Box(ButtonPrimary("Save", class_="bg-red-600 px-8"), class_="p-10")
                ),
            )
            """,
            language="python",
        ),
        Paragraph(
            "The script is meant for development. For production, make a file with the "
            "command line tool of Tailwind and turn it on yourself:"
        ),
        CodeBlock(
            """
            from ludic.catalog.pages import Head
            from ludic.html import link

            Head(link(rel="stylesheet", href="/static/tailwind.css"), tailwind=True)
            """,
            language="python",
        ),
        Paragraph(
            t"Ludic then puts its styles in the layer {Code('components')} of "
            t"Tailwind, after its reset and before its classes. CSS outside of a layer "
            t"is stronger than both, so a reset of your own, such as "
            t"{Code('* { margin: 0 }')}, takes the space from the components. Put it "
            t"in {Code('@layer base { ... }')}."
        ),
        Paragraph(
            t"Tailwind 3 has no layers. Most of its classes work, but some lose, such "
            t"as {Code('bg-red-600')} on a button of the catalog. Its reset takes the "
            t"size from headings and the bullets from lists, so turn it off with "
            t"{Code('corePlugins: { preflight: false }')}."
        ),
        H2("CSS Styling"),
        Paragraph("There are three ways to add CSS to elements and components:"),
        NumberedList(
            Item(t"The {Code('style')} HTML Attribute"),
            Item(t"The {Code('styles')} Class Property"),
            Item(t"The {Code('style')} HTML Element"),
        ),
        H3(t"The {Code('style')} HTML Attribute"),
        Paragraph(
            t"You can directly embed styles within an HTML element using the "
            t"{Code('style')} attribute. Here's an example:"
        ),
        CodeBlock(
            """
            from ludic.styles import CSSProperties
            from ludic.html import form

            form(..., style=CSSProperties(color="#fff"))
            """,
            language="python",
        ),
        List(
            Item(
                t"The {Code('CSSProperties')} class is a {Code('TypedDict')} for "
                t"convenience since type checkers can highlight unknown properties "
                t"and wrong values of properties with a fixed set of values, such as "
                t"{Code('display')}. Other values are plain strings, so "
                t"{Code('color="nonsense"')} passes."
            ),
            Item(
                "You can also use a regular Python dictionary, which might be better "
                "in most cases since CSS properties often contain hyphens:"
            ),
        ),
        CodeBlock(
            """form(..., style={"background-color": "#fff"})""",
            language="python",
        ),
        Paragraph(
            t"When you keep the styles in a variable, annotate it with "
            t"{Code('CSSProperties')}. Without the annotation, type checkers see a "
            t"plain dictionary of strings and report every place that uses it:"
        ),
        CodeBlock(
            """
            from ludic.html import td
            from ludic.styles import CSSProperties

            WRAP: CSSProperties = {"white-space": "pre-wrap"}

            td("text", style=WRAP)
            """,
            language="python",
        ),
        Paragraph(
            t"You probably want to take the color from the "
            t"{Link('theme', to=themes_url)}:"
        ),
        CodeBlock(
            """form(..., style={"background-color": theme.colors.white})""",
            language="python",
        ),
        H3(t"The {Code('styles')} Class Property"),
        Paragraph(
            t"Define CSS properties within your component using the {Code('styles')} "
            t"class property. Example:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic.attrs import ButtonAttrs
            from ludic.html import button
            from ludic.components import ComponentStrict


            class Button(ComponentStrict[str, ButtonAttrs]):
                classes = ["btn"]
                styles = {
                    "button.btn": {
                        "background-color": "#fab",
                        "font-size": "16px",
                    }
                }

                @override
                def render(self) -> button:
                    return button(self.children[0], **self.attrs_for(button))
            """,
            language="python",
        ),
        Message(
            Title(t"Notice the {Code('classes')} attribute"),
            t"The {Code('classes')} attribute contains the list of classes that will ",
            "be applied to the component when rendered (they will be appended if ",
            t"there are any other classes specified by the {Code('class_')} ",
            "attribute).",
        ),
        Paragraph(
            t"In this case, you need to make sure you collect and render the styles. "
            t"See {Link('Collecting The Styles', to='#collecting-the-styles')} and "
            t"{
                Link(
                    'Integration In a Page Component',
                    to='#integration-in-a-page-component',
                )
            }."
        ),
        Paragraph(
            t"Again, you probably want to take the colors from the "
            t"{Link('theme', to=themes_url)}:"
        ),
        CodeBlock(
            """
            from ludic.html import style


            class Button(ComponentStrict[str, ButtonAttrs]):
                classes = ["btn"]
                styles = style.use(lambda theme:{
                    "button.btn": {
                        "color": theme.colors.primary,
                    }
                })
                ...
            """,
            language="python",
        ),
        H4("Nested Rules"),
        Paragraph(
            t"Rules can be nested as in CSS and SCSS. {Code('&')} is the selector "
            t"around, commas separate selectors, and {Code('@media')} can be inside "
            t"of a selector:"
        ),
        CodeBlock(
            """
            from ludic.attrs import GlobalAttrs
            from ludic.components import Component
            from ludic.types import AnyChildren


            class Card(Component[AnyChildren, GlobalAttrs]):
                classes = ["card"]
                styles = {
                    ".card": {
                        "&": {"padding": "2rem"},
                        "&:hover": {"background-color": "#eee"},
                        "h2, h3": {"margin": "0"},
                        "@media (max-width: 40em)": {
                            "&": {"padding": "1rem"},
                        },
                    }
                }
                ...
            """,
            language="python",
        ),
        CodeBlock(
            """
            .card { padding: 2rem; }
            .card:hover { background-color: #eee; }
            .card h2, .card h3 { margin: 0; }
            @media (max-width: 40em) { .card { padding: 1rem; } }
            """,
            language="css",
        ),
        List(
            Item(
                t"The rules have the order of your code. If two of them are equally "
                t"strong, the later one wins."
            ),
            Item(
                t"{Code('":hover"')} without {Code('&')} is for the elements inside, "
                t"as in {Code('.card :hover')}. Ludic {
                    Link(
                        'warns about it',
                        to=f'{request.url_path_for("docs:checks")}#stylewarning',
                    )
                }."
            ),
            Item(
                t"Properties can also be next to nested rules, without their own "
                t"{Code('"&"')}. It gives the same CSS, but mypy reports it, because "
                t"the type of a dictionary cannot describe both."
            ),
        ),
        H4("Collecting The Styles"),
        List(
            Item(
                Paragraph(
                    b("Load Styles: "),
                    t"Use the {Code('style.load()')} method to gather styles from all ",
                    t"components in your project. This generates a {Code('<style>')} ",
                    "element:",
                ),
                CodeBlock(
                    """
                    from ludic.html import style

                    styles = style.load()
                    """,
                    language="python",
                ),
                Paragraph(
                    t"The {Code('styles')} variable now renders as a {Code('<style>')}",
                    " element with the content similar to this:",
                ),
                CodeBlock(
                    """
                    <style>
                        button.btn { background-color: #fab; font-size: 16px; }
                    </style>
                    """,
                    language="html",
                ),
                Paragraph(
                    t"You can also pass {Code('style.load(cache=True)')} to cache "
                    t"the styles."
                ),
            ),
            Item(
                Paragraph(
                    b("Targeted Loading: "),
                    t"For more control, use {Code('style.from_components(...)')} to ",
                    "load styles from specific components:",
                ),
                CodeBlock(
                    """
                    from ludic.html import style

                    from your_app.components import Button, Form

                    styles = style.from_components(Button, Form)
                    """,
                    language="python",
                ),
            ),
        ),
        H4("Integration In a Page Component"),
        Paragraph(
            "You need to load the styles and render them in an HTML document. "
            "There are two options how to do that:"
        ),
        NumberedList(
            Item(
                t"Use the {Code('ludic.catalog.pages.HtmlPage')} component which adds "
                t"the styles automatically."
            ),
            Item(
                t"Create a new {i('Page')} component and use the "
                t"{Code('style.load()')} method manually."
            ),
        ),
        Paragraph(
            t"The first method is described in the {
                Link(
                    'catalog section',
                    to=f'{request.url_for("catalog:index").path}#htmlpage-component',
                )
            } "
            t"of the documentation. Here is the second method: "
        ),
        CodeBlock(
            """
            from typing import override

            from ludic.attrs import NoAttrs
            from ludic.html import body, head, html, meta, style, title
            from ludic.components import Component
            from ludic.types import AnyChildren


            class Page(Component[AnyChildren, NoAttrs]):
                @override
                def render(self) -> html:
                    return html(
                        head(
                            title("My App"),
                            meta(charset="utf-8"),
                            meta(
                                name="viewport",
                                content="width=device-width, initial-scale=1",
                            ),
                            style.load(cache=True),
                        ),
                        body(*self.children),
                        lang="en",
                    )
            """,
            language="python",
        ),
        H4("Linked Styles"),
        Paragraph(
            t"Pages with {Code('HtmlPage')} returned from {Code('LudicApp')} do not "
            t"contain the styles. They link to them, so browsers download the styles "
            t"only once. The app serves them itself, you do not have to set up "
            t"anything:"
        ),
        CodeBlock(
            """
            <link rel="stylesheet" href="/_ludic/styles/light-441e806fe21efbf1.css" blocking="render">
            """,  # noqa: E501
            language="html",
        ),
        Paragraph("Check these things in your project:"),
        List(
            Item(
                t"Everyone who can see a page must be able to open "
                t"{Code('/_ludic/styles/')}, also through a proxy or a middleware that "
                t"requires a login."
            ),
            Item(t"A Content-Security-Policy must allow {Code("style-src 'self'")}."),
            Item("If you export pages to files, export the linked styles too."),
        ),
        Paragraph(
            t"{Code('LudicApp(link_styles=False)')} puts the styles in every page "
            t"instead. Use it for the first deployment of Ludic 1.5 if old and new "
            t"processes run side by side. {Code('Head(styles_url="")')} does the same "
            t"for one page."
        ),
        Paragraph(
            "Some pages contain the styles anyway: with a theme created with "
            "arguments that is not the default one, with components imported after the "
            "start of the app, and in an app mounted in FastAPI or Starlette."
        ),
        H4("Linked Styles In Other Frameworks"),
        Paragraph(
            t"In FastAPI, Django and other frameworks, pages contain the styles. To "
            t"link to them, serve them yourself and pass the URL to {Code('Head')}. "
            t"This is an example for FastAPI:"
        ),
        CodeBlock(
            """
            from fastapi import FastAPI, Request, Response
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.catalog.typography import Paragraph
            from ludic.contrib.fastapi import LudicRoute
            from ludic.styles import format_styles, from_loaded
            from ludic.styles.themes import DarkTheme, LightTheme

            THEMES = {"light": LightTheme(), "dark": DarkTheme()}

            app = FastAPI()
            app.router.route_class = LudicRoute


            @app.get("/styles.css")
            def styles(theme: str = "light") -> Response:
                return Response(
                    format_styles(from_loaded(theme=THEMES.get(theme))),
                    media_type="text/css",
                    headers={"Cache-Control": "max-age=3600"},
                )


            @app.get("/")
            def index(request: Request) -> HtmlPage:
                return HtmlPage(
                    Head(title="My App", styles_url=request.url_for("styles").path),
                    Body(Paragraph("Hello!")),
                )
            """,
            language="python",
        ),
        Paragraph(
            t"Ludic adds the name of the theme and a hash of the styles to the URL, so "
            t"browsers download them again when they change. {Code('THEMES')} must "
            t"contain every theme that your pages use."
        ),
        H4("Caching The Styles"),
        Paragraph(
            t"If your own {i('Page')} component calls {Code('style.load')}, pass "
            t"{Code('cache=True')}. Ludic then collects the styles only for the first "
            t"page. {Code('HtmlPage')} does this for you."
        ),
        H3(t"The {Code('style')} HTML Element"),
        Paragraph(
            t"You can also directly embed styles within a {Code('Page')} component "
            t"using the {Code('style')} element. Here's an example:"
        ),
        CodeBlock(
            """
            from ludic.html import style

            style(
                {
                    "a": {
                        "text-decoration": "none",
                        "color": "red",
                    },
                    "a:hover": {
                        "color": "blue",
                        "text-decoration": "underline",
                    },
                }
            )
            """,
            language="python",
        ),
        Paragraph(t"A function gets the {Link('theme', to=themes_url)} of the page:"),
        CodeBlock(
            """style(lambda theme: {"a": {"color": theme.colors.primary}})""",
            language="python",
        ),
        Paragraph("It is also possible to pass raw CSS styles as a string:"),
        CodeBlock(
            '''
            from ludic.html import style

            style("""
            .button {
                padding: 3px 10px;
                font-size: 12px;
                border-radius: 3px;
                border: 1px solid #e1e4e8;
            }
            """)
            ''',
            language="python",
        ),
        request=request,
        active_item="styles",
    )
