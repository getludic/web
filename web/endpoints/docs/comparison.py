from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.html import b
from ludic.web import Request

from web import config
from web.benchmarks import (
    BENCHMARKS,
    COMPARED_LIBRARIES,
    COMPILED,
    HIGHLIGHTS,
    LABELS,
    format_times,
)
from web.charts import Bar, BarChart, ChartGrid
from web.pages import Page

TEMPLATE = """
<section>
  <h2>Team</h2>
  <ul>
    {% for name in names %}
      <li>{{ name }}</li>
    {% endfor %}
  </ul>
  {% if on_call %}
    <p>On call: {{ on_call }}</p>
  {% endif %}
</section>
"""


TDOM_COMPONENT = '''
from string.templatelib import Template

from tdom import html


def Team(names: list[str], on_call: str | None = None) -> Template:
    return t"""
        <section>
          <h2>Team</h2>
          <ul>{[t"<li>{name}</li>" for name in names]}</ul>
          {on_call and t"<p>On call: {on_call}</p>"}
        </section>
    """


html(Team(["Ada", "Bob"], on_call="Ada"))
'''

NUMBERS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")

# The measured libraries that are not in the charts.
OTHER_LIBRARIES = {
    "minijinja": "MiniJinja (written in Rust)",
    "simple_html": "simple-html (compiled to C)",
}


def get_compared_bars(values: dict[str, float], texts: list[str]) -> list[Bar]:
    return [
        Bar(LABELS[name], value, text, highlight=HIGHLIGHTS.get(name))
        for (name, value), text in zip(values.items(), texts, strict=True)
    ]


def get_table_bars() -> list[Bar]:
    times = BENCHMARKS.times_us["table"]
    names = sorted(COMPARED_LIBRARIES, key=times.__getitem__)
    values = {name: times[name] for name in names}
    return get_compared_bars(values, format_times([*values.values()]))


def get_average_bars() -> list[Bar]:
    averages = {name: BENCHMARKS.average(name, "jinja2") for name in COMPARED_LIBRARIES}
    values = dict(sorted(averages.items(), key=lambda item: item[1]))
    return get_compared_bars(values, [f"{value:.1f}×" for value in values.values()])


def get_number(count: int) -> str:
    return NUMBERS[count] if count < len(NUMBERS) else str(count)


def get_faster_libraries() -> str:
    """Say on how many pages the libraries outside of the charts are faster."""
    cases = BENCHMARKS.times_us
    counts = {
        label: sum(BENCHMARKS.ratio(case, name, COMPILED) > 1 for case in cases)
        for name, label in OTHER_LIBRARIES.items()
    }
    parts = [
        f"{label} on {'all ' if count == len(cases) else ''}{get_number(count)}"
        for label, count in counts.items()
        if count
    ]
    return " and ".join(parts) or "none"


