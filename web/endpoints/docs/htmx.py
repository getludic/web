from ludic.catalog.buttons import Button
from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.layouts import Box, Cluster, Stack
from ludic.catalog.lists import Item, List, NumberedList
from ludic.catalog.messages import Message, MessageWarning, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b
from ludic.web import Request

from web import config
from web.pages import Page


def htmx(request: Request) -> Page:
    return Page(
        H1("Using HTMX with Ludic"),
        Paragraph(
            t"{Link('HTMX', to='https://htmx.org')} is a powerful library that "
            t"simplifies the creation of dynamic, interactive web pages. It lets you "
            t"achieve the responsiveness of single-page applications without the "
            t"complexity of writing extensive JavaScript code. HTMX works by extending "
            t"standard HTML with special attributes that control how elements interact "
            t"with the server."
        ),
        Paragraph(
            t"The most typical example is when you want to fetch content from a server "
            t"on a button click event and append or replace content on your page with "
            t"the response. You can examine a similar example {
                Link('below', to='#sample-swap-operation')
            }."
        ),
        Paragraph(
            "These HTMX attributes allow you to add dynamic ",
            "functionality to your pages:",
        ),
        List(
            Item(Code("hx-get"), " – issues a GET request to the server"),
            Item(Code("hx-post"), " – issues a POST request to the server"),
            Item(
                Code("hx-target"),
                " – specifies which element is replaced by the response",
            ),
            Item(
                Code("hx-select"),
                " – specifies which element from the response is used",
            ),
            Item(Code("hx-swap"), " – controls how content is swapped"),
            Item(Code("hx-trigger"), " – specifies which event triggers the request"),
        ),
        Message(
            Title("HTMX Attributes Reference"),
            t"Check all the available attributes in the {
                Link('HTMX documentation', to='https://htmx.org/reference/')
            }.",
        ),
        H2("HTMX Integration in Ludic"),
        Paragraph(
            t"The {Code('ludic.html')} module seamlessly supports HTMX attributes, "
            t"making it easy to add dynamic functionality to your pages. Let's see "
            t"a simple example:"
        ),
        CodeBlock(
            """
            from ludic.html import button

            button("Click Me", hx_post="/clicked", hx_swap="innerHTML")
            """,
            language="python",
        ),
        Paragraph("This code would generate the following HTML:"),
        CodeBlock(
            """
            <button hx-post="/clicked" hx-swap="innerHTML">
                Click Me
            </button>
            """,
            language="html",
        ),
        Paragraph(
            t"The attributes {Code('hx-on*')} run JavaScript when an event happens. "
            t"{Code('hx_on_click')} is for an event of the browser, and "
            t"{Code('hx_on__before_request')} with two underscores is for an event "
            t"of htmx:"
        ),
        CodeBlock(
            """
            button(
                "Get Info!",
                hx_get="/info",
                hx_on_click="console.log('Clicked')",
                hx_on__before_request="alert('Alert!')",
            )
            """,
            language="python",
        ),
        Paragraph(
            t"The second one renders as {Code('hx-on--before-request')}, "
            t"which is {Link('fine with htmx', to='https://htmx.org/attributes/hx-on/')}."
        ),
        H3("Values and Headers"),
        Paragraph(
            t"{Code('hx_vals')} and {Code('hx_headers')} take a dictionary. Ludic "
            t"writes it as JSON and escapes the quotes:"
        ),
        CodeBlock(
            """
            button("Like", hx_post="/likes", hx_vals={"post": 5})
            button("Delete", hx_delete="/posts/5", hx_headers={"X-CSRF-Token": token})
            """,
            language="python",
        ),
        Paragraph(
            t"Text works too, for example {Code('hx_vals="js:{time: Date.now()}"')}. "
            t"It is code, so do not put a value of a user into it."
        ),
        H2("Setting up an HTMX-Enabled Page"),
        NumberedList(
            Item(
                t"{b('Include the HTMX library')}: Add the HTMX script to your base "
                t"HTML component",
                CodeBlock(
                    """
                    from typing import override

                    from ludic.attrs import NoAttrs
                    from ludic.catalog.pages import HtmlPage, Head, Body
                    from ludic.components import Component
                    from ludic.types import AnyChildren


                    class Page(Component[AnyChildren, NoAttrs]):
                        @override
                        def render(self) -> HtmlPage:
                            return HtmlPage(
                                Head(title="My App"),
                                Body(*self.children, htmx_version="2.0.11"),
                            )
                    """,
                    language="python",
                ),
            ),
            Item(
                t"{b(t'Use the {Code("Page")} component')}: Employ the Page component "
                t"as the foundation for your HTML documents to ensure they load the "
                t"necessary HTMX script."
            ),
        ),
        MessageWarning(
            Title(t"Default {Code('hx-swap')} Operation"),
            t"The default HTMX swap operation is set to {Code('outerHTML')} in all "
            t"pages based on the {Code('HtmlPage')} component. This is different "
            t"than HTMX default which is {Code('innerHTML')}.",
        ),
        H2("Sample Swap Operation"),
        Paragraph("Let's illustrate how to create a dynamic page with HTMX and Ludic:"),
        CodeBlock(
            """
            from ludic.html import b, div, p, button
            from ludic.web import LudicApp, Request

            from your_app.pages import Page

            app = LudicApp()

            @app.get("/")
            def homepage(request: Request) -> Page:
                return Page(
                    p(
                        "This is a simple example with one button performing the "
                        "hx-swap operation."
                    ),
                    button("Show Hidden Content", hx_get=request.url_path_for(content)),
                )

            @app.get("/content")
            def content() -> p:
                return p(b("This is the hidden content."))
            """,
            language="python",
        ),
        Paragraph("You can test the performed action here:"),
        Box(htmx_example(request)),
        H3("Explanation"),
        List(
            Item(
                t"{b('Button Behavior')}: Clicking the button triggers an HTTP GET "
                t"request to {Code('/content')}. The response replaces the original "
                t"button with the content returned from the {Code('/content')} "
                t"endpoint."
            ),
            Item(
                t"{b('Web Framework')}: Ludic acts as a web framework (built on "
                t"{Link('Starlette', to='https://www.starlette.io/')}), empowering you "
                t"to define endpoints and handle requests. Explore the {
                    Link('Web Framework', to=request.url_for('docs:web_framework').path)
                } "
                t"section of the documentation for in-depth information."
            ),
        ),
        H2("Headers"),
        Paragraph(
            "It is possible to append custom HTMX headers in responses, here is an "
            "example:"
        ),
        CodeBlock(
            """
            from ludic import types
            from ludic.html import p

            from your_app.server import app

            @app.get("/")
            def index() -> tuple[p, types.HXHeaders]:
                return p("Example"), {"HX-Location": {"path": "/", "target": "#test"}}
            """,
            language="python",
        ),
        Paragraph(
            t"You can also change the return type of your endpoint with {
                Code('tuple[div, types.Headers]')
            } which allows arbitrary headers, not just "
            t"HTMX-specific ones."
        ),
        H2("Empty Responses"),
        Paragraph(
            t"A handler for {Code('DELETE')} that returns nothing removes the target, "
            t"because htmx gets an empty page. For other methods, {Code('None')} "
            t"answers with the status 204, and htmx leaves the page as it is. To send "
            t"an empty page there, return an empty list. With the swap "
            t"{Code('outerHTML')}, the default of {Code('HtmlPage')}, it removes the "
            t"target. {Code('hx_swap="innerHTML"')} keeps the target and empties it:"
        ),
        CodeBlock(
            """
            from ludic.html import button, li

            @app.delete("/people/{id}")
            def delete_person(id: str) -> None:
                people.pop(id)

            @app.post("/results/clear")
            def clear_results() -> list[li]:
                return []

            button(
                "Clear",
                hx_post="/results/clear",
                hx_target="#results",
                hx_swap="innerHTML",
            )
            """,
            language="python",
        ),
        H2("Rendering JavaScript"),
        Paragraph(
            t"If a component needs JavaScript, write it in an event. Values belong in "
            t"a t-string, which writes them as data:"
        ),
        CodeBlock(
            """
            from ludic.html import button, div, h2, table

            from your_app.server import app

            @app.get("/data")
            def data() -> div:
                name = "O'Hara"
                return div(
                    h2("Data"),
                    table(...),
                    button("Click Here", on_click=t"alert({name})"),
                )
            """,
            language="python",
        ),
        Paragraph(
            t"In an f-string, a value of a user could run as code. {
                Link('Values in Code', to=request.url_path_for('docs:security'))
            } has the rules, also for {Code('hx_on_click')} and htmx 4."
        ),
        H2("Server-Sent Events"),
        Paragraph(
            t"With {
                Link(
                    'Server-Sent Events',
                    to='https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events',
                )
            }, the server can update a page that is already open. The page needs the {
                Link('SSE extension', to='https://htmx.org/extensions/sse/')
            } of htmx, and a handler returns a {Code('StreamingResponse')}. This app "
            t"sends a new number every second:"
        ),
        CodeBlock(
            r"""
            import asyncio
            import re
            from collections.abc import AsyncIterator

            from ludic.base import BaseElement
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.html import div, script
            from ludic.web import LudicApp
            from ludic.web.responses import StreamingResponse

            app = LudicApp()


            @app.get("/")
            async def index() -> HtmlPage:
                return HtmlPage(
                    Head(title="Counter"),
                    Body(
                        div(
                            div("Waiting", sse_swap="message", hx_swap="innerHTML"),
                            hx_ext="sse",
                            sse_connect="/events",
                        ),
                        script(
                            src="https://unpkg.com/htmx-ext-sse@2.2.4/sse.js",
                            defer=True,
                        ),
                        htmx_version="2.0.11",
                    ),
                    lang="en",
                )


            def to_event(element: BaseElement, name: str = "message") -> str:
                lines = re.split(r"\r\n?|\n", element.to_html())
                data = "".join(f"data: {line}\n" for line in lines)
                return f"event: {name}\n{data}\n"


            async def count() -> AsyncIterator[str]:
                value = 0
                while True:
                    yield to_event(div(t"Count: {value}"))
                    value += 1
                    await asyncio.sleep(1)


            @app.get("/events")
            async def events() -> StreamingResponse:
                return StreamingResponse(count(), media_type="text/event-stream")
            """,
            language="python",
        ),
        Paragraph(
            t"Save it as {Code('app.py')} and run {Code('uvicorn app:app')}. It needs "
            t"only {Code('ludic[full]')}. Three parts are easy to miss:"
        ),
        List(
            Item(
                t"{b(t'Every line of the HTML needs its own {Code("data:")}')}. The "
                t"browser ignores a line without it, so a part of the text is lost. "
                t"An empty line ends the event, so a text from a user could start an "
                t"event of its own. {Code('to_event')} prevents both."
            ),
            Item(
                t"{b(t'Keep {Code('hx_swap="innerHTML"')}')}. {Code('HtmlPage')} sets "
                t"the default swap to {Code('outerHTML')}. The first event would then "
                t"replace the whole element that has {Code('sse_swap')}, and the next "
                t"events would have no target."
            ),
            Item(
                t"{b(t'Load the extension with {Code("defer")}')}. {Code('Body')} puts "
                t"htmx at the end of the page, and the extension has to run after it."
            ),
        ),
        Paragraph(
            t"This stream never ends. If yours does, the browser connects again and "
            t"starts it from the beginning. To prevent it, add "
            t"{Code('sse_close="done"')} next to {Code('sse_connect')} and send a last "
            t"event with this name: {Code('to_event(div(), "done")')}."
        ),
        Paragraph(
            t"The package {
                Link('sse-starlette', to='https://github.com/sysid/sse-starlette')
            } can write the events for you: {
                Code('from sse_starlette import EventSourceResponse, ServerSentEvent')
            }. A handler can return its {Code('EventSourceResponse')} directly."
        ),
        Paragraph(
            t"There is also a {
                Link(
                    'similar example on GitHub',
                    to=f'{config.GITHUB_REPO_URL}/blob/main/examples/server_sent_events.py',
                )
            }."
        ),
        request=request,
        active_item="htmx",
    )


def htmx_example(request: Request) -> Stack:
    return Stack(
        Paragraph(
            t"This is a simple example with one button performing the "
            t"{Code('hx-swap')} operation."
        ),
        Cluster(
            Button(
                "Show Hidden Content",
                hx_get=request.url_for("docs:htmx_content").path,
            ),
            classes=["centered"],
        ),
    )


def htmx_content() -> Paragraph:
    return Paragraph(b("This is the hidden content."))
