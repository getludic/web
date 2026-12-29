from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List, NumberedList
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.html import b
from ludic.web import Request

from web.pages import Page


def security(request: Request) -> Page:
    return Page(
        H1("Values in Code"),
        Paragraph(
            "A value from a user in a t-string stays a value, also in a script, in CSS "
            "and in the address of a link. Only what you wrote in the source, or "
            "marked, is code. Three rules are enough for most pages:"
        ),
        NumberedList(
            Item(
                t"{Link('Write a t-string', to='#write-t-strings')}, not an f-string."
            ),
            Item(
                t"{Link('Pass the value itself', to='#pass-the-value-itself')}, not a "
                t"text that you made from it."
            ),
            Item(
                t"{Link('Mark your own code', to='#mark-your-own-code')} if it comes "
                t"from a variable."
            ),
        ),
        CodeBlock(
            """
            from ludic.html import button, script

            name = "O'Hara"

            script(t"greet({name})")
            button("Greet", on_click=t"greet('Hi {name}')")
            """,
            language="python",
        ),
        CodeBlock(
            r"""
            <script>greet("O\u0027Hara")</script>
            <button onclick="greet('Hi O\u0027Hara')">Greet</button>
            """,
            language="html",
        ),
        Paragraph(
            t"Without quotes, a text is a string of JavaScript. Between quotes, it "
            t"stays between them. {Code('\\u0027')} is another way to write an "
            t"apostrophe, so {Code('greet')} gets {Code("O'Hara")}."
        ),
        H2("Write t-strings"),
        CodeBlock(
            """
            script(t"greet({name})")  # good
            button("Greet", on_click=f"greet('{name}')")  # a security hole
            """,
            language="python",
        ),
        Paragraph(
            t"An f-string is a finished text. Ludic cannot find the value in it, so a "
            t"user with the name {Code("'); alert('")} can write code there. The same "
            t"goes for {Code('JavaScript(f"...")')}, {Code('Safe(f"...")')} and for "
            t"texts put together with {Code('+')}."
        ),
        H2("Pass the Value Itself"),
        Table(
            TableHead(
                "Instead of",
                "Write",
                "Because",
            ),
            TableRow(
                Code('t"show({json.dumps(data)})"'),
                Code('t"show({data})"'),
                Blank(
                    t"Lists and dictionaries are written as JSON. The result of "
                    t"{Code('dumps')} is a text."
                ),
            ),
            TableRow(
                Code('t"open = {str(is_open).lower()}"'),
                Code('t"open = {is_open}"'),
                Blank(t"The text {Code('"false"')} counts as true."),
            ),
            TableRow(
                Code('on_click=t"{handler}"'),
                Code('on_click=t"save({id})"'),
                "A text is a string, which does nothing.",
            ),
            TableRow(
                Blank(t"{Code('t"show({tags})"')} with a set"),
                Code('t"show({sorted(tags)})"'),
                "A set has no order.",
            ),
        ),
        Paragraph(
            t"Numbers, {Code('True')}, {Code('False')} and {Code('None')} are written "
            t"as in JavaScript, and a {Code('Decimal')} is a number. Dates, enums and "
            t"other objects with a text of their own are texts. Sets, generators, "
            t"{Code('bytes')} and objects without a text raise a {Code('TypeError')}."
        ),
        H2("Mark Your Own Code"),
        Paragraph("Code that comes from a variable has to be marked:"),
        CodeBlock(
            """
            from ludic.html import script, style
            from ludic.types import JavaScript, Safe

            handler = JavaScript("greet")

            script(t"{handler}({name})")
            style(t".card {{ {Safe("color: red; margin: 0")} }}")
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('JavaScript')} marks code in scripts, events and addresses. "
            t"{Code('Safe')} marks CSS and finished HTML, but not JavaScript. Mark "
            t"only constant texts and never a value of a user."
        ),
        Paragraph(
            "A component that adds its own code to a handler from its caller has to "
            "mark this handler:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic import Component
            from ludic.attrs import GlobalAttrs
            from ludic.html import button
            from ludic.types import JavaScript


            class TrackedButton(Component[str, GlobalAttrs]):
                @override
                def render(self) -> button:
                    handler = JavaScript(self.attrs["on_click"])
                    return button(*self.children, on_click=t"track(); {handler}")


            TrackedButton("Save", on_click="save()")
            TrackedButton("Save", on_click=t"save({name})")
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('JavaScript')} takes everything that {Code('on_click')} takes: in "
            t"a t-string, the values are data, a list has pieces of code, and "
            t"{Code('None')} is empty. {Code('Safe(t"...")')} raises a "
            t"{Code('TypeError')}."
        ),
        H2("Where It Works"),
        Table(
            TableHead(
                "Place",
                "Example",
            ),
            TableRow(
                "Scripts",
                Blank(
                    t"{Code('script(t"greet({name})")')}, also with "
                    t"{Code('type="module"')} or {Code('type="application/json"')}"
                ),
            ),
            TableRow(
                "Events",
                Blank(
                    t"{Code('on_click=t"greet({name})"')}, "
                    t"{Code('hx_on_click=t"greet({name})"')}"
                ),
            ),
            TableRow(
                "JSON for htmx",
                Blank(
                    t"{Code('hx_vals={"name": name}')}, "
                    t"{Code('hx_headers={"X-Name": name}')}"
                ),
            ),
            TableRow(
                "Alpine.js",
                Blank(
                    t"{Code('x_data={"name": name}')}, {Code('x_text=t"{name}"')}, "
                    t"{Code('attrs={"@click": t"greet({name})"}')}"
                ),
            ),
            TableRow(
                "CSS",
                Blank(
                    t"{Code('style={"color": color}')}, "
                    t"{Code('style({"p": {"color": color}})')}, "
                    t"{Code('style(t"p {{ color: {color} }}")')}"
                ),
            ),
            TableRow(
                "Documents in a frame",
                Code('iframe(srcdoc=t"<p>{name}</p>")'),
            ),
            TableRow(
                "Addresses",
                Code('a("Profile", href=url)'),
            ),
        ),
        Paragraph(
            t"A script with a template, such as {Code('type="text/template"')}, has "
            t"HTML, so its values are escaped as texts. Write its tags as elements."
        ),
        H3("Addresses"),
        Paragraph(
            t"An address with a script does not run. If {Code('href')}, "
            t"{Code('src')}, {Code('action')}, {Code('formaction')} or {Code('data')} "
            t"starts with {Code('javascript:')}, Ludic writes {Code('unsafe:')} "
            t"before it. Use an event for your own code, or mark it:"
        ),
        CodeBlock(
            """
            a("Profile", href=url)  # does not run, whatever the address is
            button("Back", on_click="history.back()")
            a("Back", href=JavaScript("javascript:history.back()"))
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('javascript:void(0)')} and other empty scripts stay as they are. "
            t"Other addresses are not checked, so a link of a user can still lead to "
            t"any website."
        ),
        H3("CSS"),
        Paragraph("A value stays the value of its property:"),
        CodeBlock(
            """
            # Browsers ignore a color such as "red; position: fixed"
            div("Hi", style={"color": color})
            style(t"#card-{id} {{ background: url('{image}') }}")
            """,
            language="python",
        ),
        Paragraph(
            t"A value next to a name is a part of this name, so a comma in "
            t"{Code('.user-{name}')} does not add a selector. The same goes for "
            t"{Code('&')} in nested styles, as in {Code('&-{name}')}. For a state "
            t"from a variable, write the colon yourself: {Code('t"&:{state}"')}."
        ),
        H3("Alpine.js"),
        Paragraph(
            t"A dictionary in {Code('x_data')} is data, and you mark the code in it:"
        ),
        CodeBlock(
            """
            toggle = JavaScript("function () { this.open = !this.open }")

            div(x_data={"open": False, "name": name, "toggle": toggle})
            """,
            language="python",
        ),
        Paragraph(
            t"Alpine.js runs texts under the keys {Code('init')} and "
            t"{Code('destroy')}, so these two take only {Code('JavaScript(...)')}. "
            t"This holds also for dictionaries after {Code('Alpine.data(')} in a "
            t"script. A plain text in {Code('x_data')} is code that you wrote."
        ),
        Paragraph(
            t"A dictionary in {Code('x_bind')} has attributes, so each value follows "
            t"the rules of the attribute with its key: "
            t"{Code('x_bind={"@click": t"save({id})", "title": name}')}. A plain text "
            t"under {Code('@click')} is code there."
        ),
        H3("htmx 4"),
        Paragraph(
            t"In htmx 4, {Code('hx_confirm')}, {Code('hx_get')} and similar "
            t"attributes run a text that starts with {Code('js:')}. Write a value as "
            t"a t-string, so that it cannot start one:"
        ),
        CodeBlock(
            """
            # "js:alert(1)" gets "unsafe:" before it
            button("Delete", hx_confirm=t"{question}")
            # Your code, and the name is data
            button("Delete", hx_confirm=t"js:ask({name})")
            # A plain text is code that you wrote
            button("Delete", hx_confirm=question)
            """,
            language="python",
        ),
        H3("Responses"),
        Paragraph(
            t"{Code('LudicResponse')} writes the values of a t-string for the content "
            t"type. In Django:"
        ),
        CodeBlock(
            """
            from ludic.contrib.django import LudicResponse

            LudicResponse(t"greet({name})", content_type="text/javascript")
            LudicResponse(t"{data}", content_type="application/json")
            """,
            language="python",
        ),
        Paragraph(
            t"In Starlette and FastAPI, the argument is {Code('media_type')}, and a "
            t"handler can also return the t-string with the header:"
        ),
        CodeBlock(
            """
            from string.templatelib import Template

            @app.get("/greet.js")
            def greet_script() -> tuple[Template, dict[str, str]]:
                return t"greet({name})", {"Content-Type": "text/javascript"}
            """,
            language="python",
        ),
        Paragraph(
            t"In FastAPI, the type can also come from the parameter "
            t"{Code('response')} of the handler or of a dependency, or from a "
            t"response class with a {Code('media_type')} of JavaScript or CSS, also "
            t"of a router or the application."
        ),
        Paragraph(
            t"Always set the type. Without it, or with {Code('text/plain')}, the "
            t"values are not written for JavaScript, so a quote in a value can end "
            t"your string. So in Starlette and FastAPI, {Code('LudicResponse')} sends "
            t"such a t-string with {Code('X-Content-Type-Options: nosniff')}, and the "
            t"browser does not run it in {Code('<script src>')} and says why in the "
            t"console. Your own header with this name wins. Two cases are not covered:"
        ),
        List(
            Item(
                t"{b('Django')} sends the header only with its "
                t"{Code('SecurityMiddleware')}, which new projects have. Without it, "
                t"the browser runs the response."
            ),
            Item(
                t"{b(Code('Blank(t"...")'))} and other elements are always HTML and "
                t"do not get the header. Pass the t-string itself."
            ),
        ),
        Paragraph(
            t"Give the type to the response when you create it. If you change it "
            t"later, as in "
            t"{Code('response.headers["content-type"] = "text/javascript"')} or "
            t"{Code('response["Content-Type"]')} in Django, the values are already "
            t"written as HTML. Only {Code('LudicResponse')} knows t-strings, "
            t"{Code('HttpResponse')} and {Code('response.content')} of Django do not."
        ),
        H3(t"Documents in {Code('srcdoc')}"),
        Paragraph("A value in a t-string is a text or an element:"),
        CodeBlock(
            """
            iframe(srcdoc=t"{p(name)}")
            """,
            language="python",
        ),
        Paragraph(
            t"Pass the element itself. The results of {Code('to_html()')} and "
            t"{Code('str(element)')} are texts in a t-string, so the page would show "
            t"their tags."
        ),
        Paragraph(
            t"Tags that you write by hand are not checked, see "
            t"{Link('below', to='#what-is-not-covered')}."
        ),
        H2("Warnings During Development"),
        Paragraph(
            t"A {
                Link(
                    'CodeWarning',
                    to=f'{request.url_path_for("docs:checks")}#codewarning',
                )
            } reports a value that looks like code but is not "
            t"used as code, and says what to write instead. It reports for example:"
        ),
        List(
            Item(
                t"a text with JSON, or the texts {Code('"true"')} and {Code('"false"')}"
            ),
            Item(
                t"a text that is called like a function, as in "
                t"{Code('t"{\'greet\'}({name})"')}"
            ),
            Item(
                t"a text that stands alone in an event or a script, as in "
                t"{Code('on_click=t"track(); {handler}"')}"
            ),
            Item(
                t"code under {Code('init')} in {Code('x_data')} or "
                t"{Code('Alpine.data(...)')} that is not marked"
            ),
            Item(t"an element converted to a string in {Code('srcdoc')}"),
            Item(
                t"more CSS properties in one value, unless a {Code('StyleWarning')} "
                t"already reports the same place"
            ),
            Item(t"an address with {Code('javascript:')}"),
        ),
        Paragraph(
            t"Do not silence it by marking a value of a user. To make your tests "
            t"fail, add {Code('"error::ludic.checks.LudicWarning"')} to "
            t"{Code('filterwarnings')} of pytest."
        ),
        H2("What Is Not Covered"),
        Paragraph(
            t"{b('Texts without a t-string are code.')} A plain text is code in every "
            t"place from the table above, except addresses: {Code('script(text)')}, "
            t"{Code('on_click=text')}, {Code('x_data=text')}, {Code('hx_vals=text')}, "
            t"{Code('style=text')} and {Code('srcdoc=text')}. In htmx 4 also "
            t"{Code('hx_confirm=text')} and {Code('hx_get=text')}. Do not put a value "
            t"of a user into them. {Code('script(text)')} escapes the text for HTML, "
            t"which does not make it safe."
        ),
        Paragraph(
            t"{b('Other languages.')} Ludic does not read hyperscript, filters in "
            t"{Code('hx_trigger')}, Datastar, Vue.js, AngularJS and Knockout. For "
            t"hyperscript and {Code('hx_trigger')}, put the value into a "
            t"{Code('data-*')} attribute and read it from there:"
        ),
        CodeBlock(
            """
            button("Greet", data_name=name, _="on click greet(my.dataset.name)")
            """,
            language="python",
        ),
        Paragraph(
            t"The others run code from more places: Datastar and Knockout from "
            t"{Code('data-*')} attributes such as {Code('data-text')} and "
            t"{Code('data-bind')}, Vue.js and AngularJS also from {Code('{{ }}')} in "
            t"texts. Keep values out of the part of the page that they read, for "
            t"example with {Code('v-pre')} or {Code('ng-non-bindable')}, or pass them "
            t"as data: {Code('script(t"{data}", type="application/json")')}."
        ),
        Paragraph(
            t"{b('Names.')} Do not take the names of attributes from users, also not "
            t"in {Code('attrs')}, {Code('x_bind')} or {Code('hx_on')}."
        ),
        Paragraph(
            t"{b('Keys of data for Alpine.js.')} Do not pass an object with keys from "
            t"a user to {Code('x-data')}, whichever way it gets there: "
            t"{Code('x_data="user"')}, a list in {Code('x-for')}, a function or a "
            t"variable in a script, or {Code('JavaScript(t"...")')}. Alpine.js runs "
            t"the texts under its keys {Code('init')} and {Code('destroy')}."
        ),
        Paragraph(
            t"{
                b(
                    t'Code under {Code("init")} and in {Code("x-bind")} that you write '
                    t'by hand.'
                )
            } A text there is code. In "
            t"{Code("x_data=t\"{{init: ok ? '{x}' : ''}}\"")} the value runs, so "
            t"write a function: {Code('init() {{ greet({x}) }}')}."
        ),
        Paragraph(
            t"{b('Selectors in CSS.')} A value that is not joined to a "
            t"{Code('.name-')} or {Code('#name-')} that you wrote can choose any "
            t"element, as in {Code('t".btn:{state}"')} or {Code('t"{tag} .title"')}. "
            t"A value in {Code('.user-{id}')} or {Code('&-{id}')} cannot."
        ),
        Paragraph(
            t"{b('Code that runs later.')} In "
            t"{Code('setTimeout("greet(\'{name}\')")')} the code is a text for Ludic. "
            t"Pass a function: {Code('setTimeout(() => greet({name}))')}. The same "
            t"goes for {Code('eval')}, {Code('innerHTML')} and {Code('x-html')}."
        ),
        Paragraph(
            t"{b(t'Tags written by hand in {Code("srcdoc")}.')} Ludic does not look "
            t"into their events, scripts and styles, and it does not see an address "
            t"made of two or more values. A value there has to be a text between "
            t"quotes, and not a part of code:"
        ),
        CodeBlock(
            """
            # Good
            iframe(srcdoc=t'<p title="{name}">Hi</p>')
            iframe(srcdoc=t"{a("Open", href=url)}")

            # A security hole
            iframe(srcdoc=t'<b onclick="greet({name})">Hi</b>')
            # The scheme can be "javascript"
            iframe(srcdoc=t'<a href="{scheme}://{host}">Open</a>')
            # An element inside of an attribute can end it
            iframe(srcdoc=t'<b title="{p(name)}">Hi</b>')
            """,
            language="python",
        ),
        Paragraph(
            t"{b('Addresses in Alpine.js.')} An address in {Code(':href')} that comes "
            t"from a list or a variable, as in {Code(':href="link"')}, is not "
            t"checked. The same goes for an address with the scheme in one value and "
            t"the rest in another. {Code('JavaScript')} also means that you have "
            t"checked the address, so {Code(':href')} with "
            t"{Code('JavaScript(t"{url}")')} is not checked. And {Code(':srcdoc')} is "
            t"HTML, in which Ludic does not escape anything."
        ),
        Paragraph(
            t"{b('CSS in a text of JavaScript')}, such as {Code(':style')} with a "
            t"string."
        ),
        Paragraph(
            t"{b(t'Animations in {Code("svg")}')}, which can change an address to "
            t"{Code('javascript:')}, and addresses with {Code('data:text/html')} in "
            t"an {Code('iframe')}."
        ),
        Paragraph(
            t"{b('Children of your own component.')} A component gets a t-string "
            t"among its children in parts. If it passes them to {Code('script')}, "
            t"Ludic does not recognize the values, so they can be code:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic import Component
            from ludic.attrs import GlobalAttrs
            from ludic.html import script
            from ludic.types import AnyChildren


            class OnLoad(Component[AnyChildren, GlobalAttrs]):
                @override
                def render(self) -> script:
                    return script(*self.children)


            OnLoad(t"greet({name})")  # a security hole
            """,
            language="python",
        ),
        Paragraph(
            t"Take the values as attributes and write the t-string in the component: "
            t"{Code('script(t"greet({self.attrs[\'name\']})")')}."
        ),
        Paragraph(
            t"{b('Line breaks in an event stream.')} In a response with "
            t"{Code('text/event-stream')}, a line break in a value can add an event, "
            t"so take the line breaks out of it."
        ),
        H2("Upgrading to 1.6"),
        Paragraph("An application can notice this:"),
        H3("JavaScript and JSON"),
        List(
            Item(
                t"Code from a variable in a t-string needs {Code('JavaScript(...)')}. "
                t"{Code('Safe')} does not mark JavaScript."
            ),
            Item(
                t"{Code('json.dumps(data)')} and {Code('str(flag).lower()')} in a "
                t"t-string are strings. Pass the value itself."
            ),
            Item(
                t"Sets, generators, {Code('bytes')} and objects without a text raise "
                t"a {Code('TypeError')}."
            ),
            Item(
                t"Dictionaries and objects in {Code('x_data')} and events are written "
                t"as JSON. In an event, a list still has pieces of code, and every "
                t"piece is on its own line now. An empty {Code('x_data={}')} is "
                t"written as {Code('{}')}."
            ),
            Item(
                t"{Code('init')} and {Code('destroy')} in {Code('x_data')} need "
                t"{Code('JavaScript(...)')}."
            ),
            Item(t"{Code('Decimal')} is a number, also in {Code('hx_vals')}."),
            Item(
                t"A t-string in an unknown directive {Code('x-...')} is code, so its "
                t"values get quotes."
            ),
            Item(
                t"Some characters are written as escapes such as {Code('\\u0027')}. "
                t"They mean the same, but can change snapshots in tests."
            ),
            Item(
                t"{Code('compiled')} does not speed up a {Code('script')} with a "
                t"t-string."
            ),
        ),
        H3("CSS and HTML"),
        List(
            Item(
                t"CSS with more properties or rules in one value needs "
                t"{Code('Safe(...)')}."
            ),
            Item(
                t"A value next to a name or to {Code('&')} is a part of the name, so "
                t"{Code('t"&{state}"')} with {Code('":hover"')} does nothing. Write "
                t"{Code('t"&:{state}"')}."
            ),
            Item(t"An element in {Code('srcdoc=t"..."')} is rendered."),
            Item(
                t"{Code('Safe(t"...")')} raises a {Code('TypeError')}, because its "
                t"values would not be escaped."
            ),
        ),
        H3("Addresses and Forms"),
        List(
            Item(
                t"Links with {Code('javascript:')} need {Code('JavaScript(...)')}, or "
                t"better an event."
            ),
            Item(
                t"{Code('ListParser')} raises a {Code('ValidationError')} for an "
                t"identifier that the form does not have, unless it starts with "
                t"{Code('_')}."
            ),
        ),
        H3("Starlette and FastAPI"),
        List(
            Item(
                t"A handler that returns {Code('page.to_html()')} sends HTML, and "
                t"{Code('LudicResponse(page.to_html())')} does not escape it. Before, "
                t"it was a plain text, or JSON in FastAPI, and "
                t"{Code('page.to_html() + "text"')} still is."
            ),
        ),
        H3("Django"),
        List(
            Item(
                t"{Code('LudicResponse("text")')} escapes the text if the response is "
                t"HTML. Pass an element, or mark finished HTML as {Code('Safe')}."
            ),
            Item(
                t"{Code('LudicResponse(t"...")')} writes the values for the content "
                t"type: as data in JavaScript, JSON and CSS, and as they are in plain "
                t"texts such as CSV, Markdown and YAML. In all other types, such as "
                t"HTML and SVG, the whole t-string is a text, as among children. So "
                t"your own tags are escaped too. Pass elements."
            ),
        ),
        H3("Tests"),
        List(
            Item(
                t"With {Code('"error::ludic.checks.LudicWarning"')}, a new "
                t"{Code('CodeWarning')} makes a test fail."
            ),
        ),
        request=request,
        active_item="security",
    )
