from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import MessageInfo, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.html import b
from ludic.web import Request

from web.pages import Page


def checks(request: Request) -> Page:
    forms_url = request.url_path_for("docs:forms")
    web_framework_url = request.url_path_for("docs:web_framework")
    return Page(
        H1("Checks During Development"),
        Paragraph(
            "Some mistakes give no error, but the page is wrong: an attribute with a "
            "typo, a field without a label, or a date that the browser does not show. "
            "During development, Ludic warns you with the file, the line and the "
            "repair:"
        ),
        CodeBlock(
            """
            shop.py:23: UnknownAttributeWarning: button got an unknown attribute 'hx_pst'. Did you mean 'hx_post'?
              button("Save", hx_pst="/save")
            """,  # noqa: E501
        ),
        Paragraph(
            t"The checks only warn. They do not change the HTML. They also find less "
            t"than {
                Link(
                    'mypy with the plugin',
                    to=f'{request.url_path_for("docs:index")}#type-checking',
                )
            }, so use both."
        ),
        H2("Turn Them On"),
        List(
            Item(t"{b('In your app:')} {Code('LudicApp(debug=True)')}."),
            Item(t"{b('In pytest:')} they are on, you do not have to do anything."),
            Item(
                t"{b('In FastAPI and other apps:')} start Python in the development "
                t"mode, for example {Code('python -X dev -m uvicorn shop:app')}, or "
                t"set {Code('PYTHONDEVMODE=1')}."
            ),
            Item(
                t"{b('In Django')}, or if you want to decide in the code: call "
                t"{Code('check_attributes()')} in the settings."
            ),
        ),
        CodeBlock(
            """
            from ludic.checks import check_attributes

            if DEBUG:
                check_attributes()
            """,
            language="python",
        ),
        Paragraph(
            "In production they are off and take no time. When they are on, a page "
            "takes a few times longer to render. Python shows the same warning only "
            "once for each line."
        ),
        H2("In Tests"),
        Paragraph(
            t"The warnings are at the end of the output of pytest, and the tests pass. "
            t"To make the tests fail on them, add this to {Code('pyproject.toml')}:"
        ),
        CodeBlock(
            """
            [tool.pytest.ini_options]
            filterwarnings = ["error::ludic.checks.LudicWarning"]
            """,
            language="toml",
        ),
        Paragraph(
            t"{Code('LudicWarning')} is the parent of all warnings on this page. If "
            t"your tests fail on every warning and you do not want the ones of Ludic, "
            t"write this after {Code('error')}:"
        ),
        CodeBlock(
            """
            [tool.pytest.ini_options]
            filterwarnings = ["error", "ignore::ludic.checks.LudicWarning"]
            """,
            language="toml",
        ),
        Paragraph(
            t"To turn off the checks themselves, which also saves their time, add this "
            t"to {Code('conftest.py')}:"
        ),
        CodeBlock(
            """
            from ludic.checks import check_attributes

            check_attributes(False)
            """,
            language="python",
        ),
        H2("The Warnings"),
        H3("UnknownAttributeWarning"),
        Paragraph("An element or a component does not have such an attribute."),
        CodeBlock(
            """
            # Wrong
            button("Save", hx_pst="/save")
            # Right
            button("Save", hx_post="/save")

            # Wrong, a name from another library
            div("News", className="card")
            # Right
            div("News", class_="card")

            # Wrong
            textarea(name="note", value="Ring twice")
            # Right
            textarea("Ring twice", name="note")
            """,
            language="python",
        ),
        Paragraph(
            t"On HTML elements, it reports only names that look like a typo or come "
            t"from another library, because new and custom attributes can be right. If "
            t"a name is reported and you want it, pass it in {Code('attrs')}: "
            t"{Code('div(attrs={"hx-pst": "x"})')}."
        ),
        H3("ChildWarning"),
        Paragraph("Something is on the page in another form than you expect."),
        CodeBlock(
            """
            # Wrong, the page shows <Person object at 0x10b3f0c20>
            li(person)
            # Right
            li(person.name)

            # Wrong, the page shows the tags as text
            p(f"Hello {b("Ann")}")
            # Right
            p(t"Hello {b("Ann")}")

            # Wrong, it can show "False"
            ul(is_admin and li("Settings"))
            # Right
            ul(li("Settings") if is_admin else Blank())

            # Wrong, < is escaped
            script("if (a < b) { go() }")
            # Right, for your own code
            script(JavaScript("if (a < b) { go() }"))
            """,
            language="python",
        ),
        Paragraph(
            t"It also reports a dictionary, a set, bytes, a function that is not "
            t"called, and children of an element such as {Code('img')} that cannot "
            t"have any. {Code('Blank')} is in {Code('ludic.elements')} and "
            t"{Code('JavaScript')} in {Code('ludic.types')}."
        ),
        H3("AccessibilityWarning"),
        Paragraph(
            "People who use a screen reader do not learn what to fill in, or they hear "
            "the page in a wrong language."
        ),
        CodeBlock(
            """
            # Wrong
            InputField(name="q")
            # Right
            InputField(name="q", label="Search")
            # Right, the label is not visible
            InputField(name="q", aria_label="Search")

            # Wrong
            HtmlPage(Head(title="Shop"), Body(...))
            # Right
            HtmlPage(Head(title="Shop"), Body(...), lang="en")
            """,
            language="python",
        ),
        Paragraph(
            t"Ludic checks this when it renders a whole page, not in a part of a page "
            t"for htmx. In pytest, it reports a missing {Code('lang')} only for a page "
            t"with its own title."
        ),
        H3("InputValueWarning"),
        Paragraph(
            "The browser does not accept the value and shows an empty field. Saving "
            "the form then deletes the value."
        ),
        CodeBlock(
            """
            # Wrong, the value has a time zone
            input(type="datetime-local", name="at", value=event.starts_at)

            # Right, in the time zone of the user
            local = event.starts_at.astimezone(zone).replace(tzinfo=None)
            input(type="datetime-local", name="at", value=local)

            # Wrong
            input(type="number", name="price", value="1,5")
            # Right
            input(type="number", name="price", value="1.5")
            """,
            language="python",
        ),
        H3("MissingFieldWarning"),
        Paragraph(
            t"{Code('create_fields')} made no field, because the value of the object "
            t"is missing or {Code('None')}. Nobody can fill it in then."
        ),
        CodeBlock(
            """
            # Wrong
            create_fields(person, spec=PersonAttrs)
            # An empty field
            create_fields(person, spec=PersonAttrs, all_fields=True)
            # No field
            create_fields(person, spec=PersonAttrs, all_fields=False)
            """,
            language="python",
        ),
        Paragraph(
            t"{Link('Edit an Object', to=f'{forms_url}#edit-an-object')} has a whole "
            t"example."
        ),
        H3("FormEncodingWarning"),
        Paragraph("The form sent only the name of a file and not the file."),
        CodeBlock(
            """
            from ludic.catalog.forms import Form
            from ludic.html import form, input

            # Wrong
            form(input(type="file", name="photo"))
            # Right, it sets enctype itself
            Form(input(type="file", name="photo"))
            # Right
            form(input(type="file", name="photo"), enctype="multipart/form-data")
            """,
            language="python",
        ),
        H3("PathParameterWarning"),
        Paragraph(
            "A handler wants a number from the path, but the path gives it a text."
        ),
        CodeBlock(
            """
            # Wrong, id is "5"
            @app.get("/items/{id}")
            def show(id: int) -> p: ...

            # Right, id is 5
            @app.get("/items/{id:int}")
            def show(id: int) -> p: ...
            """,
            language="python",
        ),
        H3("UnfilledParameterWarning"),
        Paragraph(
            "The address has a parameter in the query, but the handler does not get it."
        ),
        CodeBlock(
            """
            # Wrong, page is always 1
            @app.get("/items")
            def items(page: int = 1) -> p: ...

            # Right, convert the text yourself
            @app.get("/items")
            def items(page: str | None = "1") -> p: ...
            """,
            language="python",
        ),
        Paragraph(
            t"See {
                Link('Query Parameters', to=f'{web_framework_url}#query-parameters')
            }."
        ),
        H3("PathValueWarning"),
        Paragraph(
            t"A parameter of an address is {Code('None')}, or it has a query, which "
            t"does not belong there."
        ),
        CodeBlock(
            """
            # Wrong if item.id is None: /items/None. Save the item first.
            request.url_path_for(show, id=item.id)

            # Wrong
            request.url_path_for("static", path="style.css?v=3")
            # Right
            f"{request.url_path_for("static", path="style.css")}?v=3"
            """,
            language="python",
        ),
        MessageInfo(
            Title("What the checks do not see"),
            Blank(
                t"Functions with {
                    Link('compiled', to=request.url_path_for('docs:performance'))
                } create no elements, so only the names of their attributes are "
                t"checked. Names from a dictionary unpacked with {Code('**')} are "
                t"mostly not reported either."
            ),
        ),
        request=request,
        active_item="checks",
    )
