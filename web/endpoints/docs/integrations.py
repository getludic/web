from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List, NumberedList
from ludic.catalog.messages import Message, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b
from ludic.web import Request

from web import config
from web.pages import Page


def integrations(request: Request) -> Page:
    styles_url = request.url_path_for("docs:styles")
    web_framework_url = request.url_path_for("docs:web_framework")
    return Page(
        H1("Other Integrations"),
        Paragraph(
            t"This guide will walk you through the process of integrating the Ludic "
            t"framework with other projects (aside from Starlette integration, which "
            t"is covered in the {
                Link('Web Framework', to=request.url_for('docs:web_framework').path)
            } section of the "
            t"documentation). Here is the list of currently supported integrations:"
        ),
        List(
            Item(Link("FastAPI", to="#fastapi")),
            Item(Link("Django", to="#django")),
            Item(Link("Jinja2 Templates", to="#jinja2")),
            Item(Link("Django Templates", to="#django-templates")),
        ),
        H2("FastAPI", id="fastapi"),
        Paragraph(
            "This guide will walk you through integrating the Ludic framework with a "
            "FastAPI project. We will cover the necessary setup steps and provide "
            "examples of how to use Ludic in your FastAPI application."
        ),
        H3("Installation"),
        Paragraph("To install Ludic with FastAPI support, use the following command:"),
        CodeBlock('pip install "ludic[fastapi]"', language="sh"),
        H3("Setup"),
        Paragraph(
            t"Integrating Ludic with {Code('FastAPI')} is straightforward. Simply "
            t"configure the {Code('LudicRoute')} route class:"
        ),
        CodeBlock(
            """
            from fastapi import FastAPI
            from ludic.contrib.fastapi import LudicRoute

            app = FastAPI()
            app.router.route_class = LudicRoute
            """,
            language="python",
        ),
        H3("Creating Endpoints with Ludic"),
        Paragraph("You can return Ludic components directly from FastAPI endpoints:"),
        CodeBlock(
            """
            from fastapi import FastAPI
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.contrib.fastapi import LudicRoute
            from ludic.html import b, h1, main, p

            app = FastAPI()
            app.router.route_class = LudicRoute

            @app.get("/")
            def index() -> HtmlPage:
                return HtmlPage(
                    Head(title="My Page"),
                    Body(main(h1("My Homepage"), p(t"Hello {b('World!')}"))),
                    lang="en",
                )
            """,
            language="python",
        ),
        H3("Using Predefined Components"),
        Paragraph("You can also use predefined components from Ludic's catalog:"),
        CodeBlock(
            """
            import json
            from fastapi import FastAPI, Request
            from ludic.attrs import GlobalAttrs
            from ludic.catalog.pages import HtmlPage, Head, Body
            from ludic.catalog.headers import H1
            from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
            from ludic.catalog.layouts import Center, Stack
            from ludic.components import Component
            from ludic.types import AnyChildren
            from ludic.contrib.fastapi import LudicRoute

            app = FastAPI()
            app.router.route_class = LudicRoute

            class MyPage(Component[AnyChildren, GlobalAttrs]):
                def render(self) -> HtmlPage:
                    return HtmlPage(
                        Head(title="My Page"),
                        Body(
                            Center(
                                Stack(*self.children, **self.attrs),
                                style={"padding-block": self.theme.sizes.xxl},
                            ),
                            htmx_version="2.0.11",
                        ),
                    )

            @app.get("/")
            async def index_with_components(request: Request) -> MyPage:
                query_params = dict(request.query_params)
                return MyPage(
                    H1("Demo Using The Catalog"),
                    Paragraph(
                        t"This page is using components from "
                        t"{Link('Ludic framework.', to='https://getludic.dev')}"
                    ),
                    Paragraph(t"Here is the content of {Code('request.query_params')}"),
                    CodeBlock(json.dumps(query_params, indent=4), language="json"),
                )
            """,
            language="python",
        ),
        Paragraph(
            t"These pages contain the styles of the components. To link to them "
            t"instead, see {
                Link(
                    'Linked Styles In Other Frameworks',
                    to=f'{styles_url}#linked-styles-in-other-frameworks',
                )
            }."
        ),
        H3("Status and Headers"),
        Paragraph(
            t"Return a pair of an element and a status, of an element and headers, or "
            t"all three. The argument {Code('status_code')} of a route works too:"
        ),
        CodeBlock(
            """
            from ludic.html import p

            @app.get("/orders/{id}")
            def order(id: int) -> tuple[p, int]:
                return p(t"Order {id} does not exist."), 404

            @app.post("/orders")
            def create_order() -> tuple[p, int, dict[str, str]]:
                return p("Saved."), 201, {"HX-Trigger": "orderCreated"}

            @app.post("/notes", status_code=201)
            def create_note() -> p:
                return p("Saved.")
            """,
            language="python",
        ),
        H3("Lists, T-Strings and Nothing"),
        Paragraph(
            t"A handler can also return a list or a generator of elements, a t-string "
            t"or {Code('Safe')}, as {
                Link('in LudicApp', to=f'{web_framework_url}#handler-responses')
            }. Everything else stays JSON, as usual in FastAPI:"
        ),
        CodeBlock(
            """
            from ludic.html import li

            @app.get("/names")
            def names() -> list[li]:
                return [li(name) for name in ("Ann", "Bob")]

            @app.delete("/names/{id}")
            def delete_name(id: int) -> None:
                ...  # htmx gets an empty page and removes the target

            @app.delete("/drafts/{id}", status_code=204)
            def delete_draft(id: int) -> None:
                ...  # htmx leaves the page as it is

            @app.post("/drafts/{id}/close")
            def close_draft(id: int) -> tuple[None, int]:
                return None, 204  # the same
            """,
            language="python",
        ),
        Paragraph(
            t"Without a return type, {Code('None, 204')} is an empty response only for "
            t"a request from htmx. Other requests get it as JSON."
        ),
        H3("Cookies and Headers"),
        Paragraph(
            t"Set them in the parameter {Code('response')}, as in the documentation of "
            t"FastAPI:"
        ),
        CodeBlock(
            """
            from fastapi import Response
            from ludic.html import p

            @app.post("/language/{code}")
            def set_language(code: str, response: Response) -> p:
                response.set_cookie("language", code)
                return p("Saved.")
            """,
            language="python",
        ),
        Paragraph(
            t"Handlers can be functions, methods, objects with {Code('__call__')} and "
            t"{Code('functools.partial')}."
        ),
        H3("Forms"),
        Paragraph("Forms need a few more packages:"),
        CodeBlock('pip install "ludic[full,fastapi]"', language="sh"),
        Paragraph("Without them, the parser does not notice that a field is missing."),
        Paragraph(
            t"A handler takes a {Code('Parser')} or a {Code('ListParser')}, as in a "
            t"{Code('LudicApp')}. {
                Link('Forms', to=request.url_path_for('docs:forms'))
            } describes the types, the messages and the fields. The return type "
            t"can be a union, for example of a form and a redirect:"
        ),
        CodeBlock(
            """
            from typing import Annotated

            from fastapi.responses import RedirectResponse
            from ludic.attrs import Attrs
            from ludic.catalog.buttons import ButtonPrimary
            from ludic.catalog.forms import FieldMeta, Form, create_fields
            from ludic.web.parsers import Parser, ValidationError

            class ContactAttrs(Attrs):
                name: Annotated[str, FieldMeta()]
                age: Annotated[int, FieldMeta(type="number")]

            @app.post("/contacts")
            def create_contact(
                data: Parser[ContactAttrs],
            ) -> Form | RedirectResponse:
                try:
                    contact = data.validate()
                except ValidationError as error:
                    fields = create_fields(
                        data.form_data, spec=ContactAttrs, errors=error.errors
                    )
                    return Form(
                        *fields,
                        ButtonPrimary("Save"),
                        method="post",
                        action="/contacts",
                    )
                ...  # save the contact
                return RedirectResponse("/", status_code=303)
            """,
            language="python",
        ),
        Paragraph(
            t"A function for {Code('Depends')} cannot take a {Code('Parser')}. Create "
            t"it there from the form of the request:"
        ),
        CodeBlock(
            """
            from fastapi import Request

            async def get_contact(request: Request) -> ContactAttrs:
                return Parser[ContactAttrs](await request.form()).validate()
            """,
            language="python",
        ),
        H3("Manual Response Handling"),
        Paragraph(t"If you need more control, use {Code('LudicResponse')} explicitly:"),
        CodeBlock(
            """
            from fastapi import FastAPI
            from ludic.html import p
            from ludic.contrib.fastapi import LudicResponse, LudicRoute

            app = FastAPI()
            app.router.route_class = LudicRoute

            @app.get("/custom")
            def custom_response() -> LudicResponse:
                return LudicResponse(
                    p("Hello, World!"),
                    status_code=201,
                    headers={"X-Custom-Header": "Ludic"}
                )
            """,
            language="python",
        ),
        H3("Example"),
        Paragraph("You can check a working FastAPI example:"),
        List(
            Item(
                Link(
                    "in the examples section",
                    to=request.url_path_for("examples:cascading_selects"),
                )
            ),
            Item(
                Link(
                    "source code on GitHub",
                    to=f"{config.GITHUB_REPO_URL}/blob/main/examples/fastapi_example.py",
                )
            ),
        ),
        H2("Django", id="django"),
        Paragraph(
            "This guide will walk you through integration of the Ludic framework with "
            "a Django project. We will cover the necessary setup steps, how to "
            "configure middleware, and provide examples of how to use Ludic in your "
            "Django views."
        ),
        H3("Installation"),
        Paragraph("First, you need to install Ludic. You can do this using pip:"),
        CodeBlock('pip install "ludic[django]"'),
        H3("Middleware Configuration"),
        Paragraph(
            "To use Ludic with Django, you need to add the Ludic middleware to your "
            "Django settings. This middleware helps manage the Ludic elements during "
            "the request-response cycle, clean up cache, and so on.",
        ),
        NumberedList(
            Item(t"Open your {Code('settings.py')} file."),
            Item(t"Add {Code('LudicMiddleware')} to the {Code('MIDDLEWARE')} list:"),
        ),
        CodeBlock(
            """
            MIDDLEWARE = [
                # other middlewares...
                "ludic.contrib.django.LudicMiddleware",
            ]
            """,
            language="python",
        ),
        H3("Creating Views with Ludic"),
        Paragraph(
            t"Let's create a simple HTML page using Ludic elements in a Django view. "
            t"Here is the content of the {Code('views.py')} file rendering a valid "
            t"HTML page:"
        ),
        CodeBlock(
            """
            from django.http import HttpRequest
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.contrib.django import LudicResponse
            from ludic.html import b, h1, main, p


            def index(request: HttpRequest) -> LudicResponse:
                return LudicResponse(
                    HtmlPage(
                        Head(title="My Page"),
                        Body(main(h1("My Homepage"), p(t"Hello {b("World!")}"))),
                        lang="en",
                    )
                )
            """,
            language="python",
        ),
        Paragraph(
            t"However, you are not limited to {Code('ludic.html')} module. You can "
            t"build your own {
                Link('components', to=request.url_for('docs:components').path)
            } or use the ones available "
            t"in the {Link('catalog', to=request.url_for('catalog:index').path)}. "
            t"Here is a simple example creating a page component and using it in a "
            t"view:"
        ),
        CodeBlock(
            """
            import json

            from django.http import HttpRequest
            from ludic.attrs import GlobalAttrs
            from ludic.catalog.layouts import Center, Stack
            from ludic.catalog.pages import HtmlPage, Head, Body
            from ludic.catalog.headers import H1
            from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
            from ludic.components import Component
            from ludic.contrib.django import LudicResponse
            from ludic.types import AnyChildren


            class MyPage(Component[AnyChildren, GlobalAttrs]):
                def render(self) -> HtmlPage:
                    return HtmlPage(
                        Head(title="My Page"),
                        Body(
                            Center(
                                Stack(*self.children, **self.attrs),
                                style={"padding-block": self.theme.sizes.xxl},
                            ),
                            htmx_version="2.0.11",
                        ),
                    )


            def index_with_components(request: HttpRequest) -> LudicResponse:
                return LudicResponse(
                    MyPage(
                        H1("Demo Using The Catalog"),
                        Paragraph(
                            t"This page is using components from "
                            t"{Link("Ludic framework.", to="https://getludic.dev")}"
                        ),
                        Paragraph(t"Here is the content of {Code("request.GET")}:"),
                        CodeBlock(
                            json.dumps(request.GET.dict(), indent=4),
                            language="json",
                        ),
                    )
                )
            """,
            language="python",
        ),
        Message(
            Title(b(t"Note about {Code('LudicResponse')}")),
            t"If you keep the {Code('LudicMiddleware')} in the {Code('MIDDLEWARE')} "
            t"variable as the last, you can directly return Ludic components in your "
            t"views, without wrapping them in the {Code('LudicResponse')} class.",
        ),
        Paragraph(
            t"{Code('LudicResponse("text")')} escapes the text like an element does. "
            t"The values in a t-string are written for the {Code('content_type')} of "
            t"the response, for example as data in {Code('text/javascript')}. {
                Link(
                    'Values in Code',
                    to=f'{request.url_path_for("docs:security")}#responses',
                )
            } has an example."
        ),
        H3("Forms", id="django-forms"),
        Paragraph("Forms need a few more packages:"),
        CodeBlock('pip install "ludic[full,django]"', language="sh"),
        Paragraph("Without them, the parser does not notice that a field is missing."),
        Paragraph(
            t"Give {Code('request.POST')} to a {Code('Parser')}. {
                Link('Forms', to=request.url_path_for('docs:forms'))
            } describes the types, the messages and the fields. The view shows the "
            t"empty form, and shows it again with the messages if something is wrong:"
        ),
        CodeBlock(
            """
            from typing import Annotated

            from django.http import HttpRequest, HttpResponse
            from django.middleware.csrf import get_token
            from django.shortcuts import redirect
            from ludic.attrs import Attrs
            from ludic.catalog.buttons import ButtonPrimary
            from ludic.catalog.forms import FieldMeta, Form, create_fields
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.contrib.django import LudicResponse
            from ludic.html import input
            from ludic.web.parsers import Parser, ValidationError


            class ContactAttrs(Attrs):
                name: Annotated[str, FieldMeta()]
                age: Annotated[int, FieldMeta(type="number")]


            def create_contact(request: HttpRequest) -> HttpResponse:
                data = Parser[ContactAttrs](request.POST)
                errors: dict[str, str] = {}

                if request.method == "POST":
                    try:
                        contact = data.validate()
                    except ValidationError as error:
                        errors = error.errors
                    else:
                        ...  # save the contact
                        return redirect("/")

                token = input(
                    type="hidden", name="csrfmiddlewaretoken", value=get_token(request)
                )
                fields = create_fields(data.form_data, spec=ContactAttrs, errors=errors)
                return LudicResponse(
                    HtmlPage(
                        Head(title="New Contact"),
                        Body(Form(token, *fields, ButtonPrimary("Save"), method="post")),
                        lang="en",
                    )
                )
            """,  # noqa: E501
            language="python",
        ),
        List(
            Item(
                t"The form needs the hidden field with the token. Without it, Django "
                t"answers with the status 403."
            ),
            Item(
                t"Files are only in {Code('request.FILES')}, which {Code('Parser')} "
                t"does not read."
            ),
        ),
        H2("Jinja2 Templates", id="jinja2"),
        Paragraph(
            "You can try Ludic on one button or table row of an app that renders "
            "Jinja2 templates, and keep the rest as it is. The app has to run on "
            "Python 3.14+. Pass the element to the template like any other value:"
        ),
        CodeBlock(
            """
            from fastapi import FastAPI, Request
            from fastapi.responses import HTMLResponse
            from fastapi.templating import Jinja2Templates
            from ludic.catalog.buttons import Button, ButtonPrimary
            from ludic.html import style, td, tr

            app = FastAPI()
            templates = Jinja2Templates(directory="templates")


            @app.get("/")
            def index(request: Request) -> HTMLResponse:
                context = {
                    "row": tr(td("Tom & Jerry"), td(ButtonPrimary("Edit"))),
                    "styles": style.from_components(Button, ButtonPrimary),
                }
                return templates.TemplateResponse(request, "index.html", context)
            """,
            language="python",
        ),
        Paragraph(t"This is the file {Code('templates/index.html')}:"),
        CodeBlock(
            """
            <!DOCTYPE html>
            <html lang="en">
              <head>
                <title>People</title>
                {{ styles }}
              </head>
              <body>
                <table>{{ row }}</table>
              </body>
            </html>
            """,
            language="html",
        ),
        Paragraph(
            t"In Starlette, import {Code('Jinja2Templates')} from "
            t"{Code('starlette.templating')}. The template does not need the filter "
            t"{Code('safe')}: elements have the method {Code('__html__')}, which "
            t"tells Jinja2 that they are HTML. Ludic has already escaped the text in "
            t"them."
        ),
        H3("Autoescaping And Strings"),
        List(
            Item(
                t"{b('Pass the element, not a string.')} {Code("f'{row} text'")} and "
                t"{Code('row.to_html()')} return a plain string, so Jinja2 escapes it "
                t"and visitors see the tags as text. In Ludic 1.5.0 and older, "
                t"{Code('str(row)')} does too."
            ),
            Item(
                t"{b('Write elements only between tags.')} Quotes in their text are "
                t"not escaped, so inside of an attribute they can end it and add other "
                t"attributes. Use {Code('{{ row|forceescape }}')} there."
            ),
            Item(
                t"{b('Without autoescaping')}, elements render the same, but Jinja2 "
                t"does not escape any other value in the template. "
                t"{Code('Jinja2Templates(directory=...)')} turns autoescaping on for "
                t"files ending with {Code('.html')}, {Code('.htm')} and "
                t"{Code('.xml')}. Files with other endings, such as "
                t"{Code('index.html.j2')}, are not autoescaped. "
                t"{Code('jinja2.Environment()')} has it off by default."
            ),
        ),
        H3("Styles Of Components"),
        Paragraph(
            t"Elements from {Code('ludic.html')} have no styles. The styles of "
            t"components are not part of their HTML, so the page needs them "
            t"separately, as {Code('styles')} in the example:"
        ),
        List(
            Item(
                t"{Code('style.from_components')} adds only the components you name. "
                t"Name also those they inherit from or render inside: "
                t"{Code('ButtonPrimary')} has only the colors, the rest is in "
                t"{Code('Button')}."
            ),
            Item(
                t"Do not use {Code('style.load')} here. It adds the styles of all "
                t"imported components, and those of {Code('HtmlPage')} change the "
                t"whole page."
            ),
            Item(
                t"The catalog uses short class names such as {Code('btn')}. If your "
                t"CSS has the same ones, for example from Bootstrap, the styles mix."
            ),
        ),
        H2("Django Templates", id="django-templates"),
        Paragraph(
            t"Django templates work the same way. This view renders the file "
            t"{Code('templates/index.html')} from the Jinja2 example above without "
            t"changes:"
        ),
        CodeBlock(
            """
            from django.http import HttpRequest, HttpResponse
            from django.shortcuts import render
            from ludic.catalog.buttons import Button, ButtonPrimary
            from ludic.html import style, td, tr


            def index(request: HttpRequest) -> HttpResponse:
                context = {
                    "row": tr(td("Tom & Jerry"), td(ButtonPrimary("Edit"))),
                    "styles": style.from_components(Button, ButtonPrimary),
                }
                return render(request, "index.html", context)
            """,
            language="python",
        ),
        List(
            Item(
                t"{b('Between tags')}, write {Code('{{ row }}')}. This works from "
                t"Ludic 1.5.1, and from 0.5.26 for Python 3.12 and 3.13. Older "
                t"versions need {Code('{{ row|safe }}')} and "
                t"{Code('{{ styles|safe }}')}, otherwise visitors see the tags as "
                t"text."
            ),
            Item(
                t"{b('Inside of an attribute')}, write "
                t"{Code('title="{{ row|force_escape }}"')}. Without the filter, a "
                t"quote in the text can end the attribute."
            ),
        ),
        request=request,
        active_item="integrations",
    )
