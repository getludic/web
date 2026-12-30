from ludic.catalog.headers import H1, H2
from ludic.catalog.lists import Item, List
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b
from ludic.web import Request

from web import config
from web.benchmarks import BENCHMARKS, COMPILED, HIGHLIGHTS, LABELS, format_times
from web.charts import Bar, BarChart, ChartGrid
from web.pages import Page

SOURCE_URL = f"{config.GITHUB_REPO_URL}/blob/{BENCHMARKS.ludic}/benchmarks"
TREE_URL = f"{config.GITHUB_REPO_URL}/tree/{BENCHMARKS.ludic}"

# The title of each page, what is on it, and what its times depend on.
CASES: dict[str, tuple[str, str, str]] = {
    "fragment": (
        "Small fragment",
        "Two lines of text and a button with htmx attributes.",
        "Almost everything in it is constant, so the decorator has little left to do.",
    ),
    "cards": (
        "20 cards from elements",
        "Nested elements with a few values in each card.",
        "Most of a card is constant HTML, which the decorator writes only once.",
    ),
    "text": (
        "50 paragraphs of text",
        "Paragraphs written as t-strings, each with several values.",
        "Escaping and formatting the values takes most of the time, and the "
        "decorator cannot save that.",
    ),
    "form": (
        "Page with a form",
        "10 fields, one of them a select with 20 options.",
        "A field or an option is mostly values, so there is little constant HTML to "
        "save, and the normal renderer still puts them together.",
    ),
    "catalog": (
        "20 cards from the catalog",
        "The same content as the cards above, but Ludic uses its catalog components "
        "and the others plain HTML.",
        "The decorator does not change components, and Ludic creates each of them in "
        "every render.",
    ),
    "page": (
        "Page with styles",
        "Little content, but all styles of the catalog.",
        "HtmlPage is a component too, so the decorator does not change it, while the "
        "others only insert the finished styles.",
    ),
}


# How the versions are written, and what to install to run the benchmarks.
PACKAGES = {
    "jinja2": ("Jinja2", "jinja2"),
    "minijinja": ("MiniJinja", "minijinja"),
    "django": ("Django", "django"),
    "simple_html": ("simple-html", "simple-html"),
    "htpy": ("htpy", "htpy"),
    "fasthtml": ("FastHTML", "python-fasthtml"),
    "tdom": ("tdom", "tdom"),
}
# Older data do not contain all of them.
PACKAGES = {
    name: package for name, package in PACKAGES.items() if name in BENCHMARKS.versions
}


def get_bars(case: str, slowest: str | None = None) -> list[Bar]:
    """Get the bars from the shortest one, optionally only up to one library."""
    times = BENCHMARKS.times_us[case]
    limit = times[slowest] if slowest else max(times.values())
    names = sorted(
        (name for name in times if times[name] <= limit), key=times.__getitem__
    )
    texts = format_times([times[name] for name in names])
    return [
        Bar(LABELS[name], times[name], text, highlight=HIGHLIGHTS.get(name))
        for name, text in zip(names, texts, strict=True)
    ]


def get_faster(case: str) -> str:
    times = BENCHMARKS.times_us[case]
    names = sorted(times, key=times.__getitem__)
    return ", ".join(LABELS[name] for name in names[: names.index(COMPILED)]) or "none"


def get_slower_than_ludic(case: str) -> str:
    times = BENCHMARKS.times_us[case]
    names = sorted(times, key=times.__getitem__)
    return ", ".join(LABELS[name] for name in names[names.index("ludic") + 1 :])


