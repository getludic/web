"""llms.txt, llms-full.txt and a Markdown version of every documentation page.

See https://llmstxt.org for the format. Coding agents read these files instead
of the HTML pages, so they get the code samples without the live demos.
"""

import importlib
from collections.abc import Awaitable, Callable
from inspect import isawaitable

from ludic.web import LudicApp, Request
from ludic.web.exceptions import NotFoundError
from starlette.responses import PlainTextResponse

from web import config
from web.markdown import to_markdown
from web.navigation import SECTIONS, PageInfo, Section, markdown_path
from web.pages import Page

app = LudicApp()

MARKDOWN = "text/markdown; charset=utf-8"
CACHE_CONTROL = {"Cache-Control": "public, max-age=3600"}

SUMMARY = (
    "Ludic lets you write HTML as typed Python components. The type checker "
    "catches unknown attributes, missing arguments and children of the wrong type "
    "before a page renders. Ludic only renders HTML, so it "
    "fits into Starlette, FastAPI, Django or any other framework, and it pairs "
    "with htmx."
)

RULES = (
    "Ludic 1.x needs Python 3.14+ and mixes text with elements in t-strings: "
    "`p(t\"Hello {b('World')}!\")`. Never put elements into f-strings, only Ludic "
    "0.5.x (Python 3.12 and 3.13) renders them. Attributes with text accept both.",
    'Set `plugins = ["ludic.mypy_plugin"]` for mypy and run mypy after changes. '
    "pyright and ty check the attributes passed to your own component class only "
    "if it defines `__init__`. Use mypy 2.0 or newer: older versions report every "
    "t-string as an error.",
    "Passing mypy does not mean the HTML is valid. Most elements accept any "
    "children, so `p(div())` and `ul(div())` pass, and Ludic does not check types "
    "at runtime. Follow the nesting rules of HTML yourself.",
    "Run the app with `LudicApp(debug=True)` or `python -X dev` during development: "
    "Ludic then warns about typos in the names of attributes, fields without a label "
    "and other common mistakes. In pytest, these warnings are on.",
    "Pass lists and generators as children without `*`: `ul(li(x) for x in items)`. "
    "`None` renders nothing and leaves an attribute out: "
    '`div(p(error) if error else None)`, `a("Home", href="/", aria_current="page" if '
    "active else None)`.",
    "Text children are escaped. Wrap only trusted HTML in `Safe`, never user input.",
    "In JavaScript and CSS, put values into t-strings, never into f-strings: "
    '`on_click=t"greet({name})"`, `script(t"show({data})")`. Pass the value itself, '
    "without `json.dumps`, and mark only your own code from a variable as "
    "`JavaScript(...)`.",
    "The HTTP methods of an `Endpoint` (`get`, `post`, `put`, ...) are "
    "classmethods that usually return `Self`; `render()` builds the HTML.",
    "Read form data with a handler parameter typed `Parser[SomeAttrs]`, in a "
    "`LudicApp` or in FastAPI with `LudicRoute`, and call `.validate()`, which "
    "returns the converted values or raises a `ValidationError`. "
    "Pass its `errors` to `create_fields(data, spec=SomeAttrs, errors=error.errors)` "
    "to show the form again with the messages. "
    "Install `ludic[full]`: without it, a missing field is not an error.",
    "Pass the handler to `request.url_path_for(handler, id=1)` for links and `hx_*` "
    "attributes. `request.url_for` takes the host from the request, which a client "
    "can forge.",
    "Return an `HtmlPage` from `ludic.catalog.pages`: plain elements such as `table`, "
    "`form`, `button` and `nav` look finished in it, without a class and without CSS. "
    "Use the catalog (`layouts`, `messages`, `cards`, `tabs`, `create_fields`) for "
    "what HTML does not have, and change the look through the theme "
    "(`ludic.styles.themes`) rather than with CSS.",
    "In styles, write units (`{'padding': '10px'}`) and names with hyphens "
    "(`background-color`), and `&` for the parent in nested rules: "
    "`{'.card': {'&:hover': {...}}}`.",
)

RESOURCES = (
    (
        "README",
        f"{config.GITHUB_REPO_URL}/blob/main/README.md",
        "Overview, a first example, how to install Ludic, and links.",
    ),
    (
        "Agent skill: ludic",
        f"{config.GITHUB_REPO_URL}/blob/main/skills/ludic/SKILL.md",
        "How to write components, use the catalog, write endpoints, parse forms, "
        "return htmx responses and build safe URLs.",
    ),
    (
        "Examples on GitHub",
        f"{config.GITHUB_REPO_URL}/tree/main/examples",
        "Runnable htmx patterns and Server-Sent Events written with Ludic.",
    ),
)


def html_path(request: Request, section: Section, page: PageInfo) -> str:
    return request.url_path_for(f"{section.name}:{page.name}")


async def render_page(request: Request, section: Section, page: PageInfo) -> Page:
    module = importlib.import_module(f"web.endpoints.{section.name}.{page.name}")
    endpoint: Callable[[Request], Page | Awaitable[Page]] = getattr(module, page.name)
    result = endpoint(request)
    return await result if isawaitable(result) else result


_markdown_cache: dict[tuple[str, str], str] = {}


async def page_markdown(request: Request, section: Section, page: PageInfo) -> str:
    key = (section.name, page.name)
    if key not in _markdown_cache:
        rendered = await render_page(request, section, page)
        url = f"{config.HOME_URL}{html_path(request, section, page)}"
        _markdown_cache[key] = f"{to_markdown(rendered.children)}\nSource: {url}\n"
    return _markdown_cache[key]


@app.get("/llms.txt")
def llms_txt(request: Request) -> PlainTextResponse:
    lines = [
        "# Ludic",
        "",
        f"> {SUMMARY}",
        "",
        "Rules for writing Ludic code:",
        "",
        *(f"- {rule}" for rule in RULES),
    ]
    for section in SECTIONS:
        lines += ["", f"## {section.title}", ""]
        for page in section.pages:
            url = config.HOME_URL + markdown_path(html_path(request, section, page))
            lines.append(f"- [{page.topic}]({url}): {page.description}")
    lines += [
        "",
        "## Optional",
        "",
        f"- [All pages in one file]({config.HOME_URL}/llms-full.txt): The "
        "documentation, catalog and examples above as one Markdown file.",
        *(f"- [{title}]({url}): {text}" for title, url, text in RESOURCES),
    ]
    return PlainTextResponse("\n".join(lines) + "\n", headers=CACHE_CONTROL)


@app.get("/llms-full.txt")
async def llms_full_txt(request: Request) -> PlainTextResponse:
    parts = [f"# Ludic\n\n> {SUMMARY}\n"]
    for section in SECTIONS:
        for page in section.pages:
            parts.append(await page_markdown(request, section, page))
    return PlainTextResponse("\n---\n\n".join(parts), headers=CACHE_CONTROL)


@app.get("/{section_name}/{slug}.md")
async def page_md(request: Request, section_name: str, slug: str) -> PlainTextResponse:
    path = f"/{section_name}/" if slug == "index" else f"/{section_name}/{slug}"
    for section in SECTIONS:
        if section.name != section_name:
            continue
        for page in section.pages:
            if html_path(request, section, page) == path:
                content = await page_markdown(request, section, page)
                return PlainTextResponse(
                    content, media_type=MARKDOWN, headers=CACHE_CONTROL
                )
    raise NotFoundError("Page not found")
