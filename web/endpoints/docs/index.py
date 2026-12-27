from typing import Self, override

from ludic.attrs import Attrs
from ludic.catalog.buttons import ButtonDanger, ButtonSuccess
from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.layouts import Box, Cluster
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import MessageInfo
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b
from ludic.web import Endpoint, Request

from web import config
from web.components import Badge, Quote
from web.pages import Page


def index(request: Request) -> Page:
    return Page(
        Cluster(
            Badge(
                url="https://github.com/getludic/ludic/actions",
                img_url="https://github.com/getludic/ludic/actions/workflows/test.yaml/badge.svg",
                title="Tests Status",
            ),
            Badge(
                url="https://codecov.io/gh/getludic/ludic",
                img_url="https://codecov.io/gh/getludic/ludic/graph/badge.svg?token=BBDNJWHMGX",
                title="Code Coverage",
            ),
            Badge(
                url="https://www.python.org/downloads/release/python-3140/",
                img_url="https://img.shields.io/badge/Python-3.14%2B-blue.svg",
                title="Python 3.14+",
            ),
            Badge(
                url="https://mypy-lang.org/",
                img_url="https://www.mypy-lang.org/static/mypy_badge.svg",
                title="Checked with mypy",
            ),
            Badge(
                url=config.DISCORD_INVITE_URL,
                img_url="https://img.shields.io/badge/discord-ludic-black",
                title="Discord Server",
            ),
            classes=["small"],
        ),
        H1("Introduction"),
        Quote(
            "I've just composed my first PageLayout component and I have no words!",
            source="Igor Davydenko",
        ),
        Paragraph(
            t"Ludic lets you write HTML as typed Python components. Your type checker "
            t"catches unknown attributes, missing arguments and children of the wrong "
            t"type before a page ever renders. At its core Ludic only "
            t"renders HTML, so it fits into the web framework you already use, and it "
            t"pairs naturally with {Link('htmx', to='https://htmx.org/')}."
        ),
        CodeBlock(
            """
            from typing import override

            from ludic import Attrs, Component
            from ludic.html import a, b, p


            class LinkAttrs(Attrs):
                to: str


            class Link(Component[str, LinkAttrs]):
                @override
                def render(self) -> a:
                    return a(*self.children, href=self.attrs["to"])


            p(t"Hello {b('Stranger')}! Click {Link('here', to='/home')}.").to_html()
            # <p>Hello <b>Stranger</b>! Click <a href="/home">here</a>.</p>
            """,
            language="python",
        ),
        Paragraph(
            "Many markup mistakes are type errors. This is what ",
            Link("mypy", to="https://mypy-lang.org/"),
            " reports with the ",
            Link("Ludic plugin", to="#type-checking"),
            ":",
        ),
        CodeBlock(
            """
            br("Hello, World!")
            # error: Argument 1 to "br" has incompatible type "str"; expected "Never"

            div("Test", href="test")
            # error: Unexpected keyword argument "href" for "div"

            button("Save", type="sumbit")
            # error: Argument "type" to "button" has incompatible type
            #        "Literal['sumbit']";
            #        expected "Literal['submit', 'reset', 'button']"

            Link("here", too="/home")
            # error: Unexpected keyword argument "too" for "Link"; did you mean "to"?

            Link(div("here"), to="/home")
            # error: Argument 1 to "Link" has incompatible type "div"; expected "str"

            Link("here")
            # error: Missing named argument "to" for "Link"
            """,
            language="python",
        ),
        Paragraph(
            t"This is not a full HTML validator. Attributes are typed for each "
            t"element, but most elements accept any children, so mypy does not "
            t"report {Code('p(div())')} or {Code('ul(div())')}. Only some elements "
            t"limit their children: {Code('br')} and {Code('img')} accept none, "
            t"{Code('title')} and {Code('textarea')} only text, {Code('ul')} and "
            t"{Code('table')} only elements, and {Code('html')} a {Code('head')} "
            t"followed by a {Code('body')}. Your own components accept the types you "
            t"declare. Ludic does not check any of this at runtime."
        ),
        H2("Features"),
        List(
            Item(
                t"{b('Type-guided HTML')}: every element has typed attributes, and "
                t"some also limit their children"
            ),
            Item(
                t"{b('Components')} in pure Python, composed like in "
                t"{Link('React', to='https://react.dev/')}"
            ),
            Item(
                t"Mix markup and text with Python 3.14 {b('t-strings')} "
                t"(template strings)"
            ),
            Item(
                t"Text is {b('escaped by default')}, trusted markup is marked "
                t"explicitly with {Code('Safe')}"
            ),
            Item(
                t"Typed {b('</> htmx')} attributes, so dynamic pages need almost no "
                t"JavaScript"
            ),
            Item(
                t"Works with {b('Starlette')}, {b('FastAPI')} and {b('Django')}, or "
                t"with no framework at all"
            ),
            Item(t"Typed CSS for your components with {b('Themes')}"),
            Item(
                t"Simple, responsive layouts adopted from the {b('Every Layout Book')}"
            ),
        ),
        H2("Comparison"),
        Paragraph(
            "Here is how Ludic compares to other ways of producing HTML in Python, "
            "as of December 2026:"
        ),
        Table(
            TableHead(
                "Feature",
                "Ludic",
                Link("htpy", to="https://htpy.dev/"),
                Link("FastHTML", to="https://fastht.ml/"),
                Link("tdom", to="https://github.com/t-strings/tdom"),
                Link("Jinja2", to="https://jinja.palletsprojects.com/"),
            ),
            TableRow(
                "How you write HTML",
                "Python calls and t-strings",
                "Python calls, children in []",
                "Python calls",
                "HTML inside t-strings",
                "Template files",
            ),
            TableRow(
                "Attributes a type checker verifies",
                "Names and values, per element",
                "Values, against one type for all attributes",
                "Values of htmx attributes",
                "None",
                "None",
            ),
            TableRow(
                "Children a type checker verifies",
                "Void, text-only and some container elements, your components",
                "Void elements",
                "None",
                "None",
                "None",
            ),
            TableRow(
                "Web framework",
                "Optional: Starlette, FastAPI, Django or none",
                "Any",
                "Its own, built on Starlette",
                "Any",
                "Any",
            ),
            TableRow(
                "Python",
                "3.14+ (3.12+ with 0.5.x)",
                "3.11+",
                "3.11+",
                "3.14+",
                "3.7+",
            ),
        ),
        Paragraph("The others are a better fit in some cases:"),
        List(
            Item(
                t"{b('htpy')} supports older Python versions and needs no type "
                t"checker plugin. Components are plain functions, so a type checker "
                t"verifies their arguments too."
            ),
            Item(
                t"{b('FastHTML')} is a complete web framework rather than a library "
                t"you add to one."
            ),
            Item(
                t"{b('tdom')} lets you write real HTML syntax instead of Python calls. "
                t"Its authors describe it as pre-alpha."
            ),
            Item(
                t"{b('Jinja2')} keeps templates in files that people who do not write "
                t"Python can edit."
            ),
        ),
        H2("Quick Example"),
        Paragraph(
            t"Here is a simple re-implementation of an example from "
            t"{
                Link(
                    'Reflex',
                    to=(
                        'https://reflex.dev/docs/getting-started/introduction/'
                        '#an-example:-make-it-count'
                    ),
                )
            } (although only for natural numbers):"
        ),
        Box(Counter(number=0)),
        Paragraph("The counter can be included on any page like here:"),
        CodeBlock(
            """
            from typing import override

            from ludic.html import b
            from ludic.web import Endpoint, LudicApp, Request
            from ludic.catalog.buttons import ButtonDanger, ButtonSuccess
            from ludic.catalog.layouts import Box, Cluster

            app = LudicApp()

            @app.get("/")
            def index(request: Request) -> Box:
                return Box(Counter(0))
            """,
            language="python",
        ),
        Paragraph(
            t"Note that the {Code('Box')} is just a component wrapping the buttons "
            t"and the number to make it nicely framed. You can read more about the "
            t"{Code('Box')} in the {
                b(Link('Layouts', to=(request.url_for('catalog:layouts').path)))
            } section later. Anyway, the {Code('Counter')} component is the part "
            t"that is more interesting: "
        ),
        CodeBlock(
            """
            @app.get("/counter/{number:int}")
            def Counter(number: int) -> Cluster:
                return Cluster(
                    ButtonDanger(
                        "Decrement",
                        disabled=number <= 0,
                        hx_get=app.url_path_for("Counter", number=max(0, number - 1)),
                        hx_target="#counter",
                    ),
                    b(number, style={"font-size": "2em"}),
                    ButtonSuccess(
                        "Increment",
                        hx_get=app.url_path_for("Counter", number=number + 1),
                        hx_target="#counter",
                    ),
                    id="counter",
                )
            """,
            language="python",
        ),
        H2("Requirements"),
        Paragraph("Python 3.14+"),
        MessageInfo(
            t"{b('Note')}: Ludic 0.5.x supports Python 3.12+ with f-strings. "
            t"For Python 3.12 or 3.13, use Ludic 0.5.x and f-strings instead of "
            t"t-strings.",
        ),
        H2("Installation"),
        Paragraph("The core package renders HTML and has a single dependency:"),
        CodeBlock("pip install ludic"),
        Paragraph(
            t"The following command also installs the web framework built on "
            t"Starlette, form parsing and code highlighting. "
            t"If you want to use FastAPI or Django, check the {
                Link(
                    'Other Integrations guide',
                    to=request.url_path_for('docs:integrations'),
                )
            }:"
        ),
        CodeBlock('pip install "ludic[full]"'),
        Paragraph(
            t"You can also use the {
                Link('cookiecutter', to='https://github.com/cookiecutter/cookiecutter')
            } "
            t"template to quickly create a new project, using {
                Link('UV', to='https://docs.astral.sh/uv/')
            } you can do that with only one "
            t"command:"
        ),
        CodeBlock("uvx cookiecutter gh:getludic/template"),
        Paragraph(
            "For more information on how to get started, check the ",
            Link(
                "Getting Started guide", to=request.url_path_for("docs:getting_started")
            ),
            ".",
        ),
        H3("Type Checking"),
        Paragraph(
            t"Elements from {Code('ludic.html')} are checked by plain type hints. "
            t"To also check the attributes of your own components, enable the mypy "
            t"plugin in {Code('pyproject.toml')}:"
        ),
        CodeBlock(
            """
            [tool.mypy]
            plugins = ["ludic.mypy_plugin"]
            """,
            language="toml",
        ),
        Paragraph(
            "mypy supports t-strings since version 2.0. Older versions report "
            "every t-string as an error."
        ),
        Paragraph(
            t"{Link('pyright', to='https://microsoft.github.io/pyright/')}, which "
            t"also powers Pylance in VS Code, and "
            t"{Link('ty', to='https://docs.astral.sh/ty/')} work without "
            t"configuration. They have no plugins, so they report less. Only mypy "
            t"with the plugin reports all of these mistakes:"
        ),
        Table(
            TableHead("Mistake", "mypy with the plugin", "pyright", "ty"),
            TableRow("Child of a type that is not accepted", "Yes", "Yes", "Yes"),
            TableRow("Wrong value of an attribute", "Yes", "Yes", "Yes"),
            TableRow("Unknown attribute", "Yes", "Yes", "No"),
            TableRow("Missing attribute of a component", "Yes", "Yes", "Yes"),
            TableRow("Attributes of your own components", "Yes", "Partly", "Partly"),
        ),
        Paragraph(
            t"Pyright and ty check the attributes of a component only if it defines "
            t"{Code('__init__')}. The catalog components do. To get the same for your "
            t"own component, add it too:"
        ),
        CodeBlock(
            """
            from typing import Unpack


            class Link(Component[str, LinkAttrs]):
                def __init__(self, *children: str, **attrs: Unpack[LinkAttrs]) -> None:
                    super().__init__(*children, **attrs)
            """,
            language="python",
        ),
        Paragraph(
            t"ty accepts unknown attributes, such as "
            t"{Code('div("Test", href="test")')}, because a {Code('TypedDict')} may "
            t"contain more keys than it declares. To make ty report them for your "
            t"own component, use a closed {Code('TypedDict')} for its attributes:"
        ),
        CodeBlock(
            """
            from typing_extensions import TypedDict


            class LinkAttrs(TypedDict, closed=True):
                to: str
            """,
            language="python",
        ),
        H2("Integrations"),
        Paragraph(
            "Here is a list of integrations and a link to the guide on how to get "
            "started:",
        ),
        List(
            Link("Starlette", to=f"{request.url_path_for('docs:web_framework')}"),
            Link("FastAPI", to=f"{request.url_path_for('docs:integrations')}#fastapi"),
            Link("Django", to=f"{request.url_path_for('docs:integrations')}#django"),
        ),
        H2("Contributing"),
        Paragraph(
            "Any contributions to the framework are warmly welcome! Your help will "
            "make it a better resource for the community. If you're ready to "
            "contribute, read the ",
            Link(
                "contribution guide on GitHub",
                to=f"{config.GITHUB_REPO_URL}/blob/main/CONTRIBUTING.md",
            ),
            ".",
        ),
        List(
            Item(
                Link("GitHub Issues", to=f"{config.GITHUB_REPO_URL}/issues"),
                " – If you encounter a bug, please report it here.",
            ),
            Item(
                Link(
                    "GitHub Discussions",
                    to=f"{config.GITHUB_REPO_URL}/discussions",
                ),
                " – To request a new feature, this is the best place to initiate the "
                "discussion.",
            ),
            Item(
                Link("Discord", to=config.DISCORD_INVITE_URL),
                " – Join our Discord server for support, sharing ideas, and receiving "
                "assistance.",
            ),
        ),
        request=request,
        active_item="docs:index",
        title="Ludic - Documentation",
    )


class CounterAttrs(Attrs):
    number: int


class Counter(Endpoint[CounterAttrs]):
    @classmethod
    def get(cls, number: int) -> Self:
        return cls(number=number)

    @override
    def render(self) -> Cluster:
        return Cluster(
            ButtonDanger(
                "Decrement",
                disabled=self.attrs["number"] <= 0,
                hx_get=self.url_for(
                    "docs:Counter", number=max(0, self.attrs["number"] - 1)
                ).path,
                hx_target="#counter",
                hx_disabled_elt="this",
            ),
            b(
                self.attrs["number"],
                style={"font-size": self.theme.fonts.size * 2},
            ),
            ButtonSuccess(
                "Increment",
                hx_get=self.url_for(
                    "docs:Counter", number=self.attrs["number"] + 1
                ).path,
                hx_target="#counter",
                hx_disabled_elt="this",
            ),
            id="counter",
            classes=["centered"],
        )
