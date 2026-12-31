"""The pages of the documentation, catalog and examples sections.

The menu, the sitemap, the search index, llms.txt, and the title and description
in the head of every page are all built from this list, so a new page needs to be
added only here (and to its router).

The route name of a page is also the name of its module and endpoint function,
e.g. ``docs:getting_started`` is ``web.endpoints.docs.getting_started``.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class PageInfo:
    """A page and the texts that describe it to people, search engines and agents.

    The title is for the menu, where the reader already knows what Ludic is. The
    topic names the content in the words that people search for, so it makes sense
    outside of the site too.
    """

    name: str
    title: str
    topic: str
    description: str

    @property
    def head_title(self) -> str:
        """The title of the HTML document, which search results show."""
        return f"{self.topic} | Ludic"


@dataclass(frozen=True)
class Section:
    name: str
    title: str
    description: str
    pages: tuple[PageInfo, ...]

    @property
    def short_title(self) -> str:
        return "Docs" if self.name == "docs" else self.title


HOME = PageInfo(
    "index",
    "Home",
    "Typed HTML components in pure Python",
    "Write HTML as Python components with t-strings, and let mypy report unknown "
    "attributes and missing arguments. For FastAPI, Django, Starlette and htmx.",
)

SECTIONS: tuple[Section, ...] = (
    Section(
        name="docs",
        title="Documentation",
        description="How to write components and build web apps with Ludic.",
        pages=(
            PageInfo(
                "index",
                "Introduction",
                "Introduction to writing HTML in typed Python",
                "What Ludic is, how to install it, and which mistakes in HTML mypy, "
                "pyright and ty report before a page renders.",
            ),
            PageInfo(
                "getting_started",
                "Getting Started",
                "Create a Python web app with HTML components",
                "Generate a project from a template with uv, run it with Uvicorn and "
                "see what its files are for. Python 3.14, or 3.12+ with Ludic 0.5.",
            ),
            PageInfo(
                "components",
                "Components",
                "HTML components in Python with typed attributes",
                "How to write components with typed attributes and children, put "
                "elements into t-strings and use web components from Python.",
            ),
            PageInfo(
                "t_strings",
                "HTML with t-strings",
                "HTML with t-strings in Python 3.14",
                "How to write HTML with template strings: escaping, attributes, "
                "components inside, when to use an f-string, and tdom and similar "
                "libraries.",
            ),
            PageInfo(
                "security",
                "Values in Code",
                "Prevent XSS in HTML, JavaScript and CSS from Python",
                "How to put user input into scripts, events, CSS, addresses and JSON "
                "with t-strings, so that it cannot run as code, and what is not "
                "covered.",
            ),
            PageInfo(
                "styles",
                "Styles",
                "CSS for HTML components in Python",
                "How to add CSS to a component with the style attribute, the styles "
                "property or the style element, and how pages load and cache it.",
            ),
            PageInfo(
                "themes",
                "Themes",
                "Themes and dark mode for Python web pages",
                "Set the colors, fonts and sizes of an app in one theme, add dark "
                "mode and use the theme in the styles of your own components.",
            ),
            PageInfo(
                "htmx",
                "HTMX Support",
                "htmx with Python components",
                "How to write typed htmx attributes in Python, load htmx in a page, "
                "swap content from an endpoint and send htmx response headers.",
            ),
            PageInfo(
                "web_framework",
                "Web Framework",
                "Python web framework for HTML, built on Starlette",
                "Routes, function and class-based endpoints, query parameters, form "
                "parsers, error handlers and exceptions in an app with LudicApp.",
            ),
            PageInfo(
                "forms",
                "Forms",
                "Forms with validation in Python",
                "Describe a form as a class with types, read it, and show a message "
                "at every wrong field. With htmx, and also without JavaScript.",
            ),
            PageInfo(
                "checks",
                "Checks During Development",
                "Warnings about mistakes in HTML from Python",
                "Every warning of Ludic with the mistake and its repair, and how to "
                "turn the checks on in an app, in pytest and in Django.",
            ),
            PageInfo(
                "integrations",
                "Other Integrations",
                "HTML components in FastAPI, Django and Jinja2",
                "How to return HTML components from FastAPI and Django views, and how "
                "to use them in Jinja2 and Django templates that you already have.",
            ),
            PageInfo(
                "performance",
                "Performance",
                "Benchmark of HTML rendering in Python",
                "Measured times of Ludic, Jinja2, MiniJinja, Django templates, htpy, "
                "FastHTML and others, also where Ludic is slower than Jinja2.",
            ),
            PageInfo(
                "comparison",
                "Comparison",
                "Jinja2, Django, htpy, FastHTML and tdom compared",
                "Compare them with Ludic: speed, the same component, what mypy and ty "
                "report, escaping, htmx, Python versions, and when to choose which.",
            ),
        ),
    ),
    Section(
        name="catalog",
        title="Catalog",
        description="Ready-made components in the ludic.catalog module.",
        pages=(
            PageInfo(
                "plain_elements",
                "Plain Elements",
                "Styled HTML pages in Python without CSS",
                "Tables, forms, buttons, menus and texts from plain HTML elements look "
                "finished without a class and without CSS. With live examples.",
            ),
            PageInfo(
                "index",
                "Basics",
                "Ready-made HTML components for Python",
                "How to use the component catalog: create a base page that loads the "
                "CSS and htmx, put components in it and adjust them with utilities.",
            ),
            PageInfo(
                "layouts",
                "Layouts",
                "Responsive page layouts in Python",
                "Layouts from the Every Layout book as Python components: Stack, Box, "
                "Center, Cluster, Sidebar, Switcher, Cover, Grid and Frame.",
            ),
            PageInfo(
                "typography",
                "Typography",
                "Text, lists and code blocks as Python components",
                "Components for links, paragraphs, lists, key-value pairs, headers "
                "with anchors, and code blocks highlighted with Pygments.",
            ),
            PageInfo(
                "buttons",
                "Buttons",
                "HTML buttons as Python components",
                "Button variants such as primary, success and danger, links that look "
                "like buttons, disabled buttons and three sizes.",
            ),
            PageInfo(
                "messages",
                "Messages",
                "Alert messages as Python components",
                "Message boxes for information, success, warning and danger, with or "
                "without a title.",
            ),
            PageInfo(
                "forms",
                "Forms",
                "HTML forms in Python, also from type annotations",
                "Components for text inputs, selects, text areas and radio buttons, "
                "and experimental form fields generated from an annotated TypedDict.",
            ),
            PageInfo(
                "tables",
                "Tables",
                "HTML tables in Python, also from annotated data",
                "How to write a table with a head and rows, let mypy check their "
                "order, and generate the rows from a list of dictionaries.",
            ),
            PageInfo(
                "loaders",
                "Loaders",
                "LazyLoader, a Python component for loading content",
                "How to use LazyLoader, which shows a placeholder and loads the "
                "content from a URL with htmx after the page renders.",
            ),
        ),
    ),
    Section(
        name="examples",
        title="Examples",
        description="htmx patterns from htmx.org implemented with Ludic.",
        pages=(
            PageInfo(
                "index",
                "Components",
                "Examples of HTML components with CSS in Python",
                "The code of three small components and their styles: a link, a "
                "navigation bar and a search bar.",
            ),
            PageInfo(
                "complex_layout",
                "Complex Layout",
                "Page layout with a sidebar and a grid in Python",
                "The code of a page with a menu, a sidebar, a grid and boxes, composed "
                "from the layout components of the catalog.",
            ),
            PageInfo(
                "bulk_update",
                "Bulk Update",
                "Bulk update of table rows with htmx and Python",
                "How to set several people in a table active or inactive with one form "
                "and show a message with the number of changes.",
            ),
            PageInfo(
                "click_to_edit",
                "Click to Edit",
                "Click to edit with htmx and Python",
                "How to switch the details of a contact to a form, save them with a "
                "PUT request and show the new values without reloading the page.",
            ),
            PageInfo(
                "click_to_load",
                "Click to Load",
                "Load more table rows with htmx and Python",
                "How to load the next page of contacts into a table when the user "
                "clicks a button.",
            ),
            PageInfo(
                "delete_row",
                "Delete Row",
                "Delete a table row with htmx and Python",
                "How to delete a row of a table with a button that asks for "
                "confirmation and sends a DELETE request.",
            ),
            PageInfo(
                "edit_row",
                "Edit Row",
                "Edit a table row inline with htmx and Python",
                "How to turn one row of a table into input fields and save it with a "
                "PUT request, or cancel the change.",
            ),
            PageInfo(
                "form_errors",
                "Form With Errors",
                "Form validation with htmx and Python",
                "How to show a form again with a message at every wrong field. It "
                "works with htmx, and also without JavaScript.",
            ),
            PageInfo(
                "infinite_scroll",
                "Infinite Scroll",
                "Infinite scroll with htmx and Python",
                "How to load the next rows of a table when the user scrolls to the "
                "last one, with the htmx trigger revealed.",
            ),
            PageInfo(
                "inline_validation",
                "Inline Validation",
                "Inline form validation with htmx and Python",
                "How to validate an e-mail field on the server when it changes, before "
                "the user submits the form.",
            ),
            PageInfo(
                "lazy_loading",
                "Lazy Loading",
                "Lazy loading with htmx and Python",
                "How to show a page first and load a slow part of it, such as a large "
                "image, in a second request.",
            ),
            PageInfo(
                "progress_bar",
                "Progress Bar",
                "Progress bar with htmx and Python",
                "How to start a job on the server and show its progress, with a new "
                "request every 600 ms until it finishes.",
            ),
            PageInfo(
                "cascading_selects",
                "FastAPI Example",
                "Cascading selects with htmx and FastAPI",
                "How to fill a select with car models after the user chooses a "
                "manufacturer in another select, in a FastAPI app.",
            ),
        ),
    ),
)


def markdown_path(path: str) -> str:
    """The path of the Markdown version of the page at the given path."""
    return f"{path}index.md" if path.endswith("/") else f"{path}.md"


def get_page(active_item: str | None) -> tuple[Section, PageInfo] | None:
    """Find a page by its route name, e.g. ``docs:getting_started``.

    A name without the section, e.g. ``getting_started``, works too when only
    one section has a page with that name.
    """
    section_name, _, page_name = (active_item or "").rpartition(":")
    found = [
        (section, page)
        for section in SECTIONS
        for page in section.pages
        if page.name == page_name and section_name in ("", section.name)
    ]
    return found[0] if len(found) == 1 else None


def get_section(name: str) -> Section:
    for section in SECTIONS:
        if section.name == name:
            return section
    raise KeyError(name)
