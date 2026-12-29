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
        Paragraph("All of them are in the same module, so you can turn off only one:"),
        CodeBlock(
            """
            [tool.pytest.ini_options]
            filterwarnings = [
                "error::ludic.checks.LudicWarning",
                "ignore::ludic.checks.ChildWarning",
            ]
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

            # Wrong, htmx never runs the code
            button("Save", hx_onclick="save()")
            # Right
            button("Save", hx_on_click="save()")

            # Wrong, a name from another library
            div("News", className="card")
            # Right
            div("News", class_="card")

            # Wrong
            button("×", aria_labl="Close")
            # Right
            button("×", aria_label="Close")

            # Wrong
            textarea(name="note", value="Ring twice")
            # Right
            textarea("Ring twice", name="note")
            """,
            language="python",
        ),
        Paragraph(
            t"On HTML elements, it reports names that look like a typo or come from "
            t"another library, and every unknown name with {Code('aria_')}. Other "
            t"names pass, because new and custom attributes can be right. If "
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
            ul(li("Settings") if is_admin else None)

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
            t"have any. {Code('JavaScript')} is in {Code('ludic.types')}."
        ),
        H3("CodeWarning"),
        Paragraph(
            "A value looks like code, but Ludic writes it as data. Or it would run a "
            "script and does not."
        ),
        CodeBlock(
            """
            # Wrong, the result of dumps is a text and not the data
            script(t"show({json.dumps(data)})")
            # Right
            script(t"show({data})")

            # Wrong, the text "false" counts as true
            script(t"let open = {str(is_open).lower()}")
            # Right
            script(t"let open = {is_open}")

            # Wrong, a text is a string and not the name of a function
            handler = "greet"
            script(t"{handler}({name})")
            # Right, for a name that you wrote
            handler = JavaScript("greet")
            script(t"{handler}({name})")

            # Wrong, the link does nothing
            a("Back", href="javascript:history.back()")
            # Right
            button("Back", on_click="history.back()")

            # Wrong, two properties in one value
            div(style={"color": "red; margin: 0"})
            # Right
            div(style={"color": "red", "margin": "0"})
            """,
            language="python",
        ),
        Paragraph(
            t"Never mark a value of a user as {Code('JavaScript')} or {Code('Safe')} "
            t"to silence it. {
                Link('Values in Code', to=request.url_path_for('docs:security'))
            } explains the rules."
        ),
        H3("AccessibilityWarning"),
        Paragraph(
            "People who use a screen reader do not learn what to fill in, or they hear "
            "the page in a wrong language. Or a phone shows the page in a small size."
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

            # Wrong, a page of your own without a viewport
            html(head(title("Shop")), body(...), lang="en")
            # Right, HtmlPage does this for you
            html(
                head(
                    title("Shop"),
                    meta(
                        name="viewport", content="width=device-width, initial-scale=1"
                    ),
                ),
                body(...),
                lang="en",
            )
            """,
            language="python",
        ),
        Paragraph(
            t"Ludic checks this when it renders a whole page, not in a part of a page "
            t"for htmx. In pytest, it reports a missing {Code('lang')} or "
            t"{Code('viewport')} only for a page with its own title. "
            t"{Code('Head(viewport=None)')} leaves the {Code('viewport')} out without "
            t"a warning."
        ),
        H3("StyleWarning"),
        Paragraph(
            "Browsers skip a part of the styles, or the styles are for other elements."
        ),
        CodeBlock(
            """
            # Wrong, a number without a unit
            div(style={"padding": 10})
            # Right
            div(style={"padding": "10px"})

            # Wrong
            div(style={"backgroundColor": "red"})
            # Right
            div(style={"background-color": "red"})

            # Wrong, an attribute cannot have rules
            a("Home", style={":hover": {"color": "red"}})
            # Right, in the styles of a component or in a style element
            style({"a:hover": {"color": "red"}})

            # Wrong, a declaration without a selector
            style({"color": "red"})
            # Right
            style({"p": {"color": "red"}})

            # Wrong, a text instead of a dictionary
            style({"p": "color: red"})
            # Right
            style({"p": {"color": "red"}})

            # Wrong
            style({"p": {"font-family": ["Arial", "sans-serif"]}})
            # Right
            style({"p": {"font-family": "Arial, sans-serif"}})

            # Wrong, for the elements inside of the link
            style({"a": {":hover": {"color": "red"}}})
            # Right, for the link
            style({"a": {"&:hover": {"color": "red"}}})
            """,
            language="python",
        ),
        Paragraph(
            t"Ludic checks {Code('styles')} of components, {Code('style')} elements "
            t"and the attribute {Code('style')}. It does not check a function in a "
            t"{Code('style')} element of a page, such as "
            t"{Code('style(lambda theme: ...)')}."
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
        Paragraph(
            "A wrong text from a user is not a mistake in your code. You can pass it "
            "to the field again together with its error, and there is no warning:"
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import InputField

            input(type="number", name="size", value="1,5", aria_invalid="true")
            InputField(type="number", name="size", value="1,5", error="Enter a number.")
            """,
            language="python",
        ),
        Paragraph(
            "The browser still shows an empty field, so the error should say what to "
            "enter."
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