def comparison(request: Request) -> Page:
    checks_url = request.url_path_for("docs:checks")
    performance_url = request.url_path_for("docs:performance")
    pages = get_number(len(BENCHMARKS.times_us))
    ratios = [
        BENCHMARKS.ratio(case, "jinja2", COMPILED) for case in BENCHMARKS.times_us
    ]
    fragment = max(BENCHMARKS.times_us["fragment"][name] for name in COMPARED_LIBRARIES)
    not_measured = "" if "tdom" in COMPARED_LIBRARIES else "We have not measured tdom. "
    # The next hundredth of a millisecond.
    fragment_limit = f"{(fragment // 10 + 1) / 100:g} ms"

    return Page(
        H1("Comparison"),
        Paragraph(
            "This page compares Ludic with Jinja2, Django templates, htpy, FastHTML "
            "and tdom. We write Ludic, so we know it better than the others. To keep "
            "this fair, we ran the examples and read the documentation of every "
            "library, and we say what we did not try."
        ),
        H2("At a Glance"),
        Table(
            TableHead("Library", "How you write HTML", "Web framework", "Python"),
            TableRow(
                "Ludic 1.6.0",
                "Python calls and t-strings",
                "Any, with support for Starlette, FastAPI and Django",
                "3.14+, or 3.12+ with Ludic 0.5.x",
            ),
            TableRow(
                Blank(
                    t"{Link('Jinja2', to='https://jinja.palletsprojects.com/')} 3.1.6"
                ),
                "Template files",
                "Any",
                "3.7+",
            ),
            TableRow(
                Blank(
                    t"{
                        Link(
                            'Django templates',
                            to='https://docs.djangoproject.com/en/6.1/topics/templates/',
                        )
                    } 6.1.4"
                ),
                "Template files",
                "Django",
                "3.12+",
            ),
            TableRow(
                Blank(t"{Link('htpy', to='https://htpy.dev/')} 26.12.1"),
                "Python calls, children in []",
                "Any",
                "3.11+",
            ),
            TableRow(
                Blank(t"{Link('FastHTML', to='https://fastht.ml/')} 0.15.16"),
                "Python calls",
                "Its own, built on Starlette",
                "3.11+",
            ),
            TableRow(
                Blank(t"{Link('tdom', to='https://github.com/t-strings/tdom')} 0.1.20"),
                "HTML inside t-strings",
                "Any",
                "3.14+",
            ),
        ),
        Paragraph(
            "These are the newest versions on 28 December 2026. We ran the examples "
            "with them, except for htpy 26.12.0 and FastHTML 0.15.13."
        ),
        H2("Speed"),
        Paragraph(
            t"The charts show how long it takes to render the same content. Ludic "
            t"with {Code('compiled')} is the same code with {
                Link('one decorator', to=f'{performance_url}#how-to-use-it')
            }."
        ),
        ChartGrid(
            BarChart(
                "Time to create and render it, shorter is better.",
                title="Table with 1,000 rows",
                bars=get_table_bars(),
            ),
            BarChart(
                "How many times as long as Jinja2, shorter is better.",
                title=f"Average of all {pages} pages",
                bars=get_average_bars(),
                heading="Compared to Jinja2",
            ),
        ),
        Paragraph(
            t"It depends on the page: Ludic with {Code('compiled')} takes between "
            t"{f'{min(ratios):.1f}'} and {f'{max(ratios):.1f}'} times as long as "
            t"Jinja2, the most on pages made of the components of its catalog, "
            t"because the decorator does not change them. A small fragment takes less "
            t"than {fragment_limit} in every library in the charts, so the difference "
            t"matters for long pages and for many requests."
        ),
        Paragraph(
            t"Not in the charts, but faster than Ludic with {Code('compiled')}: "
            t"{get_faster_libraries()} of the {pages} pages. {not_measured}See "
            t"{Link('all results', to=performance_url)} and {
                Link('how we measured', to=f'{performance_url}#how-we-measured')
            }."
        ),
        H2("The Same Component"),
        Paragraph(
            "A list of names, and a line that is there only if somebody is on call. "
            "All of the versions escape the names and leave out the last line when it "
            "is empty."
        ),
        H3("Ludic"),
        CodeBlock(
            """
            from ludic.html import h2, li, p, section, ul


            def Team(names: list[str], on_call: str | None = None) -> section:
                return section(
                    h2("Team"),
                    ul(li(name) for name in names),
                    p(t"On call: {on_call}") if on_call else None,
                )
            """,
            language="python",
        ),
        H3("htpy"),
        CodeBlock(
            """
            from htpy import Renderable, h2, li, p, section, ul


            def team(names: list[str], on_call: str | None = None) -> Renderable:
                return section[
                    h2["Team"],
                    ul[(li[name] for name in names)],
                    on_call and p[f"On call: {on_call}"],
                ]
            """,
            language="python",
        ),
        H3("FastHTML"),
        CodeBlock(
            """
            from fasthtml.common import H2, Li, P, Section, Ul


            def Team(names: list[str], on_call: str | None = None):
                return Section(
                    H2("Team"),
                    Ul(*[Li(name) for name in names]),
                    P(f"On call: {on_call}") if on_call else None,
                )
            """,
            language="python",
        ),
        H3("Jinja2 and Django Templates"),
        Paragraph("The same file works in both:"),
        CodeBlock(TEMPLATE, language="html"),
        H3("tdom"),
        CodeBlock(TDOM_COMPONENT, language="python"),
        Paragraph(
            t"In another template, the component can also be a tag: "
            t"{Code('<{Team} names={names} />')}."
        ),
        H2("What a Type Checker Reports"),
        Paragraph(
            t"We made the same mistakes in the three libraries where tags are Python "
            t"calls, and ran mypy 2.5.0 and ty 1.5.0. For Ludic, mypy had the {
                Link(
                    'Ludic plugin',
                    to=f'{request.url_path_for("docs:index")}#type-checking',
                )
            }. We did not run pyright."
        ),
        Table(
            TableHead("Mistake", "Ludic", "htpy", "FastHTML"),
            TableRow(
                "Missing argument of your component",
                "mypy, ty",
                "mypy, ty",
                "mypy, ty",
            ),
            TableRow(
                "Wrong type of its argument",
                "mypy, ty",
                "mypy, ty",
                "mypy, ty",
            ),
            TableRow(Blank(t"Child in {Code('br')}"), "mypy, ty", "mypy, ty", "no"),
            TableRow(Blank(t"{Code('href=object()')}"), "mypy, ty", "mypy, ty", "no"),
            TableRow(
                Blank(t"Wrong value: {Code('type="sumbit"')}"), "mypy, ty", "no", "no"
            ),
            TableRow(Blank(t"Unknown attribute: {Code('hrf')}"), "mypy", "no", "no"),
            TableRow(Blank(t"Unknown attribute: {Code('hx_swp')}"), "mypy", "no", "no"),
            TableRow(Blank(t"Typo in {Code('hx_swap="outerHTLM"')}"), "no", "no", "no"),
            TableRow(Blank(t"{Code('div')} inside of {Code('p')}"), "no", "no", "no"),
        ),
        List(
            Item(
                t"{b('Ludic')} finds more mistakes in attributes, but ty does not "
                t"report unknown attributes of HTML elements. If your component is "
                t"a class without {Code('__init__')}, only mypy with the plugin "
                t"checks its attributes. When the code runs, nothing is checked by "
                t"default. The {
                    Link('checks during development', to=checks_url)
                } warn about common mistakes, such as typos in names of attributes."
            ),
            Item(
                t"{b('htpy')} accepts any name of an attribute, so new and custom "
                t"attributes work without a change in the library. It needs no plugin."
            ),
            Item(
                t"{b('FastHTML')} does not declare its types for type checkers, so "
                t"mypy skips the library. With {Code('--follow-untyped-imports')}, and "
                t"in ty, a value of an htmx attribute with a wrong type is reported, "
                t"such as {Code('hx_swap=3')}, but not a typo in a string."
            ),
            Item(
                t"{b('Jinja2 and Django')} templates are files that a type checker "
                t"does not read. A missing variable is empty by default. Jinja2 "
                t"raises an error with {Code('StrictUndefined')}. Linters for "
                t"templates exist, for example {
                    Link('djLint', to='https://github.com/djlint/djLint')
                }."
            ),
            Item(
                t"{b('tdom')} gets one t-string, in which the tags are only text for a "
                t"type checker. mypy checks the arguments of a component if you call "
                t"it, as in {Code('{Team(names)}')}, but not in a tag. tdom itself "
                t"raises an error for tags that do not match and for missing and "
                t"unknown arguments, but not for wrong types, when the template "
                t"renders. {
                    Link('t-linter', to='https://github.com/koxudaxi/t-linter')
                } finds broken tags before that. In an editor it can also check the "
                t"arguments of tdom components, if you turn that on. We did not run it."
            ),
        ),
        H2("Escaping"),
        Table(
            TableHead("Library", "Escapes text", "How you mark trusted HTML"),
            TableRow("Ludic", "By default", Code("Safe(…)")),
            TableRow(
                "Jinja2",
                Blank(
                    t"Only with {Code('autoescape')}, which is off by default. "
                    t"Flask turns it on for HTML files."
                ),
                Code("{{ value|safe }}"),
            ),
            TableRow("Django templates", "By default", Code("{{ value|safe }}")),
            TableRow("htpy", "By default", Code("Markup(…)")),
            TableRow(
                "FastHTML",
                "By default",
                Blank(t"{Code('NotStr(…)')}, {Code('Safe(…)')}"),
            ),
            TableRow(
                "tdom",
                "By default",
                Blank(t"{Code('Markup(…)')}, {Code('{value:safe}')}"),
            ),
        ),
        Paragraph(
            t"In htpy and FastHTML, an f-string with text is safe, because the whole "
            t"string is escaped. In Ludic too, but an element in an f-string is shown "
            t"as text, so sentences with elements need {
                Link('a t-string', to=request.url_path_for('docs:t_strings'))
            }."
        ),
        Paragraph(
            t"Escaping does not check addresses, so htpy, FastHTML and tdom keep "
            t"{Code('href="javascript:…"')}. Ludic writes {Code('unsafe:')} before "
            t"it. In scripts, events and CSS, Ludic writes {
                Link(
                    'the values of a t-string as data',
                    to=request.url_path_for('docs:security'),
                )
            }. In tdom, a value can run as code there. Jinja2 and Django have "
            t"filters for data in scripts, {Code('tojson')} and "
            t"{Code('json_script')}, which work in any template and need no "
            t"t-strings. We read about them and did not compare the results."
        ),
        H2("htmx"),
        Paragraph("Ludic, htpy and FastHTML write htmx attributes the same way:"),
        CodeBlock(
            """
            button("Delete", hx_delete="/people/7")   # Ludic
            button(hx_delete="/people/7")["Delete"]   # htpy
            Button("Delete", hx_delete="/people/7")   # FastHTML
            """,
            language="python",
        ),
        List(
            Item(
                "In template files and in tdom, you write the attributes as in the "
                "documentation of htmx."
            ),
            Item(
                "FastHTML does the most for you. Its app adds htmx to the page and "
                "returns only the fragment when the request comes from htmx."
            ),
            Item(
                "In Ludic and htpy, a part of a page is a function or a class, so an "
                "endpoint can return just that part."
            ),
            Item(
                t"Django 6.0 and newer can render a part of a template, which you "
                t"mark with {Code('{% partialdef %}')}."
            ),
        ),
        H2("When to Choose Which"),
        List(
            Item(
                t"{b('Jinja2')}: people who do not write Python edit the templates, "
                t"you use Flask or another framework that supports it, or you also "
                t"generate something else than HTML."
            ),
            Item(
                t"{b('Django templates')}: you have a Django project. They are part of "
                t"it, and the admin, the forms and many packages for Django use them."
            ),
            Item(
                t"{b('htpy')}: you want HTML in Python with a small library, without a "
                t"plugin, or on Python 3.11 to 3.13. Components are plain functions. "
                t"It can also stream a page while it renders, and render "
                t"asynchronously."
            ),
            Item(
                t"{b('FastHTML')}: you start a new app and want one framework for "
                t"routes, HTML and htmx, with little code."
            ),
            Item(
                t"{b('tdom')}: you want to write real HTML with t-strings, or paste "
                t"HTML that you already have, and it is fine for you that its authors "
                t"call it pre-alpha and may change it without a warning."
            ),
            Item(
                t"{b('Ludic')}: you use mypy and want it to check attributes and "
                t"components, you have Python 3.14, or you want a catalog of "
                t"components with layouts and themes."
            ),
        ),
        Paragraph("Do not choose Ludic when:"),
        List(
            Item(
                "you do not want to use a type checker. The main difference from htpy "
                "and FastHTML is in the mistakes that mypy reports, and ty "
                "reports fewer of them,"
            ),
            Item(
                "you cannot use Python 3.14. Ludic 0.5.x works with Python 3.12 and "
                "3.13, but it does not have the newer features,"
            ),
            Item("designers or other people write your HTML without Python,"),
            Item(
                "you need a large community. Ludic is a small project next to "
                "FastHTML, Django or Jinja2."
            ),
        ),
        Paragraph(
            t"You do not have to replace your templates at once. Ludic elements also "
            t"work {
                Link(
                    'inside of Jinja2 and Django templates',
                    to=f'{request.url_path_for("docs:integrations")}#jinja2',
                )
            }. The documentation of htpy describes the same for htpy."
        ),
        Paragraph(
            t"If something here is wrong or unfair, {
                Link('open an issue', to=f'{config.GITHUB_REPO_URL}/issues')
            } and we will correct it."
        ),
        request=request,
        active_item="docs:comparison",
    )