def performance(request: Request) -> Page:
    versions = ", ".join(
        f"{title} {BENCHMARKS.versions[name]}" for name, (title, _) in PACKAGES.items()
    )
    packages = ",".join(package for _, package in PACKAGES.values())
    slower_cases = ", ".join(
        title.lower()
        for case, (title, _, _) in CASES.items()
        if BENCHMARKS.ratio(case, COMPILED, "jinja2") < 1
    )
    slower_without = sum(
        BENCHMARKS.ratio(case, "ludic", "jinja2") < 1 for case in BENCHMARKS.times_us
    )
    table_time = format_times([BENCHMARKS.times_us["table"][COMPILED]])[0]

    return Page(
        H1("Performance"),
        Paragraph(
            t"Ludic creates Python objects for the elements and turns them into HTML. "
            t"The decorator {Code('compiled')} makes this faster for functions that "
            t"render many times, such as the rows of a long table. With it, a table "
            t"with 1,000 rows renders in {b(table_time)}, which "
            t"{BENCHMARKS.compare('table', COMPILED, 'jinja2')} and "
            t"{BENCHMARKS.compare('table', COMPILED, 'ludic')} without the decorator."
        ),
        Paragraph(
            "This does not hold for every page. All pages that we measured are below, "
            "including those where Ludic is slower than Jinja2. For everything except "
            "speed, see ",
            Link(
                "how these libraries compare",
                to=request.url_path_for("docs:comparison"),
            ),
            ".",
        ),
        Paragraph(
            "These are times of rendering on one computer. A real request also needs "
            "the network and often a database, so it gets faster only by the share "
            "that rendering has in it."
        ),
        H2("A Table with 1,000 Rows"),
        Paragraph(
            t"Each row has 6 columns, a link and a button. These take less time than "
            t"Ludic with {Code('compiled')}: {get_faster('table')}. MiniJinja is "
            t"written in Rust and simple-html is compiled to C with mypyc, while "
            t"Ludic is pure Python, also with the decorator."
        ),
        BarChart(
            "Time to create and render the table, shorter is better. Left out, "
            "because they take longer than Ludic without the decorator: "
            f"{get_slower_than_ludic('table')}. The next chart has them.",
            title="Table with 1,000 rows",
            bars=get_bars("table", slowest="ludic"),
        ),
        BarChart(
            "The same times with all libraries that we measured, on a smaller scale. "
            "Shorter is better.",
            title="Table with 1,000 rows, all libraries",
            bars=get_bars("table"),
        ),
        H2("Other Pages"),
        Paragraph(
            t"Ludic with {Code('compiled')} takes longer than Jinja2 here: "
            t"{slower_cases or 'none'}. Without the decorator, it takes longer in "
            t"{slower_without} of all {len(BENCHMARKS.times_us)} pages. Shorter bars "
            t"are better, and each chart has its own scale."
        ),
        ChartGrid(
            *(
                BarChart(
                    f"{description} Ludic with compiled "
                    f"{BENCHMARKS.compare(case, COMPILED, 'jinja2')}. {reason}",
                    title=title,
                    bars=get_bars(case),
                )
                for case, (title, description, reason) in CASES.items()
            )
        ),
        H2("How to Use It"),
        Paragraph(
            t"Decorate a function that returns an element from {Code('ludic.html')}. "
            t"Ludic 1.4 and older do not have the decorator."
        ),
        CodeBlock(
            """
            from ludic import compiled
            from ludic.html import b, button, table, td, tr


            @compiled
            def PersonRow(id: int, name: str) -> tr:
                return tr(
                    td(b("Name: "), name),
                    td(button("Delete", hx_delete=f"/people/{id}")),
                    id=f"person-{id}",
                )


            people = [(1, "Ada"), (2, "<Bob>")]
            table(*(PersonRow(id, name) for id, name in people)).to_html()
            """,
            language="python",
        ),
        Paragraph(
            t"The constants in the source, such as the tags, {Code('"Name: "')} and "
            t"{Code('"Delete"')}, are turned into HTML once. Everything else is "
            t"evaluated and escaped in every call, so the HTML is the same as without "
            t"the decorator."
        ),
        Paragraph("It helps when:"),
        List(
            Item("the function renders many times, like a row, a list item or a card,"),
            Item("and much of its HTML is constant."),
        ),
        Paragraph("It does not help, or not much, when:"),
        List(
            Item(
                "the page is made of components, including those of the catalog. They "
                "render as usual,"
            ),
            Item("an attribute is a t-string. Write it as an f-string instead,"),
            Item(
                t"you decorate the method {Code('render')} of a component with "
                t"{Code('classes')}. That makes it slower,"
            ),
            Item(
                "the function is inside of another one, which would compile it in "
                "every call. Compiling takes a few milliseconds, so decorate functions "
                "at the top level of a module."
            ),
        ),
        Paragraph(
            t"You get a warning with the reasons if nothing in the function could be "
            t"compiled. {Code('PersonRow.__skipped__')} lists the elements that were "
            t"left out. These are elements with {Code('**attrs')}, for example. "
            t"Nothing is compiled if the source of the function is not available."
        ),
        H2("How We Measured"),
        List(
            Item(
                t"{b('When and where')}: {BENCHMARKS.day}, {BENCHMARKS.computer}, "
                t"Python {BENCHMARKS.python}."
            ),
            Item(
                t"{b('Versions')}: Ludic {Link(BENCHMARKS.ludic, to=TREE_URL)}, "
                t"{versions} and MarkupSafe {BENCHMARKS.versions['handwritten']} for "
                t"the f-strings."
            ),
            Item(
                t"{b('The same work')}: every library renders the same content, which "
                t"the benchmarks check in every run, and escapes the values. Jinja2 "
                t"and Django have autoescape turned on, and their templates are loaded "
                t"before the measurement."
            ),
            Item(
                t"{b('Django')} has the setting {Code('USE_I18N')} turned off, which "
                t"is in its favour. It is on in new projects and makes pages with "
                t"many numbers slower."
            ),
            Item(
                t"{b('The time')} covers creating the elements and turning them into "
                t"a string. It is the shortest of many runs, because other programs "
                t"can only make a run slower."
            ),
            Item(
                t"{b('Repeated')} {BENCHMARKS.runs} times. The results differ by up to "
                t"{f'{BENCHMARKS.largest_difference:.0%}'}, leaving out times under "
                t"1 µs, which are rounded. The charts show the run with the lowest "
                t"times."
            ),
            Item(
                t"{b('The average')} on {
                    Link(
                        'the comparison page',
                        to=f'{request.url_path_for("docs:comparison")}#speed',
                    )
                } is the geometric mean over all pages of how many times as long as "
                t"Jinja2 a library takes, so every page counts the same."
            ),
            Item(
                t"{b('Handwritten f-strings')} put values escaped by MarkupSafe into a "
                t"string. Do not write pages like this, because one forgotten call is "
                t"a security hole. They show how long the work takes without a library."
            ),
        ),
        H2("Run It Yourself"),
        CodeBlock(
            f"""
            git clone https://github.com/getludic/ludic
            cd ludic
            git checkout {BENCHMARKS.ludic}
            uv run --python 3.14 --with ".[full,test]" \\
                --with {packages} \\
                python -m benchmarks
            """,
            language="sh",
        ),
        Paragraph(
            "This installs the current versions of the other libraries, and your "
            "computer is different, so expect other times. Compare the ratios."
        ),
        Paragraph(
            t"Read {Link('how the benchmarks work', to=f'{SOURCE_URL}/README.md')}, "
            t"{Link('the pages in Ludic', to=f'{SOURCE_URL}/ludic_cases.py')} and "
            t"{Link('in the other libraries', to=f'{TREE_URL}/benchmarks/libraries')}. "
            t"If something is unfair to one of them, "
            t"{Link('open an issue', to=f'{config.GITHUB_REPO_URL}/issues')}."
        ),
        request=request,
        active_item="docs:performance",
    )
