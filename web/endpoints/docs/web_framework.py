from ludic.catalog.headers import H1, H2, H3, H4
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import MessageWarning, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.html import b, i
from ludic.web import Request

from web.pages import Page


def web_framework(request: Request) -> Page:
    checks_url = request.url_path_for("docs:checks")
    forms_url = request.url_path_for("docs:forms")
    htmx_url = request.url_path_for("docs:htmx")
    styles_url = request.url_path_for("docs:styles")
    return Page(
        H1("Web Framework"),
        Paragraph(
            t"The Ludic library provides wrappers around {
                Link('Starlette', to='https://www.starlette.io/')
            } framework to make it "
            t"easy to write asynchronous web applications based on HTMX and "
            t"Ludic Components."
        ),
        Paragraph(
            t"Ludic includes an application class {Code('LudicApp')} that "
            t"holds the routes, the middleware and the styles. Create an instance:"
        ),
        CodeBlock(
            """
            from ludic.web import LudicApp

            app = LudicApp()
            """,
            language="python",
        ),
        Paragraph(
            t"The {Code('LudicApp')} class supports the same parameters as the "
            t"{Code('Starlette')} class from the {i('Starlette')} framework."
        ),
        H2("Routing"),
        Paragraph(
            t"To register handlers in your app, you can use the {Code('routes')} "
            t"arguments of the {Code('LudicApp')} class like this:"
        ),
        CodeBlock(
            """
            from ludic.html import p
            from ludic.web import LudicApp, Request
            from ludic.web.routing import Route

            def homepage(request: Request) -> p:
                return p("Hello, world!")

            routes = [
                Route("/", homepage),
            ]

            app = LudicApp(debug=True, routes=routes)
            """,
            language="python",
        ),
        Paragraph(
            "Alternatively, you can use a method decorator to register an endpoint:"
        ),
        CodeBlock(
            """
            from ludic.html import p
            from ludic.web import LudicApp, Request

            app = LudicApp(debug=True)

            @app.get("/")
            def homepage(request: Request) -> p:
                return p("Hello, world!")
            """,
            language="python",
        ),
        H3("The Application Instance"),
        Paragraph(
            i("class"),
            " ",
            Code("ludic.web.LudicApp"),
            i(
                "(debug=False, routes=None, middleware=None, exception_handlers=None, "
                "on_startup=None, on_shutdown=None, lifespan=None, link_styles=True)"
            ),
        ),
        Paragraph("Creates an application instance."),
        H4("Parameters"),
        Paragraph(
            t"The list of parameters can be found in the {
                Link(
                    'Starlette documentation',
                    to='https://www.starlette.io/applications/#instantiating-the-application',
                )
            }. Ludic adds or extends these:"
        ),
        List(
            Item(
                t"{Code('debug=True')} also turns on the {
                    Link('checks during development', to=checks_url)
                }."
            ),
            Item(
                t"{Code('link_styles=False')} puts the styles in every page instead of "
                t"{Link('linking to them', to=f'{styles_url}#linked-styles')}."
            ),
        ),
        H4("Methods"),
        List(
            Item(
                Code("app.register_route"),
                i('(path: str, method: str = "GET")'),
                " – decorator to register function based endpoint handler",
            ),
            Item(
                Code("app.get"),
                i("(path: str, **kwargs: Any)"),
                " – decorator to register function endpoint handling GET HTTP method",
            ),
            Item(
                Code("app.post"),
                i("(path: str, **kwargs: Any)"),
                " – decorator to register function endpoint handling POST HTTP method",
            ),
            Item(
                Code("app.put"),
                i("(path: str, **kwargs: Any)"),
                " – decorator to register function endpoint handling PUT HTTP method",
            ),
            Item(
                Code("app.patch"),
                i("(path: str, **kwargs: Any)"),
                " – decorator to register function endpoint handling PATCH HTTP method",
            ),
            Item(
                Code("app.delete"),
                i("(path: str, **kwargs: Any)"),
                " – decorator to register function endpoint handling DELETE HTTP ",
                "method",
            ),
            Item(
                Code("app.endpoint"),
                i("(path: str)"),
                " – decorator to register component based endpoint",
            ),
            Item(
                Code("app.add_route"),
                i("(path: str, route: Callable[..., Any], methods: list[str], ...)"),
                " – register any endpoint handler",
            ),
            Item(
                Code("app.url_path_for"),
                i("(endpoint: str | Callable[..., Any], /, **path_params: Any)"),
                " – get the path of a handler, see ",
                Link("Addresses of Handlers", to="#addresses-of-handlers"),
            ),
            Item(
                Code("app.exception_handler"),
                i("(exc_class_or_status_code: int | type[Exception])"),
                " – register exception handler",
            ),
        ),
        H2("Endpoints"),
        Paragraph("There are two types of endpoints:"),
        List(
            Item(Link("Function-Based", to="#function-based")),
            Item(Link("Component-Based", to="#component-based")),
        ),
        H3("Function-Based"),
        Paragraph(
            t"These are functions returning Ludic components, a tuple or the "
            t"{Link("Starlette's Response class", to='https://www.starlette.io/responses/')}."
        ),
        Paragraph("Here are some examples of function handlers registered in Ludic:"),
        CodeBlock(
            """
            from ludic.web.datastructures import FormData
            from ludic.web.exceptions import NotFoundError

            from your_app.database import db
            from your_app.pages import Page
            from your_app.models import Person
            from your_app.components import Header


            @app.get("/people/{id}")
            async def show_person(id: str) -> Page:
                person: Person | None = db.people.get(id)

                if person is None:
                    raise NotFoundError("Contact not found")

                return Page(
                    Header(person.name),
                    ...
                )


            @app.post("/people/")
            async def register_person(data: FormData) -> tuple[Page, int]:
                person: Person = Person.objects.create(**data)
                return await show_person(person.id), 201
            """,
            language="python",
        ),
        H3("Component-Based"),
        Paragraph(
            t"While it is possible to use function-based handlers everywhere, in the "
            t"case of HTMX-based web applications, we want to also create a lot of "
            t"endpoints rendering single form elements, tables, and so on. We don't "
            t"need to always return the whole HTML document in {Code('<html>')} tag. "
            t"We could use function-based handlers for that, however, it is often "
            t"better to think of endpoints as just other components."
        ),
        Paragraph(
            "Component-based endpoints can only have one generic argument which is "
            "the type of attributes. They cannot have children."
        ),
        Paragraph("Here is an example where we create two component-based endpoints:"),
        CodeBlock(
            """
            from typing import Self, override

            from ludic.catalog.buttons import ButtonDanger, ButtonPrimary
            from ludic.catalog.forms import Form
            from ludic.catalog.items import Pairs
            from ludic.html import div
            from ludic.web import Endpoint
            from ludic.web.datastructures import FormData

            from your_app.attrs import ContactAttrs
            from your_app.components import Body, Header
            from your_app.database import db
            from your_app.pages import Page


            @app.get("/")
            async def index() -> Page:
                return Page(
                    Header("Click To Edit"),
                    Body([await Contact.get(id) for id in db.contacts]),
                )


            @app.endpoint("/contacts/{id}")
            class Contact(Endpoint[ContactAttrs]):
                @classmethod
                async def get(cls, id: str) -> Self:
                    contact = db.contacts.get(id)
                    return cls(**contact.as_dict())

                @classmethod
                async def put(cls, id: str, data: FormData) -> Self:
                    contact = db.contacts.get(id)
                    contact.update(**data)
                    return await cls.get(id)

                @override
                def render(self) -> div:
                    return div(
                        Pairs(items=self.attrs.items()),
                        ButtonPrimary(
                            "Click To Edit",
                            hx_get=self.url_for(ContactForm).path,
                        ),
                        hx_target="this",
                    )


            @app.endpoint("/contacts/{id}/form/")
            class ContactForm(Endpoint[ContactAttrs]):
                @classmethod
                async def get(cls, id: str) -> Self:
                    contact = db.contacts.get(id)
                    return cls(**contact.as_dict())

                @override
                def render(self) -> Form:
                    return Form(
                        # ... form fields definition here ...,
                        ButtonPrimary("Submit"),
                        ButtonDanger("Cancel", hx_get=self.url_for(Contact).path),
                        hx_put=self.url_for(Contact).path,
                        hx_target="this",
                    )
            """,
            language="python",
        ),
        Paragraph(
            t"One benefit of this approach is that you can create components that "
            t"generate the URL path for other component-based endpoints with the "
            t"{Code('url_for')} method. It fills in the parameters of the path from "
            t"the attributes, if both endpoints have the same type of attributes."
        ),
        H2("Addresses of Handlers"),
        Paragraph(
            t"Pass the handler itself to {Code('request.url_path_for')}, together with "
            t"the parameters of its path:"
        ),
        CodeBlock(
            """
            from ludic.html import a, button, div, p
            from ludic.web import LudicApp, Request

            app = LudicApp()


            @app.get("/users/{id:int}")
            def detail(id: int) -> p:
                return p(t"User {id}")


            @app.get("/")
            def index(request: Request) -> div:
                url = request.url_path_for(detail, id=1)  # "/users/1"
                return div(
                    a("Profile", href=url),
                    button("Refresh", hx_get=f"{url}?tab=posts"),
                )
            """,
            language="python",
        ),
        Paragraph(
            "The address always leads to this very handler, even if another module has "
            "a function of the same name. It can be a function, a method or an "
            "endpoint class, registered in this app, in a mounted one or in a router "
            "included in FastAPI. If the parameters do not fit, the error says which "
            "ones the path needs."
        ),
        Paragraph(
            t"Outside of a request, {Code('app.url_path_for(detail, id=1)')} does the "
            t"same. Inside of an {Code('Endpoint')}, "
            t"{Code('self.url_for(Item).path')} also fills in the parameters from its "
            t"attributes."
        ),
        H3("When to Use a Name"),
        Paragraph(
            "Use a name for a route without a handler of yours, such as static files, "
            "or when importing the handler would create a circular import:"
        ),
        CodeBlock(
            """
            from starlette.staticfiles import StaticFiles

            app.mount("/static", StaticFiles(directory="static"), name="static")

            app.url_path_for("static", path="style.css")  # "/static/style.css"
            """,
            language="python",
        ),
        Paragraph(
            t"A name leads to the first route that has it, so choose a unique one: "
            t"{Code('@app.get("/users", name="users")')}. For a route in a mounted "
            t"app, write the name of the mount before it: {Code('"admin:users"')}."
        ),
        H3("Parameters and Queries"),
        Paragraph(
            t"The parameters are quoted, so a value always stays in its part of the "
            t"path. Do not quote it yourself: with {Code('name="Who?"')}, the address "
            t"is {Code('/users/Who%3F')}. A value with a slash needs a route that "
            t"allows it, such as {Code('/files/{name:path}')}. For another route, "
            t"{Code('url_path_for')} raises an error that says so."
        ),
        Paragraph(
            t"For the same reason, a query does not belong in a parameter. Add it "
            t"after the address, and use {Code('urlencode')} for values that come from "
            t"users:"
        ),
        CodeBlock(
            """
            from urllib.parse import urlencode

            f"{request.url_path_for('static', path='style.css')}?v=3"
            f"{request.url_path_for(search)}?{urlencode({'q': text})}"
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('request.url_for')} returns the same address with the scheme and "
            t"the host of the request. Prefer {Code('url_path_for')} for links inside "
            t"of the app."
        ),
        MessageWarning(
            Title("The host comes from the request"),
            Paragraph(
                t"{Code('request.url_for')} takes the host from the {Code('Host')} "
                t"header, and a client can send any host there. An address in an email "
                t"or in a cached page could then lead to a foreign server. If you need "
                t"full addresses:"
            ),
            List(
                Item(
                    t"Add {Code('TrustedHostMiddleware')} from "
                    t"{Code('starlette.middleware.trustedhost')} with your "
                    t"{Code('allowed_hosts')}. It rejects requests for other hosts."
                ),
                Item(
                    t"Behind a proxy, let the server accept {Code('X-Forwarded-*')} "
                    t"headers only from that proxy, for example with "
                    t"{Code('--forwarded-allow-ips')} of uvicorn."
                ),
            ),
            Paragraph("The same is true for FastAPI."),
        ),
        H2("Requests and Responses"),
        H3("Handler Responses"),
        Paragraph("A handler can return:"),
        List(
            Item(t"{b('An element')} or a component."),
            Item(
                t"{b('A list or a generator')} of elements, for example rows for the "
                t"end of a table."
            ),
            Item(
                t"{b('A t-string')}, such as {Code('t"Hello {b(name)}"')}. Its text is "
                t"escaped, also tags that you write in it, so use elements for them. "
                t"With the header {Code('{"Content-Type": "text/javascript"}')}, it is "
                t"JavaScript and its values are data, see {
                    Link(
                        'Values in Code',
                        to=f'{request.url_path_for("docs:security")}#responses',
                    )
                }."
            ),
            Item(
                t"{b('Safe')} from {Code('ludic.types')} and the result of "
                t"{Code('to_html()')}, which are finished HTML. Never put in "
                t"{Code('Safe')} what a user wrote. Any other text is a plain text."
            ),
            Item(
                t"{b('A response')} of {
                    Link('Starlette', to='https://www.starlette.io/responses/')
                }, such as {Code('RedirectResponse')} or {Code('JSONResponse')}."
            ),
            Item(
                t"{b('Nothing')}. The answer is 204, or an empty page when htmx sends "
                t"{Code('DELETE')}, see {
                    Link('Empty Responses', to=f'{htmx_url}#empty-responses')
                }."
            ),
        ),
        Paragraph(
            "All of them except a response can have a status, headers or both. The "
            "return type can be a union:"
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import Form
            from ludic.html import li, p
            from starlette.responses import RedirectResponse

            @app.get("/names")
            def names() -> list[li]:
                return [li(name) for name in ("Ann", "Bob")]

            @app.post("/names")
            def add_name() -> tuple[list[li], int]:
                return [li("Eve")], 201

            @app.get("/orders/{id:int}")
            def order(id: int) -> tuple[p, int, dict[str, str]]:
                return p("Not found."), 404, {"Cache-Control": "no-store"}

            @app.post("/orders")
            def create_order(data: Parser[OrderAttrs]) -> Form | RedirectResponse:
                ...  # the form with errors, or a redirect
            """,
            language="python",
        ),
        H3("Handler Arguments"),
        Paragraph(
            "Here is a list of arguments that your handlers can optionally define "
            "(they need to be correctly type-annotated):"
        ),
        List(
            Item(
                Code("<name>: <type>"),
                " a parameter of the path. Write only those that the handler uses",
            ),
            Item(
                Code("<name>: str | None"),
                " a parameter of the query string, see ",
                Link("Query Parameters", to="#query-parameters"),
            ),
            Item(
                Code("request: Request"),
                t" the Ludic's slightly modified {Code('ludic.web.requests.Request')} ",
                t"class based on {Link("Starlette's one", to='https://www.starlette.io/requests/')}",
            ),
            Item(
                Code("params: QueryParams"),
                " contain query string parameters and can be imported from ",
                Code("ludic.web.datastructures.QueryParams"),
            ),
            Item(
                Code("data: FormData"),
                " an immutable multi-dict, containing both file uploads and text input "
                "from form submission",
            ),
            Item(
                Code("data: Parser[<attrs>]"),
                " a form with checked and converted values, see ",
                Link("Forms", to=forms_url),
            ),
            Item(
                Code("headers: Headers"),
                " HTTP headers exposed as an immutable, case-insensitive, multi-dict",
            ),
        ),
        H3("Query Parameters"),
        Paragraph(
            t"An argument annotated with {Code('str | None')} gets the value of the "
            t"query parameter with the same name. When the parameter is missing, the "
            t"argument gets its default value, or {Code('None')} without one:"
        ),
        CodeBlock(
            """
            @app.get("/people/")
            async def list_people(
                page: str | None = "1", search: str | None = None
            ) -> PeopleTable:
                ...  # GET /people/?search=joe calls it with page="1", search="joe"
            """,
            language="python",
        ),
        List(
            Item(
                "The value is always a string. Convert it in the handler and handle "
                "invalid input."
            ),
            Item(
                t"An empty parameter, as in {Code('?page=')}, is an empty string, not "
                t"the default value."
            ),
            Item(
                t"An argument annotated only with {Code('str')} is not filled in "
                t"from the query string."
            ),
            Item("A path parameter wins over a query parameter of the same name."),
            Item(
                t"Use {Code('params: QueryParams')} for parameters that repeat, e.g. "
                t"{Code('params.getlist("tag")')}."
            ),
        ),
        H2("Parsers"),
        MessageWarning(
            Title("Experimental"),
            "This module is in an experimental state. The API may change in the "
            "future.",
        ),
        Paragraph(
            t"Parsers need {Code('ludic[full]')}. "
            t"A {Code('Parser')} reads a form, converts every value to the type of its "
            t"attribute and collects the errors:"
        ),
        CodeBlock(
            """
            from typing import NotRequired

            from ludic.attrs import Attrs
            from ludic.html import div
            from ludic.web.parsers import Parser

            class PersonAttrs(Attrs):
                name: str
                age: NotRequired[int]

            @app.put("/people/{id}")
            async def update_person(id: int, data: Parser[PersonAttrs]) -> div:
                person = db.people.get(id)
                person.update(data.validate())
                return div(...)  # return updated person
            """,
            language="python",
        ),
        Paragraph(
            t"If a value does not fit, {Code('validate()')} raises "
            t"{Code('ludic.web.parsers.ValidationError')}. If you do not handle it, "
            t"the response has the status {Code('400')}. {Link('Forms', to=forms_url)} "
            t"shows how to display the messages at the fields, and which types, lists "
            t"and files a form can have."
        ),
        H3("Parsing Collections"),
        Paragraph(
            t"A {Code('ListParser')} reads a form with many rows, such as a table with "
            t"inputs. The name of each field has the name of the column, the name of "
            t"the identifier and its value:"
        ),
        CodeBlock(
            """
            first_name:id:1=Joe
            first_name:id:2=Jane
            last_name:id:1=Smith
            last_name:id:2=Doe
            """
        ),
        Paragraph("It becomes a list of dictionaries:"),
        CodeBlock(
            """
            [
                {"id": 1, "first_name": "Joe", "last_name": "Smith"},
                {"id": 2, "first_name": "Jane", "last_name": "Doe"},
            ]
            """,
            language="python",
        ),
        Paragraph("Annotate the argument of the handler:"),
        CodeBlock(
            """
            from ludic.web.parsers import ListParser

            class PersonAttrs(Attrs):
                id: int
                first_name: str
                last_name: str

            @app.put("/people/")
            async def update_people(data: ListParser[PersonAttrs]) -> div:
                people = data.validate()
                return div(...)  # return updated people
            """,
            language="python",
        ),
        Paragraph(
            t"It converts the values like {Code('Parser')}, but it stops at the first "
            t"error and does not read lists and files. An identifier that the class "
            t"does not have is an error too."
        ),
        H2("Error Handlers"),
        Paragraph(
            t"You can use error handlers for custom pages for non-ok HTTP status "
            t"codes. You can register a handler with the "
            t"{Code('app.exception_handler')} decorator:"
        ),
        CodeBlock(
            """
            from your_app.pages import Page


            @app.exception_handler(404)
            async def not_found() -> Page:
                return Page(
                    Header("Page Not Found"),
                    Body(Paragraph("The page you are looking for was not found.")),
                )


            @app.exception_handler(500)
            async def server_error() -> Page:
                return Page(
                    Header("Server Error"),
                    Body(Paragraph("Server encountered an error during processing.")),
                )
            """,
            language="python",
        ),
        Paragraph(
            "The response has the status of the exception. These handlers can return "
            "the same as the others, so a status in a tuple wins. They can also take "
            "the request and the exception, with types or without them:"
        ),
        CodeBlock(
            """
            class SoldOutError(Exception): ...


            @app.exception_handler(SoldOutError)
            def sold_out(request, exc):
                return Page(Header("Sold Out"), Body(Paragraph(str(exc)))), 409
            """,
            language="python",
        ),
        H2("Exceptions"),
        Paragraph(
            t"The {Code('ludic.web.exceptions')} contains a lot of useful exceptions "
            t"that can be raised in your views and caught in your custom error "
            t"handlers:"
        ),
        List(
            Item(
                Code("ClientError(HTTPException)"),
                t" – default status code {Code('400')}",
            ),
            Item(
                Code("BadRequestError(ClientError)"),
                t" – default status code {Code('400')}",
            ),
            Item(
                Code("UnauthorizedError(ClientError)"),
                t" – default status code {Code('401')}",
            ),
            Item(
                Code("PaymentRequiredError(ClientError)"),
                t" – default status code {Code('402')}",
            ),
            Item(
                Code("ForbiddenError(ClientError)"),
                t" – default status code {Code('403')}",
            ),
            Item(
                Code("NotFoundError(ClientError)"),
                t" – default status code {Code('404')}",
            ),
            Item(
                Code("MethodNotAllowedError(ClientError)"),
                t" – default status code {Code('405')}",
            ),
            Item(
                Code("TooManyRequestsError(ClientError)"),
                t" – default status code {Code('429')}",
            ),
            Item(
                Code("ServerError(HTTPException)"),
                t" – default status code {Code('500')}",
            ),
            Item(
                Code("InternalServerError(ServerError)"),
                t" – default status code {Code('500')}",
            ),
            Item(
                Code("NotImplementedError(ServerError)"),
                t" – default status code {Code('501')}",
            ),
            Item(
                Code("BadGatewayError(ServerError)"),
                t" – default status code {Code('502')}",
            ),
            Item(
                Code("ServiceUnavailableError(ServerError)"),
                t" – default status code {Code('503')}",
            ),
            Item(
                Code("GatewayTimeoutError(ServerError)"),
                t" – default status code {Code('504')}",
            ),
        ),
        H2("WebSockets"),
        Paragraph(
            "WebSockets support is not yet fully tested in Ludic. However, Starlette "
            "has good support for WebSockets so it should be possible to use Ludic as "
            "well."
        ),
        H2("Testing"),
        Paragraph(
            t"Testing Ludic Web Apps is the same as testing Starlette apps which use a "
            t"{Code('TestClient')} class exposing the same interface as {Code('httpx')}"
            t" library. Read more about testing in the {
                Link(
                    'Starlette documentation', to='https://www.starlette.io/testclient/'
                )
            }."
        ),
        request=request,
        active_item="web_framework",
    )
