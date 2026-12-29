from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import Message, MessageWarning, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b, i
from ludic.web import Request

from web.pages import Page


def components(request: Request) -> Page:
    return Page(
        H1("Components"),
        Paragraph(
            "In Ludic, you can create components similar to React components. "
            "These components don't have anything like a state similar to React, "
            "but they do consist of children and attributes."
        ),
        H2("Key Concepts"),
        List(
            Item(
                t"{b('Components')}: a component is a reusable chunk of code that "
                t"defines a piece of your user interface. Think of it like a blueprint "
                t"for an HTML element, but more powerful."
            ),
            Item(
                t"{b('Elements')}: these represent the individual HTML tags (like "
                t"{Code('<a>')}, {Code('<div>')}, {Code('<h1>')}, etc.) that make up "
                t"the structure of your page."
            ),
            Item(
                t"{b('Attributes')}: These help define the properties on your "
                t"components and elements. They let you modify things like a link's "
                t"destination, text color, or an element's size."
            ),
            Item(
                t"{b('Hierarchy')}: Components can contain other components or "
                t"elements, creating a tree-like structure."
            ),
            Item(
                t"{b('Types')}: Components declare the types of their children and "
                t"attributes, so a type checker can report calls that do not match."
            ),
        ),
        H2("Types of Components"),
        List(
            Item(
                t"{b('Regular')}: These accept any number of children of the type "
                t"you declare. Use {Code('AnyChildren')} to accept everything."
            ),
            Item(
                t"{b('Strict')}: These declare the type of each child and their "
                t"order, for example a table that needs a head and a body."
            ),
        ),
        H2("Regular Components"),
        Paragraph(
            t"Let's break down a simplified version of the {Code('Link')} component:"
        ),
        CodeBlock(
            """
            from typing import override
            from ludic import Attrs, Component

            class LinkAttrs(Attrs):
                to: str

            class Link(Component[str, LinkAttrs]):
                @override
                def render(self):
                    return a(
                        *self.children,
                        href=self.attrs["to"],
                        style={"color": "#abc"},
                    )
            """,
            language="python",
        ),
        List(
            Item(
                t"{i('HTML Rendering')}: This component renders as the following HTML "
                t"element:",
                List(Item(Code('<a href="..." style="color:#abc">...</a>'))),
            ),
            Item(
                t"{i('Type Hints')}: {Code('Component[str, LinkAttrs]')} tells the "
                t"type checker what the component accepts:",
                List(
                    Item(t"{i('str')}: All children of the component must be strings"),
                    Item(
                        t"{i('LinkAttrs')}: The {Code('to')} attribute is required "
                        t"and must be a string"
                    ),
                ),
            ),
            Item(
                t"{i('Attributes')}: {Code('LinkAttrs')} inherits from "
                t"{Code('Attrs')}, which is a {Code('TypedDict')} "
                t"(a dictionary with defined types for its keys)",
            ),
        ),
        Paragraph("The component would be instantiated like this:"),
        CodeBlock('Link("here", to="https://example.org")', language="python"),
        Paragraph(
            t"mypy with the {
                Link(
                    'Ludic plugin',
                    to=f'{request.url_for("docs:index").path}#type-checking',
                )
            } reports missing and unknown attributes and values or children of the "
            t"wrong type. Ludic itself does not check the types when your code runs."
        ),
        H3("Multiple Children"),
        Paragraph(
            t"The current definition doesn't limit the number of children. "
            t"This means you could technically pass multiple strings "
            t"({Code('Link("a", "b")')}). To create a stricter component, inherit "
            t"from {Code('ComponentStrict')}: This subclass of Component allows for "
            t"finer control over children. More about this in the next section."
        ),
        H2("Strict Components"),
        Paragraph(
            t"Strict components offer more precise control over the types and "
            t"structures of their children compared to regular components. Let's "
            t"illustrate this with a simplified {Code('Table')} component:"
        ),
        CodeBlock(
            """
            from ludic.attrs import GlobalAttrs
            from ludic.html import thead, tbody, tr

            class TableHead(ComponentStrict[tr, GlobalAttrs]):
                @override
                def render(self) -> thead:
                    return thead(*self.children, **self.attrs)

            class TableBody(ComponentStrict[*tuple[tr, ...], GlobalAttrs]):
                @override
                def render(self) -> tbody:
                    return tbody(*self.children, **self.attrs)

            class Table(ComponentStrict[TableHead, TableBody, GlobalAttrs]):
                @override
                def render(self) -> table:
                    return table(
                        self.children[0],
                        self.children[1],
                        **self.attrs,
                    )
            """,
            language="python",
        ),
        b("Explanation"),
        List(
            Item(
                t"{i('Strictness')}: With {Code('ComponentStrict')} you declare the "
                t"exact types and order of children, which the type checker verifies."
            ),
            Item(
                t"{i('Table Structure')}:",
                List(
                    Item(
                        t"{Code('Table')}: Expects precisely two children: a "
                        t"{Code('TableHead')} followed by a {Code('TableBody')}."
                    ),
                    Item(
                        t"{Code('TableHead')}: Accepts only a single {Code('tr')} "
                        t"(table row) element as its child."
                    ),
                    Item(
                        t"{Code('TableBody')}: Accepts a variable number of "
                        t"{Code('tr')} elements as children."
                    ),
                ),
            ),
            Item(
                t"{i('Type Hints')}: The {Code('*tuple[tr, ...]')} syntax indicates "
                t"that {Code('TableBody')} accepts zero or more tr elements."
            ),
        ),
        b("Valid Usage (Passes Type Checking)"),
        CodeBlock(
            """
            Table(
                TableHead(tr(...)),  # Table head with a single row
                TableBody(tr(...), tr(...))  # Table body with multiple rows
            )
            """,
            language="python",
        ),
        b("Invalid Usage (Reported by mypy)"),
        CodeBlock(
            """
            Table(TableBody(tr(...)), TableHead(tr(...)))
            # error: Argument 1 to "Table" has incompatible type "TableBody";
            #        expected "TableHead"
            # error: Argument 2 to "Table" has incompatible type "TableHead";
            #        expected "TableBody"
            """,
            language="python",
        ),
        b("What Is Not Checked"),
        List(
            Item(
                "The check applies only to the direct children of the component. "
                "Most HTML elements accept any children, so what you put deeper in "
                "the tree is mostly not checked."
            ),
            Item(
                "Nothing is checked at runtime. A table with swapped children still "
                "renders, only the type checker reports it."
            ),
            Item(
                t"The {
                    Link(
                        'Table component from the catalog',
                        to=f'{request.url_for("catalog:tables").path}'
                        '#checking-the-order',
                    )
                } is generic, so its order is checked only if you write the types in "
                t"square brackets."
            ),
        ),
        H2("Children"),
        H3("Lists and Loops"),
        Paragraph(
            "A child can be a list, a tuple, a generator or another iterator. Ludic "
            "renders its items:"
        ),
        CodeBlock(
            """
            names = ["Ann", "Bob"]

            ul(li(name) for name in names)
            ul([li("Ann"), li("Bob")])
            ul(map(li, names))
            # <ul><li>Ann</li><li>Bob</li></ul>

            ul(li("Everybody"), (li(name) for name in names))
            # <ul><li>Everybody</li><li>Ann</li><li>Bob</li></ul>
            """,
            language="python",
        ),
        Paragraph(
            t"You do not have to unpack a list with {Code('*')}, but it still works. "
            t"The items replace the list, so {Code('self.children')} of a component "
            t"has the items and not the list. {Code('TableRow("Ann", ["a", "b"])')} "
            t"has three cells."
        ),
        Paragraph(
            t"A dictionary, a set and a string stay one child. To show the source of a "
            t"list, write {Code('str(names)')}."
        ),
        H3("Nothing"),
        Paragraph(
            t"{Code('None')} renders nothing, so you can write a condition right among "
            t"the children:"
        ),
        CodeBlock(
            """
            div(name, p(error) if error else None)
            """,
            language="python",
        ),
        List(
            Item(
                t"{Code('False')} is shown as a word, because "
                t"{Code('td(user.is_active)')} can be right."
            ),
            Item(
                t"In a table, {Code('None')} is an empty cell: "
                t"{Code('TableRow("Ann", None, 5)')} has three cells. For type "
                t"checkers, write {Code('""')} there."
            ),
            Item(
                t"{Code('None')} stays in {Code('self.children')}, so type checkers do "
                t"not accept it among the children of your own components."
            ),
        ),
        H3("Components That Take Pairs"),
        Paragraph(
            t"If a tuple or a list is one child of your component, inherit from "
            t"{Code('ComponentStrict')}. It does not replace the tuple with its items, "
            t"because the position of each child has a meaning there:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic.attrs import NoAttrs
            from ludic.components import ComponentStrict
            from ludic.html import a, li, ul

            class Menu(ComponentStrict[*tuple[tuple[str, str], ...], NoAttrs]):
                @override
                def render(self) -> ul:
                    return ul(li(a(text, href=url)) for text, url in self.children)

            Menu(("Home", "/"), ("Docs", "/docs"))
            """,
            language="python",
        ),
        H2("Attributes"),
        Paragraph(
            t"To let type checkers verify the attributes of your component, define "
            t"them in a subclass of the {Code('Attrs')} class. Here's how:"
        ),
        CodeBlock(
            """
            from typing import NotRequired
            from ludic.attrs import Attrs

            class PersonAttrs(Attrs):
                id: str
                name: str
                is_active: NotRequired[bool]
            """,
            language="python",
        ),
        b(t"Understanding {Code('Attrs')} and {Code('TypedDict')}"),
        List(
            Item(
                t"The {Code('Attrs')} class is built upon Python's {Code('TypedDict')} "
                t"concept (see {
                    Link('PEP-589', to='https://peps.python.org/pep-0589/')
                } for details). This provides type hints for dictionary-like data "
                t"structures."
            ),
        ),
        H3("Controlling Required Attributes"),
        Paragraph(
            t"In the above case, all attributes except for {Code('is_active')} are "
            t"required. If you want to make all attributes NOT required by default, "
            t"you can pass the {Code('total=False')} keyword argument to the class "
            t"definition:"
        ),
        CodeBlock(
            """
            from typing import Required
            from ludic.attrs import Attrs

            class PersonAttrs(Attrs, total=False):
                id: Required[str]
                name: str
                is_active: bool
            """,
            language="python",
        ),
        Paragraph(
            t"In this case, all attributes are optional except for the {Code('id')} "
            t"attribute."
        ),
        Message(
            Title(
                t"The {Code('Attrs')} declaration is an information for type checkers"
            ),
            t"The {Code('Attrs')} class just provides typing information for static "
            t"type checkers. Your code will work even if you pass key-word arguments "
            t"to components without declaring them first. During development, Ludic "
            t"can warn about them, see {
                Link('Unknown Attributes', to='#unknown-attributes')
            }.",
        ),
        Paragraph(
            t"All attributes can also subclass from other classes, for example, you "
            t"can extend the attributes for the {Code('<button>')} HTML element:"
        ),
        CodeBlock(
            """
            from ludic.attrs import TdAttrs

            class TableCellAttrs(TdAttrs):
                is_numeric: bool
            """,
            language="python",
        ),
        Paragraph(
            t"When implementing the component's {Code('render()')} method, you might "
            t"find the {Code('attrs_for(...)')} helper useful too:"
        ),
        CodeBlock(
            """
            class TableCell(ComponentStrict[str, TableCellAttrs]):
                @override
                def render(self) -> td:
                    return td(self.children[0], **self.attrs_for(td))
            """,
            language="python",
        ),
        Paragraph(
            t"The method passes only the attributes registered for the {Code('<td>')} "
            t"element."
        ),
        H3("Unknown Attributes"),
        Paragraph(
            "During development, Ludic can warn about attributes that a component does "
            "not have:"
        ),
        CodeBlock(
            """
            app.py:23: UnknownAttributeWarning: Badge got an unknown attribute 'sicne'. Did you mean 'since'?
            """,  # noqa: E501
        ),
        Paragraph(
            t"Turn it on with {Code('LudicApp(debug=True)')} or "
            t"{Code('python -X dev')}. In pytest, it is on. {
                Link(
                    'Checks During Development',
                    to=request.url_path_for('docs:checks'),
                )
            } has all warnings, and how to make your tests fail on them."
        ),
        H3("Pre-defined Attributes"),
        Paragraph(
            t"The {Code('ludic.attrs')} module contains many attribute definitions "
            t"that you can reuse in your components, here are the most used ones:"
        ),
        List(
            Item(
                t"{Code('HtmlAttrs')} – Global HTML attributes available in all "
                t"elements",
                List(
                    Item(
                        t"The {Code('class')} and {Code('for')} attributes have the "
                        t"aliases {Code('class_')} and {Code('for_')}"
                    )
                ),
            ),
            Item(
                t"{Code('EventAttrs')} – Event HTML attributes like "
                t"{Code('on_click')}, {Code('on_key')}, and so on."
            ),
            Item(
                t"{Code('HtmxAttrs')} – All {
                    Link('HTMX attributes', to='https://htmx.org/reference/')
                } available.",
                List(
                    Item(
                        t"All HTMX attributes have aliases with an underscore, e.g. "
                        t"{Code('hx_target')}"
                    )
                ),
            ),
            Item(
                t"{Code('GlobalAttrs')} subclasses {Code('HtmlAttrs')}, "
                t"{Code('EventAttrs')}, and {Code('HtmxAttrs')}"
            ),
            Item(
                t"{Code('[HtmlElementName]Attrs')} – e.g. {Code('ButtonAttrs')}, "
                t"{Code('TdAttrs')}, and so on."
            ),
        ),
        H2("HTML Elements"),
        Paragraph(
            t"All available HTML elements can be found in the {Code('ludic.html')} "
            t"module. The corresponding attributes are located in the {
                Code('ludic.attrs')
            } module."
        ),
        H3("Rendering"),
        Paragraph(
            t"To check how an element or component instance renders in HTML, you can "
            t"use the {Code('.to_html()')} method:"
        ),
        CodeBlock(
            """
            p("click ", Link("here", to="https://example.com")).to_html()
            '<p>click <a href="https://example.com">here</a></p>'
            """,
            language="python",
        ),
        Paragraph("Any string is automatically HTML escaped:"),
        CodeBlock(
            """
            p("<script>alert('Hello world')</script>").to_html()
            "<p>&lt;script&gt;alert('Hello world')&lt;/script&gt;</p>"
            """,
            language="python",
        ),
        H3("Values of Attributes"),
        Paragraph("Ludic writes the values as browsers and htmx expect them:"),
        CodeBlock(
            """
            from ludic.html import button, img, input

            input(required=True, disabled=False)
            # <input required="required">

            img(src="cat.png", draggable=False)
            # <img src="cat.png" draggable="false">

            button("Menu", aria_expanded=False)
            # <button aria-expanded="false">Menu</button>

            button("Like", hx_post="/like", hx_vals={"id": 5})
            # <button hx-post="/like" hx-vals="{&quot;id&quot;: 5}">Like</button>
            """,
            language="python",
        ),
        List(
            Item(
                t"{Code('False')} leaves an attribute out. For {Code('draggable')}, "
                t"{Code('spellcheck')}, {Code('contenteditable')}, "
                t"{Code('aria_expanded')}, {Code('aria_pressed')}, "
                t"{Code('aria_checked')} and {Code('aria_selected')}, it is the text "
                t"{Code('false')}, because there a missing attribute means something "
                t"else."
            ),
            Item(
                t"{Code('False')} also leaves out attributes of htmx. Only "
                t"{Code('hx_boost')}, {Code('hx_history')}, {Code('hx_push_url')}, "
                t"{Code('hx_replace_url')} and {Code('hx_validate')} are written as "
                t"{Code('false')}, because htmx knows it there."
            ),
            Item(
                t"{Code('hx_vals')} and {Code('hx_headers')} take a dictionary and "
                t"write it as JSON."
            ),
            Item(
                t"{Code('aria_current="page"')} marks the link to the current page in "
                t"a navigation. {Code('Link')} accepts it, and {Code('NavItem')} adds "
                t"it with {Code('active=True')}."
            ),
        ),
        Paragraph(
            t"{Code('None')} leaves any attribute out. Use it for an attribute that is "
            t"there only sometimes:"
        ),
        CodeBlock(
            """
            a("Home", href="/", aria_current="page" if active else None)
            """,
            language="python",
        ),
        Paragraph(
            t"You do not need {Code('**({"aria_current": "page"} if active else {})')} "
            t"for this. Type checkers accept {Code('None')} for every optional "
            t"attribute of the elements in {Code('ludic.html')} and of the catalog. "
            t"Your own components accept only what you declare, for example "
            t"{Code('note: NotRequired[str | None]')}."
        ),
        H3("Dataset Attributes"),
        Paragraph(
            t"Ludic supports HTML {Code('data-*')} attributes through the special "
            t"{Code('dataset')} attribute. This feature allows you to add custom data "
            t"attributes to HTML elements. Type checkers verify that the values are "
            t"strings, numbers or booleans, but not the names."
        ),
        CodeBlock(
            """
            from ludic.html import div

            # Using dataset attribute
            element = div("Content", dataset={"user-id": "123", "category": "primary"})

            # Renders as:
            # <div data-user-id="123" data-category="primary">Content</div>
            """,
            language="python",
        ),
        b("Key Features:"),
        List(
            Item(
                t"{i('Automatic conversion')}: The {Code('dataset')} dictionary keys "
                t"are automatically prefixed with {Code('data-')} in the HTML output."
            ),
            Item(
                t"{i('Hyphen handling')}: Underscores in dataset keys are converted to "
                t"hyphens in HTML: {Code('user_id')} becomes {Code('data-user-id')}."
            ),
            Item(
                t"{i('Escaping')}: Values are automatically converted to strings "
                t"and escaped for HTML."
            ),
        ),
        b("Common Use Cases:"),
        List(
            Item("JavaScript integration: storing data for client-side scripts"),
            Item("CSS styling: using data attributes as selectors"),
            Item("HTMX integration: passing data for dynamic behavior"),
            Item("Testing: adding data attributes for test selectors"),
        ),
        CodeBlock(
            """
            # Example with HTMX
            button(
                "Delete Item",
                hx_delete="/api/items",
                dataset={"item-id": "456", "confirm": "Are you sure?"}
            )
            # <button
            #   hx-delete="/api/items"
            #   data-item-id="456"
            #   data-confirm="Are you sure?">Delete Item</button>
            """,
            language="python",
        ),
        Paragraph(
            t"You can also write {Code('data_id=1')}. It renders the same, and the "
            t"components of the catalog pass it on too. mypy accepts it only with the "
            t"plugin, and other type checkers can report it, so prefer "
            t"{Code('dataset')}."
        ),
        H3("Using t-strings"),
        Paragraph(
            t"In Ludic, t-strings offer a bit more readable way to construct component "
            t"content, especially if you need to do a lot of formatting with "
            t"{Code('<b>')}, {Code('<i>')}, and other elements for improving "
            t"typography. This section has the basics, and {
                Link('HTML with t-strings', to=request.url_path_for('docs:t_strings'))
            } explains them in detail. Let's modify the previous example using "
            t"t-strings:"
        ),
        CodeBlock(
            """
            p1 = p(t"click {Link("here", to="https://example.com")}")
            p2 = p("click ", Link("here", to="https://example.com"))

            assert p1 == p2  # Identical components
            """,
            language="python",
        ),
        Paragraph(
            "A t-string keeps its interpolated values as objects. Elements stay "
            "elements, and any other value is escaped like a regular string:"
        ),
        CodeBlock(
            """
            name = "<script>alert(1)</script>"

            p(t"Hello {name}, welcome {b("back")}!").to_html()
            '<p>Hello &lt;script&gt;alert(1)&lt;/script&gt;, welcome <b>back</b>!</p>'
            """,
            language="python",
        ),
        Paragraph("You can format values, and use a t-string inside another one:"),
        CodeBlock(
            """
            price = 3.14159
            greeting = t"Hello {b("Joe")}"

            p(t"{price:.2f}").to_html()
            '<p>3.14</p>'

            p(t"{greeting}, welcome back!").to_html()
            '<p>Hello <b>Joe</b>, welcome back!</p>'
            """,
            language="python",
        ),
        List(
            Item(
                t"A formatted or converted value is always text. "
                t"{Code('{element!s}')} shows the tags of the element, so leave out "
                t"{Code('!s')} to render it."
            ),
            Item(
                t"Elements and nested t-strings cannot be formatted. Format the value "
                t"inside: {Code('{b(t"{price:.2f}")}')}, not "
                t"{Code('{b(price):.2f}')}, which raises an error."
            ),
        ),
        MessageWarning(
            Title("Use t-strings, not f-strings"),
            "An f-string turns an element into text before Ludic can see it, so the "
            "markup ends up escaped on the page.",
        ),
        CodeBlock(
            """
            p(f"click {b("here")}").to_html()
            '<p>click &lt;b&gt;here&lt;/b&gt;</p>'
            """,
            language="python",
        ),
        Message(
            Title("Ludic 0.5.x"),
            t"Ludic 0.5.x for Python 3.12 and 3.13 uses f-strings for the same "
            t"purpose. They keep the elements in a temporary dictionary, which is "
            t"cleared automatically in request handlers of the Ludic Web Framework. "
            t"Anywhere else, wrap the code in {Code('with BaseElement.formatter:')} "
            t"to avoid leaking memory. None of this applies to t-strings.",
        ),
        H3("t-strings in Attributes"),
        Paragraph("Attributes that contain text accept t-strings too:"),
        CodeBlock(
            """
            a("Joe", href=t"/people/{person_id}", class_=t"person-{person_id}")
            """,
            language="python",
        ),
        Paragraph(
            t"The values are escaped, and {Code('None')} becomes the text "
            t"{Code('None')}. For type checkers, use a regular string or an f-string "
            t"in {Code('style')}, in the list {Code('classes')} and in attributes with "
            t"a fixed set of values, such as {Code('type')} of a button. F-strings are "
            t"also faster in functions with {
                Link('compiled', to=request.url_path_for('docs:performance'))
            }."
        ),
        Paragraph(
            t"The attributes of your own components accept what you declare. Use "
            t"{Code('AttrText')} for text or a t-string, and "
            t"{Code('GlobalAttrsOf[AttrText]')} instead of {Code('GlobalAttrs')}:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic.attrs import AttrText, GlobalAttrsOf
            from ludic.components import Component
            from ludic.html import b, div


            class CardAttrs(GlobalAttrsOf[AttrText]):
                heading: AttrText


            class Card(Component[str, CardAttrs]):
                @override
                def render(self) -> div:
                    return div(
                        b(self.attrs["heading"]),
                        *self.children,
                        **self.attrs_for(div),
                    )


            Card("Developer", heading=t"Person {person_id}", id=t"card-{person_id}")
            """,
            language="python",
        ),
        H2("Custom HTML Elements"),
        Paragraph(
            t"Custom elements, also known as web components, are HTML elements defined "
            t"in JavaScript. To use one, create a subclass of {Code('Element')}, set "
            t"{Code('html_name')} to the name of the tag and describe its attributes. "
            t"For example, this is the {Code('<md-outlined-button>')} element from {
                Link(
                    'Material Web',
                    to='https://material-web.dev/components/button/',
                )
            }:"
        ),
        CodeBlock(
            """
            from ludic.attrs import GlobalAttrs
            from ludic.elements import Element
            from ludic.html import div, span
            from ludic.types import AnyChildren

            class MdButtonAttrs(GlobalAttrs, total=False):
                disabled: bool
                href: str
                trailing_icon: bool

            class MdOutlinedButton(Element[AnyChildren, MdButtonAttrs]):
                html_name = "md-outlined-button"
            """,
            language="python",
        ),
        Paragraph(
            "The new element works like any other element, also inside a t-string:"
        ),
        CodeBlock(
            """
            button = MdOutlinedButton(
                "Next", span("→", slot="icon"), trailing_icon=True
            )

            div(t"Continue: {button}").to_html()
            """,
            language="python",
        ),
        Paragraph("This renders as the following HTML (formatted for readability):"),
        CodeBlock(
            """
            <div>
              Continue:
              <md-outlined-button trailing-icon="trailing-icon">
                Next<span slot="icon">→</span>
              </md-outlined-button>
            </div>
            """,
            language="html",
        ),
        Message(
            Title("Ludic renders only the tag"),
            t"Load the JavaScript that defines the element yourself, e.g. with "
            t"{Code('script(type="module", src="...")')} in the head of the page.",
        ),
        H3("Attributes of Custom Elements"),
        List(
            Item(
                t"{i('Global attributes')}: Inherit from {Code('GlobalAttrs')} to "
                t"accept {Code('id')}, {Code('class_')}, {Code('slot')}, "
                t"{Code('hx_get')} and the others. Inherit from {Code('Attrs')} to "
                t"accept only the attributes you define."
            ),
            Item(
                t"{i('Names')}: Underscores become dashes, so "
                t"{Code('trailing_icon')} renders as {Code('trailing-icon')}. Pass "
                t"names that cannot be written this way through {Code('attrs')}, e.g. "
                t"{Code('attrs={"@click": "next"}')}. These names are rendered "
                t"unchanged and mypy does not check them."
            ),
            Item(
                t"{i('Booleans')}: {Code('True')} renders the attribute, "
                t"{Code('False')} omits it. If the element expects the text "
                t"{Code('true')} or {Code('false')}, use "
                t"{Code('Literal["true", "false"]')} as the type and pass a string."
            ),
            Item(
                t"{i('JSON')}: Declare the attribute as {Code('str')} and pass "
                t"{Code('json.dumps(...)')}. The value is escaped for you."
            ),
        ),
        H3("Elements Without Children"),
        Paragraph(
            t"Use {Code('NoChildren')} for an element that does not accept any "
            t"children:"
        ),
        CodeBlock(
            """
            from ludic.attrs import Attrs
            from ludic.elements import Element
            from ludic.types import NoChildren

            class ModelViewerAttrs(Attrs):
                src: str

            class ModelViewer(Element[NoChildren, ModelViewerAttrs]):
                html_name = "model-viewer"

            ModelViewer(src="chair.glb").to_html()
            '<model-viewer src="chair.glb"></model-viewer>'
            """,
            language="python",
        ),
        Paragraph(
            t"Do not set {Code('void_element')}, which leaves out the closing tag. "
            t"Custom elements always need one."
        ),
        H3("Type Checking Custom Elements"),
        Paragraph(
            t"With the {
                Link(
                    'mypy plugin',
                    to=f'{request.url_for("docs:index").path}#type-checking',
                )
            } enabled, mypy checks the children and the attributes of your elements:"
        ),
        CodeBlock(
            """
            MdOutlinedButton("Next", trailing_icon="yes")  # error: wrong type
            MdOutlinedButton("Next", trailing="yes")  # error: unknown attribute
            ModelViewer()  # error: missing attribute "src"
            ModelViewer("Chair", src="chair.glb")  # error: no children allowed
            """,
            language="python",
        ),
        H3("Generating Classes From a Manifest"),
        MessageWarning(
            Title("Experimental"),
            "The command and the shape of the generated code may change in a minor "
            "release.",
        ),
        Paragraph(
            t"Libraries such as {Link('Web Awesome', to='https://webawesome.com')} "
            t"publish a {
                Link(
                    'Custom Elements Manifest',
                    to='https://github.com/webcomponents/custom-elements-manifest',
                )
            }, a {Code('custom-elements.json')} file that describes their elements. "
            t"Ludic can generate the classes from it:"
        ),
        CodeBlock(
            "python -m ludic.contrib.cem custom-elements.json webawesome.py",
            language="sh",
        ),
        Paragraph(
            t"The class of {Code('<wa-button>')} is then {Code('WaButton')}, with "
            t"typed attributes and the documentation from the manifest:"
        ),
        CodeBlock(
            """
            from webawesome import WaButton

            WaButton("Save", variant="brand", with_caret=True).to_html()
            '<wa-button variant="brand" with-caret="with-caret">Save</wa-button>'
            """,
            language="python",
        ),
        List(
            Item(
                "Do not edit the generated module. Run the command again after you "
                "upgrade the library or Ludic."
            ),
            Item(
                t"Attributes typed as {Code('Unmapped')} accept any simple value, "
                t"because the manifest does not say precisely which ones are valid. "
                t"Their docstring shows the original TypeScript type."
            ),
        ),
        H3("Checking a Class Against the Browser"),
        Paragraph(
            "Type checkers compare your pages with the Python class, but nothing "
            "compares the class with the JavaScript. A test in a browser can. Open a "
            "page that loads the element, wait until it is defined and evaluate this "
            "expression, which works in any browser test tool:"
        ),
        CodeBlock(
            """
            customElements.get("md-outlined-button").observedAttributes
            """,
            language="javascript",
        ),
        Paragraph(
            t"Pass the resulting list to a function that looks for attributes which "
            t"only the class has:"
        ),
        CodeBlock(
            """
            from typing import get_type_hints

            from ludic.attrs import GlobalAttrs

            def check_attributes(attrs: type, observed: list[str]) -> None:
                own = get_type_hints(attrs).keys() - get_type_hints(GlobalAttrs).keys()
                names = {name.strip("_").replace("_", "-") for name in own}
                unknown = sorted(names - set(observed))
                assert not unknown, f"The element does not observe {unknown}"

            check_attributes(MdButtonAttrs, observed)
            """,
            language="python",
        ),
        Paragraph(
            t"If you rename {Code('trailing_icon')} in {Code('MdButtonAttrs')} to "
            t"{Code('trailing_icons')}, the check fails with {
                Code("The element does not observe ['trailing-icons']")
            }. It has limits:"
        ),
        List(
            Item(
                t"{Code('observedAttributes')} lists only the attributes whose "
                t"changes the element observes. An attribute that it reads in another "
                t"way, or that only its CSS uses, is valid but fails the check."
            ),
            Item(
                t"The attributes from {Code('GlobalAttrs')} are left out, because "
                t"they work on every element and most elements do not observe them."
            ),
            Item(
                "The check compares only the names, not the types of the values, and "
                "it does not report attributes that the class is missing."
            ),
        ),
        H2("Available Methods"),
        Paragraph(
            t"All components (and elements too) inherit the following properties and "
            t"methods from the {Code('BaseElement')} class:"
        ),
        List(
            Item(
                t"{Code('BaseElement')}",
                List(
                    Item(t"{Code('children')} – children of the component"),
                    Item(t"{Code('attrs')} – a dictionary containing attributes"),
                    Item(
                        t"{Code('to_html()')} – converts the component to an HTML "
                        t"document"
                    ),
                    Item(
                        t"{Code('to_string()')} – converts the component to a string "
                        t"representation of the tree"
                    ),
                    Item(
                        t"{Code('attrs_for(...)')} – filter attributes to return only "
                        t"those valid for a given element or component"
                    ),
                    Item(
                        t"{Code('has_attributes()')} – whether the component has any "
                        t"attributes"
                    ),
                    Item(
                        t"{Code('is_simple()')} – whether the component contains one "
                        t"primitive child"
                    ),
                    Item(
                        t"{Code('render()')} (*abstract method*) – render the component"
                    ),
                ),
            ),
        ),
        H2("Types and Helpers"),
        Paragraph(
            "The following is a list of all the other parts that can be used to type "
            "and build your application."
        ),
        H3(t"{Code('ludic.elements')}"),
        List(
            Item(t"{Code('Element')} – base for HTML elements"),
            Item(t"{Code('ElementStrict')} – base for strict HTML elements"),
            Item(
                t"{Code('Blank')} – represents a blank component which is not "
                t"rendered, only its children"
            ),
        ),
        H3(t"{Code('ludic.components')}"),
        List(
            Item(t"{Code('Component')} – abstract class for components"),
            Item(t"{Code('ComponentStrict')} – abstract class for strict components"),
            Item(t"{Code('Block')} – component rendering as a div"),
            Item(t"{Code('Inline')} – component rendering as a span"),
        ),
        H3(t"{Code('ludic.types')}"),
        List(
            Item(t"{Code('NoChildren')} – Makes a component accept no children"),
            Item(
                t"{Code('PrimitiveChildren')} – Makes a component accept only "
                t"{Code('str')}, {Code('int')}, {Code('float')} or {Code('bool')}"
            ),
            Item(
                t"{Code('ComplexChildren')} – Makes a component accept only "
                t"non-primitive types"
            ),
            Item(
                t"{Code('AnyChildren')} – Makes a component accept any children types"
            ),
            Item(t"{Code('TAttrs')} – type variable for attributes"),
            Item(t"{Code('TChildren')} – type variable for children of components"),
            Item(
                t"{Code('TChildrenArgs')} – type variable for children of strict "
                t"components"
            ),
            Item(t"{Code('Attrs')} – base for attributes"),
            Item(t"{Code('Safe')} – marker for a safe string which is not escaped"),
            Item(
                t"{Code('JavaScript')} – a marker for {
                    Link(
                        'your own JavaScript code',
                        to=f'{request.url_path_for("docs:security")}'
                        '#mark-your-own-code',
                    )
                }, subclasses {Code('Safe')}"
            ),
        ),
        H3(t"{Code('ludic.styles')}"),
        List(
            Item(
                t"{Code('GlobalStyles')} – type for HTML classes and their CSS "
                t"properties"
            ),
            Item(t"{Code('CSSProperties')} – type for CSS properties only"),
        ),
        request=request,
        active_item="components",
    )
