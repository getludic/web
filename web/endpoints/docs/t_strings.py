from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import MessageInfo, MessageWarning, Title
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.html import b
from ludic.web import Request

from web.pages import Page


def t_strings(request: Request) -> Page:
    components_url = request.url_path_for("docs:components")
    comparison_url = request.url_path_for("docs:comparison")
    return Page(
        H1("HTML with t-strings"),
        Paragraph(
            t"Python 3.14 has {
                Link(
                    'template strings',
                    to='https://docs.python.org/3/library/string.templatelib.html',
                )
            }, or t-strings. They look like f-strings, but the result is not a "
            t"string. It is a {Code('Template')}, which keeps the text and the values "
            t"apart:"
        ),
        CodeBlock(
            """
            name = "<Bob>"

            f"Hello {name}!"
            # 'Hello <Bob>!'

            t"Hello {name}!"
            # Template(strings=('Hello ', '!'),
            #          interpolations=(Interpolation('<Bob>', 'name', None, ''),))
            """,
            language="python",
        ),
        Paragraph(
            "A library can therefore escape the values and leave the text as it is. "
            "Python itself does not turn a t-string into HTML, so you need a library "
            "for that. There are two approaches:"
        ),
        List(
            Item(
                t"{b('Tags are Python objects')}, and the t-string has the text "
                t"between them. Ludic works this way: "
                t"{Code('p(t"Hello {b(name)}!")')}"
            ),
            Item(
                t"{b('Tags are text')} inside of the t-string, and a library reads "
                t"them. For example tdom: "
                t"{Code('html(t"<p>Hello <b>{name}</b>!</p>")')}"
            ),
        ),
        Paragraph(
            t"This page starts with Ludic and then describes {
                Link('the other approach', to='#tags-as-text')
            }."
        ),
        H2("Elements and Other Values"),
        Paragraph(
            "Elements stay elements. Any other value becomes text and is escaped:"
        ),
        CodeBlock(
            """
            from ludic.html import b, p

            name = "<script>alert(1)</script>"

            p(t"Hello {b("Ada")}!").to_html()
            # <p>Hello <b>Ada</b>!</p>

            p(t"Hello {name}!").to_html()
            # <p>Hello &lt;script&gt;alert(1)&lt;/script&gt;!</p>
            """,
            language="python",
        ),
        Paragraph(
            "The text of the t-string is escaped too. Tags that you write there are "
            "shown to the reader as text:"
        ),
        CodeBlock(
            """
            p(t"Hello <b>Ada</b>!").to_html()
            # <p>Hello &lt;b&gt;Ada&lt;/b&gt;!</p>
            """,
            language="python",
        ),
        Paragraph("These cases can surprise you:"),
        List(
            Item(
                t"{b('Lists')} and generators show their items: "
                t"{Code('ul(t"{(li(name) for name in names)}")')}. A dictionary and a "
                t"set are shown as text."
            ),
            Item(
                t"{b('None')} shows nothing between tags. In an attribute, as in "
                t"{Code('title=t"{value}"')}, it becomes the text {Code('None')}. Use "
                t"{Code('{value or ""}')} there."
            ),
            Item(
                t"{b('Formatting')} works for values, as in {Code('{price:.2f}')}, but "
                t"not for elements. Write {Code('{b(t"{price:.2f}")}')}, because "
                t"{Code('{b(price):.2f}')} raises an error."
            ),
            Item(
                t"{b('Conversions')} always create text: {Code('{b(name)!s}')} shows "
                t"the tags."
            ),
            Item(
                t"{b('Children')}: a t-string with an element gives several "
                t"children, not one. In a catalog component such as "
                t"{Code('TableRow')}, each of them becomes a cell. Wrap the "
                t"t-string in {Code('Blank')} to keep it together."
            ),
            Item(
                t"{b('Trusted HTML')}, for example from a Markdown library, needs "
                t"{Code('Safe')} from {Code('ludic.types')}. Never use it for input "
                t"of a user."
            ),
        ),
        MessageInfo(
            Title("Scripts, styles and addresses"),
            Blank(
                t"Escaping stops a value from creating tags. In JavaScript and CSS, "
                t"Ludic writes a value of a t-string as data, and an address with "
                t"{Code('javascript:')} does not run. {
                    Link('Values in Code', to=request.url_path_for('docs:security'))
                } says what is not covered."
            ),
        ),
        H2("t-strings in Attributes"),
        Paragraph("Attributes with text accept t-strings, htmx attributes too:"),
        CodeBlock(
            """
            from ludic.html import a, button

            a("Ada", href=t"/people/{person_id}").to_html()
            # <a href="/people/7">Ada</a>

            button("Delete", hx_delete=t"/people/{person_id}").to_html()
            # <button hx-delete="/people/7">Delete</button>
            """,
            language="python",
        ),
        Paragraph(
            t"Quotes and tags in the values are escaped. An f-string does the same "
            t"job here, because an attribute cannot contain elements. Only in "
            t"attributes with code, such as {Code('on_click')}, always write a "
            t"t-string: an f-string lets a value of a user run as code. Type checkers "
            t"accept only a string in {Code('style')}, in the list "
            t"{Code('classes')} and in attributes with a fixed set of values, such as "
            t"{Code('type')} of a button. "
            t"{
                Link(
                    'Attributes of your own components',
                    to=f'{components_url}#t-strings-in-attributes',
                )
            } accept t-strings if you declare it."
        ),
        H2("Components Inside of a t-string"),
        Paragraph(
            "A component is an object like any other element, so it can be in the "
            "middle of a sentence:"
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


            p(t"Hello {b("Ada")}, read {Link("the guide", to="/docs")}.").to_html()
            # <p>Hello <b>Ada</b>, read <a href="/docs">the guide</a>.</p>
            """,
            language="python",
        ),
        Paragraph(
            t"The part in braces is normal Python code, so mypy checks it. The "
            t"attributes of a class like {Code('Link')} need the {
                Link(
                    'Ludic plugin',
                    to=f'{request.url_path_for("docs:index")}#type-checking',
                )
            }. Mistakes in HTML elements are reported without it:"
        ),
        CodeBlock(
            """
            p(t"Hello {a(name, hrf="/")}")
            # error: Unexpected keyword argument "hrf" for "a"; did you mean "href"?

            p(t"Hello {br(name)}")
            # error: Argument 1 to "br" has incompatible type "str"; expected "Never"
            """,
            language="python",
        ),
        Paragraph("A t-string can be inside of another one, also as an optional part:"),
        CodeBlock(
            """
            greeting = t"Hello {b("Ada")}"
            p(t"{greeting}{t", you are an admin" if is_admin else ""}.").to_html()
            # <p>Hello <b>Ada</b>, you are an admin.</p>
            """,
            language="python",
        ),
        Paragraph(
            t"A t-string alone has no method {Code('to_html')}. If you do not want a "
            t"tag around it, use {Code('Blank')} from {Code('ludic.elements')}: "
            t"{Code('Blank(t"Hello {b(name)}")')}."
        ),
        H2("Where You Still Need an f-string"),
        MessageWarning(
            Title("Never put elements into an f-string"),
            Blank(
                t"An f-string turns the element into text first, and Ludic then "
                t"escapes it. {Code('p(f"Hello {b(name)}")')} shows the tags to "
                t"the reader."
            ),
        ),
        Paragraph("An f-string or a normal string is right for:"),
        List(
            Item(
                t"{b('code that needs a str')}, such as log messages, headers, file "
                t"names or functions of other libraries. A t-string is not a string "
                t"and has no string methods,"
            ),
            Item(
                t"{b('styles and classes')}: {Code('style={"width": f"{done}%"}')} and "
                t"{Code('classes=[f"level-{level}"]')},"
            ),
            Item(
                t"{b('attributes in functions with the decorator')} {
                    Link('compiled', to=request.url_path_for('docs:performance'))
                }, which cannot prepare elements whose attribute is a t-string."
            ),
        ),
        Paragraph(
            t"Python does not join the two kinds. {Code('t"Hello " f"{name}"')} is a "
            t"syntax error, and {Code('t"Hello " + name')} raises "
            t"{Code('TypeError')}."
        ),
        H2("Python 3.12 and 3.13"),
        Paragraph(
            "These versions do not have t-strings. Use Ludic 0.5.x there, which reads "
            "elements from f-strings:"
        ),
        CodeBlock(
            """
            p(f"Hello {b("Ada")}!").to_html()  # Ludic 0.5.x only
            # <p>Hello <b>Ada</b>!</p>
            """,
            language="python",
        ),
        Paragraph(
            t"Outside of request handlers of the Ludic web framework, wrap this code "
            t"in {Code('with BaseElement.formatter:')}, otherwise the elements stay "
            t"in memory. After an upgrade to Python 3.14 and Ludic 1.x, change the "
            t"{Code('f')} to {Code('t')} wherever the string has an element inside. {
                Link(
                    'Getting Started',
                    to=request.url_path_for('docs:getting_started'),
                )
            } shows how to create a project for these versions."
        ),
        H2("Tags as Text Inside of a t-string", id="tags-as-text"),
        Paragraph(
            "In these libraries you write HTML as you know it. We ran tdom, "
            "html-tstring and thtml-tstring on 29 December 2026. We did not run htmpl "
            "and safehtml, only read their documentation and code. All of them need "
            "Python 3.14."
        ),
        Table(
            TableHead("Library", "What it does", "Components"),
            TableRow(
                Blank(t"{Link('tdom', to='https://github.com/t-strings/tdom')} 0.1.20"),
                "Renders HTML and SVG, with helpers for class, style, data and aria. "
                "Its authors call it pre-alpha.",
                "Functions or classes in the tag: <{Card} title='…'>",
            ),
            TableRow(
                Blank(
                    t"{
                        Link(
                            'html-tstring',
                            to='https://github.com/koxudaxi/tstring-html',
                        )
                    } 0.3.0"
                ),
                "Parses the HTML with a parser written in Rust, then inserts the "
                "escaped values. A t-string inside of another one needs its "
                "function html.",
                "No",
            ),
            TableRow(
                Blank(
                    t"{
                        Link(
                            'thtml-tstring',
                            to='https://github.com/koxudaxi/tstring-html',
                        )
                    } 0.3.0"
                ),
                "Adds components to html-tstring.",
                "Tags with a capital letter: <Card title='…'>",
            ),
            TableRow(
                Blank(t"{Link('htmpl', to='https://github.com/rmyers/htmpl')} 0.4.3"),
                "Builds pages for FastAPI on top of tdom. Marked as alpha.",
                "Names of custom elements: <custom-layout>",
            ),
            TableRow(
                Blank(
                    t"{Link('safehtml', to='https://pypi.org/project/safehtml/')} 1.0.1"
                ),
                "One function that escapes every value. It does not read the tags.",
                "No",
            ),
        ),
        H3("An Example in tdom"),
        Paragraph(
            t"From the {
                Link('README of tdom', to='https://github.com/t-strings/tdom#readme')
            }:"
        ),
        CodeBlock(
            """
            fruits = ["Apple", "Banana", "Cherry"]
            fruit_list = html(t"<ul>{[t'<li>{fruit}</li>' for fruit in fruits]}</ul>")
            assert fruit_list == "<ul><li>Apple</li><li>Banana</li><li>Cherry</li></ul>"
            """,
            language="python",
        ),
        Paragraph("The same list in Ludic:"),
        CodeBlock(
            """
            fruits = ["Apple", "Banana", "Cherry"]
            fruit_list = ul(li(fruit) for fruit in fruits).to_html()
            assert fruit_list == "<ul><li>Apple</li><li>Banana</li><li>Cherry</li></ul>"
            """,
            language="python",
        ),
        H3("What Is Better There"),
        List(
            Item(
                "You write real HTML. People who know HTML can read it without "
                "learning names of Python functions."
            ),
            Item(
                t"tdom takes most HTML that you paste from another page. You have to "
                t"add the end tags that HTML lets you leave out, such as "
                t"{Code('</li>')}, and double the braces in scripts and styles. "
                t"html-tstring and thtml-tstring also need {Code('<br/>')} instead "
                t"of {Code('<br>')}, and the same for {Code('img')} and "
                t"{Code('input')}."
            ),
            Item(
                "A lot of markup with little logic is easier to read, because there "
                "are no parentheses and commas."
            ),
            Item(
                t"An optional part is shorter in tdom: "
                t"{Code('{is_admin and t"<b>Admin</b>"}')} shows nothing if it is "
                t"false. In Ludic, that shows {Code('False')}, so you write "
                t"{Code('{b("Admin") if is_admin else None}')}."
            ),
            Item(
                t"Attributes have the names from HTML, such as {Code('class')}, "
                t"{Code('for')} and, in tdom, {Code('@click')}. Ludic needs "
                t"{Code('class_')}, {Code('for_')} and {Code('attrs')}. tdom also "
                t"turns classes on and off with a dictionary, "
                t"{Code('{"active": is_active}')}, which Ludic cannot."
            ),
            Item(
                "All three raise an error when the template renders and its tags do "
                "not match."
            ),
            Item(
                t"There is a tool for the tags too: {
                    Link('t-linter', to='https://github.com/koxudaxi/t-linter')
                } finds mistakes such as a tag that is not closed, before you run "
                t"the code. In an editor it can also check the arguments of tdom "
                t"components, if you turn that on. We did not run it."
            ),
        ),
        H3("What Is Better in Ludic"),
        List(
            Item(
                t"Tags, attributes and components are Python, so the type checker sees "
                t"them. Tags inside of a t-string are only text for it. With tdom, "
                t"mypy checks the arguments of a component if you call it, as in "
                t"{Code('{Card(title="Ada")}')}, but not in a tag, as in "
                t"{Code('<{Card} title="Ada" />')}."
            ),
            Item(
                "You cannot forget to close a tag, and your editor can complete, "
                "rename and find elements and components like other Python code."
            ),
            Item(
                "An element is an object, and a test can look at its attributes and "
                "children. You can pass a t-string around too, but the tags in it "
                "are only text."
            ),
            Item(
                t"It comes with a {
                    Link('catalog', to=request.url_path_for('catalog:index'))
                } of components, typed htmx attributes and support for Starlette, "
                t"FastAPI and Django."
            ),
            Item(
                t"A value in an attribute with code, such as {Code('onclick')}, is "
                t"only escaped by all three, so it can run as code. In a "
                t"{Code('<script>')}, tdom does the same, and the other two do not "
                t"accept a value. Ludic writes it as {
                    Link('data', to=request.url_path_for('docs:security'))
                }. In {Code('href')}, tdom keeps {Code('javascript:')}, and the "
                t"other two raise an error."
            ),
        ),
        Paragraph(
            t"If you mostly write markup, try the libraries above. If you build many "
            t"small components with arguments, try Ludic. We also compare {
                Link(
                    'Ludic with Jinja2, Django, htpy, FastHTML and tdom',
                    to=comparison_url,
                )
            }."
        ),
        request=request,
        active_item="docs:t_strings",
    )
