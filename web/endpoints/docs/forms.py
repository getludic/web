from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.lists import Item, List
from ludic.catalog.messages import Message, MessageInfo, MessageWarning, Title
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.html import b
from ludic.web import Request

from web.endpoints.catalog import forms as catalog_forms
from web.endpoints.examples import form_errors
from web.pages import Page

MESSAGES = (
    "Choose a file.",
    "Choose one of the options.",
    "Enter a date and a time.",
    "Enter a date.",
    "Enter a number.",
    "Enter a time.",
    "Enter a valid value.",
    "Enter a whole number.",
    "Fill in this field.",
)


def forms(request: Request) -> Page:
    catalog_url = request.url_path_for(catalog_forms.forms)
    checks_url = request.url_path_for("docs:checks")
    web_framework_url = request.url_path_for("docs:web_framework")
    return Page(
        H1("Forms"),
        Paragraph(
            "You describe a form once, as a class with types. Ludic creates the "
            "fields from it, reads what the browser sends, and shows a message at "
            "every field that is wrong."
        ),
        H2("A Complete Form"),
        Paragraph(
            t"Forms need {Code('ludic[full]')}. "
            t"Save this as {Code('shop.py')}, run {Code('uvicorn shop:app --reload')} "
            t"and open {Code('/orders/new')}. You can also {
                Link(
                    'try a similar form',
                    to=request.url_path_for(form_errors.form_errors),
                )
            } on this website."
        ),
        CodeBlock(
            """
            from collections.abc import Mapping
            from datetime import date
            from typing import Annotated

            from ludic.attrs import Attrs
            from ludic.catalog.buttons import ButtonPrimary
            from ludic.catalog.forms import FieldMeta, Form, create_fields
            from ludic.catalog.headers import H1
            from ludic.catalog.layouts import Center, Stack
            from ludic.catalog.messages import MessageSuccess
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.html import main
            from ludic.types import AnyChildren
            from ludic.web import LudicApp
            from ludic.web.datastructures import FormData
            from ludic.web.parsers import Parser, ValidationError

            app = LudicApp(debug=True)


            def parse_email(text: str) -> str:
                if "@" not in text:
                    raise ValidationError("Enter an email address.")
                return text.strip()


            class OrderAttrs(Attrs):
                email: Annotated[str, FieldMeta(type="email", parser=parse_email)]
                amount: Annotated[int, FieldMeta(type="number")]
                deliver_on: Annotated[date | None, FieldMeta(type="date")]
                is_gift: Annotated[bool, FieldMeta(kind="checkbox")]


            def page(title: str, *content: AnyChildren) -> HtmlPage:
                return HtmlPage(
                    Head(title=title),
                    Body(
                        main(Center(Stack(H1(title), *content)), id="content"),
                        htmx_version="2.0.11",
                    ),
                    lang="en",
                )


            def order_form(
                data: FormData | None = None, errors: Mapping[str, str] | None = None
            ) -> Form:
                url = app.url_path_for(create_order)
                return Form(
                    *create_fields(data, spec=OrderAttrs, errors=errors),
                    ButtonPrimary("Order"),
                    method="post",
                    action=url,
                    hx_post=url,
                    hx_target="#content",
                    hx_select="#content",
                    novalidate=True,
                )


            @app.get("/orders/new")
            def new_order() -> HtmlPage:
                return page("New order", order_form())


            @app.post("/orders")
            def create_order(data: Parser[OrderAttrs]) -> HtmlPage:
                try:
                    order = data.validate()
                except ValidationError as error:
                    return page("New order", order_form(data.form_data, error.errors))
                return page("Thank you", MessageSuccess(t"Ordered: {order['amount']}"))
            """,
            language="python",
        ),
        List(
            Item(
                t"{b('The empty form:')} {Code('create_fields')} makes a field for "
                t"every key with {Code('FieldMeta')}, in the order of the class."
            ),
            Item(
                t"{b('Reading:')} {Code('data.validate()')} returns a dictionary with "
                t"values of the types you declared. Here it is "
                t"{Code('{"email": "ann@example.com", "amount": 2, ...}')}."
            ),
            Item(
                t"{b('Errors:')} {Code('validate()')} checks all fields before it "
                t"raises the error. {Code('error.errors')} has a message for each "
                t"wrong one, by its name."
            ),
            Item(
                t"{b('The form again:')} {Code('data.form_data')} is what the person "
                t"typed, so nobody has to type it twice. Only passwords and files are "
                t"empty."
            ),
            Item(
                t"{b('With and without JavaScript:')} {Code('method')} and "
                t"{Code('action')} are enough for a browser. With htmx, "
                t"{Code('hx_select')} takes only the content from the same page, so "
                t"you write one response for both."
            ),
        ),
        MessageInfo(
            Title("Why is there no error status?"),
            "The page with the messages has the status 200. htmx 2 does not show the "
            "content of a response with the status 400.",
        ),
        Paragraph(
            t"With {Code('novalidate')}, the browser does not check the form, so "
            t"people see your messages. Without it, the browser shows its own ones "
            t"first. Your server has to check the values in both cases, because "
            t"anybody can send a request without a browser."
        ),
        H3("Redirect After Saving"),
        Paragraph(
            "If people reload the page after the order, the browser sends it again. "
            "A redirect prevents that. It works with htmx too:"
        ),
        CodeBlock(
            """
            from starlette.responses import RedirectResponse


            @app.get("/orders/thanks")
            def thanks() -> HtmlPage:
                return page("Thank you", MessageSuccess("We have your order."))


            # The last line of create_order:
            # return RedirectResponse(app.url_path_for(thanks), status_code=303)
            """,
            language="python",
        ),
        H2("What the Types Mean"),
        Paragraph(
            "A browser sends only texts and files. The type of a key says what the "
            "text becomes:"
        ),
        Table(
            TableHead("Type", "Text from the browser", "Value"),
            TableRow(Code("str"), Code("Ann"), Code('"Ann"')),
            TableRow(Code("int"), Code("5"), Code("5")),
            TableRow(
                Blank(t"{Code('float')}, {Code('Decimal')}"),
                Code("9.90"),
                Blank(t"{Code('9.9')}, {Code('Decimal("9.90")')}"),
            ),
            TableRow(
                Code("bool"),
                Blank(
                    t"{Code('false')}, {Code('0')}, {Code('off')}, {Code('no')}, "
                    t"{Code('n')}, {Code('f')} or an empty text"
                ),
                Blank(t"{Code('False')}, for any other text {Code('True')}"),
            ),
            TableRow(Code("date"), Code("2026-01-31"), Code("date(2026, 1, 31)")),
            TableRow(
                Code("datetime"),
                Code("2026-01-31T10:00"),
                Code("datetime(2026, 1, 31, 10, 0)"),
            ),
            TableRow(Code("time"), Code("10:00"), Code("time(10, 0)")),
            TableRow(Code("UUID"), "the text of the UUID", Code("UUID(...)")),
            TableRow(Code('Literal["s", "m"]'), Code("s"), Code('"s"')),
            TableRow(
                Blank(t"an {Code('Enum')} such as {Code('Color')}"),
                Code("red"),
                Code("Color.RED"),
            ),
            TableRow(
                Code("list[int]"),
                Blank(t"{Code('38')} and {Code('40')} with the same name"),
                Code("[38, 40]"),
            ),
            TableRow(
                Code("UploadFile"),
                "a file",
                Blank(t"the file, with {Code('filename')} and {Code('await read()')}"),
            ),
        ),
        Paragraph(
            t"{Code('UploadFile')} comes from {Code('starlette.datastructures')}, or "
            t"from {Code('fastapi')}. A text that does not fit the type is an error, "
            t"for example {Code('1,5')} for a {Code('float')}. For another type, or to "
            t"accept such a text, {Link('write a function', to='#check-one-field')}."
        ),
        H3("Missing and Empty"),
        Paragraph(
            t"An empty field is still in the request, as an empty text. Only a "
            t"checkbox that is not ticked and a list where nothing is chosen are "
            t"missing. {Code('| None')} and {Code('NotRequired')} say what you want "
            t"to get:"
        ),
        Table(
            TableHead("Declared", "The field is empty", "The field is missing"),
            TableRow(Code("int"), "error", "error"),
            TableRow(Code("int | None"), Code("None"), "error"),
            TableRow(Code("NotRequired[int]"), "no key", "no key"),
            TableRow(Code("bool"), Code("False"), Code("False")),
            TableRow(Code("bool | None"), Code("None"), Code("None")),
            TableRow(Code("list[int]"), "error", Code("[]")),
            TableRow(Code("list[int] | None"), "error", Code("None")),
            TableRow(Code("str"), Code('""'), "error"),
            TableRow(Code("str | None"), Code("None"), "error"),
        ),
        Paragraph(
            t"All other types behave like {Code('int')}. Only {Code('str')} and "
            t"{Code('NotRequired[str]')} keep an empty text, because it is a valid "
            t"text, and {Code('list[str]')} is {Code('[""]')} for one empty field. To "
            t"ask for a text that is not empty, add a function:"
        ),
        CodeBlock(
            """
            def required(text: str) -> str:
                if not text.strip():
                    raise ValidationError("Fill in this field.")
                return text.strip()

            class CustomerAttrs(Attrs):
                name: Annotated[str, FieldMeta(parser=required)]
                phone: Annotated[str | None, FieldMeta(type="tel")]
            """,
            language="python",
        ),
        H2("Fields"),
        Paragraph(t"{Code('FieldMeta')} says how the field looks:"),
        List(
            Item(
                t"{Code('kind')} is {Code('input')}, {Code('textarea')}, "
                t"{Code('checkbox')} or {Code('select')}."
            ),
            Item(
                t"{Code('type')} is the type of the input, such as {Code('email')}, "
                t"{Code('number')}, {Code('date')}, {Code('datetime-local')}, "
                t"{Code('password')}, {Code('file')} or {Code('hidden')}. Without it, "
                t"a field is a {Code('text')}, also for an {Code('int')}."
            ),
            Item(
                t"{Code('label')} is the text above the field. By default, it is "
                t"made from the name of the key: {Code('deliver_on')} is "
                t"{b('Deliver On')}. With {Code('label=None')}, there is no visible "
                t"label, but screen readers still get the name."
            ),
            Item(
                t"{Code('attrs')} are the other attributes of the field, for example "
                t"{Code('attrs={"min": 1, "placeholder": "2"}')}."
            ),
        ),
        Paragraph(
            t"The {Link('catalog', to=catalog_url)} shows all fields and how to write "
            t"them by hand."
        ),
        MessageWarning(
            Title("Dates with a time zone"),
            Blank(
                t"A field {Code('datetime-local')} knows no time zones. If the value "
                t"has one, browsers show an empty field, and saving deletes the "
                t"value. Convert it first: "
                t"{Code('value.astimezone(zone).replace(tzinfo=None)')}. "
                t"{Link('The checks', to=checks_url)} warn you about it."
            ),
        ),
        H2("Check the Values"),
        H3("Check One Field"),
        Paragraph(
            t"The function in {Code('parser')} gets the text and returns the value. "
            t"It can raise a {Code('ValidationError')} with a message for the person:"
        ),
        CodeBlock(
            """
            def parse_amount(text: str) -> int:
                amount = int(text)
                if amount < 1:
                    raise ValidationError("Order at least one.")
                return amount


            class TeapotAttrs(Attrs):
                amount: Annotated[
                    int, FieldMeta(type="number", attrs={"min": 1}, parser=parse_amount)
                ]
            """,
            language="python",
        ),
        List(
            Item(
                t"If {Code('int(text)')} fails, the message is the usual "
                t"{Code('Enter a whole number.')}"
            ),
            Item(
                t"{Code('min')} works only in the browser, so the function checks it "
                t"again."
            ),
        ),
        H3("Check the Whole Form"),
        Paragraph(
            t"Some checks need more values or the database. Do them after "
            t"{Code('validate()')} and name the field in {Code('errors')}. The code "
            t"that shows the form again stays the same:"
        ),
        CodeBlock(
            """
            class SignupAttrs(Attrs):
                email: Annotated[str, FieldMeta(type="email", parser=parse_email)]
                password: Annotated[str, FieldMeta(type="password")]


            USED_EMAILS = {"ann@example.com"}


            @app.post("/signup")
            def sign_up(data: Parser[SignupAttrs]) -> Form | MessageSuccess:
                try:
                    person = data.validate()
                    if person["email"] in USED_EMAILS:
                        raise ValidationError(
                            errors={"email": "This email is already used."}
                        )
                except ValidationError as error:
                    fields = create_fields(
                        data.form_data, spec=SignupAttrs, errors=error.errors
                    )
                    return Form(*fields, ButtonPrimary("Sign up"), hx_post="/signup")
                return MessageSuccess("Welcome!")
            """,
            language="python",
        ),
        Paragraph(
            t"A message that belongs to no field is above the first one. Use any other "
            t"key for it, for example "
            t"{Code('errors={"form": "Wrong email or password."}')}."
        ),
        H2("Edit an Object"),
        Paragraph(
            t"{Code('create_fields')} takes an object or a dictionary too, and fills "
            t"in its values. Use {Code('all_fields=True')}, otherwise a value that is "
            t"{Code('None')} has no field and nobody can fill it in:"
        ),
        CodeBlock(
            """
            from dataclasses import dataclass
            from typing import Any


            @dataclass
            class Person:
                name: str
                phone: str | None = None


            PEOPLE = {1: Person("Ann"), 2: Person("Bob", "123 456")}


            def person_form(
                id: int, data: Any, errors: Mapping[str, str] | None = None
            ) -> Form:
                url = app.url_path_for(save_person, id=id)
                return Form(
                    *create_fields(
                        data, spec=CustomerAttrs, errors=errors, all_fields=True
                    ),
                    ButtonPrimary("Save"),
                    method="post",
                    action=url,
                    hx_post=url,
                    hx_target="#content",
                    hx_select="#content",
                )


            @app.get("/people/{id:int}/edit")
            def edit_person(id: int) -> HtmlPage:
                return page("Edit", person_form(id, PEOPLE[id]))


            @app.post("/people/{id:int}")
            def save_person(id: int, data: Parser[CustomerAttrs]) -> HtmlPage:
                try:
                    values = data.validate()
                except ValidationError as error:
                    return page("Edit", person_form(id, data.form_data, error.errors))
                PEOPLE[id] = Person(**values)
                return page("Edit", MessageSuccess("Saved."))
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('CustomerAttrs')} is the class from above. A phone "
            t"that nobody filled in is {Code('None')} again after saving, because its "
            t"type is {Code('str | None')}."
        ),
        H2("Choices"),
        H3("Options From an Enum"),
        CodeBlock(
            """
            from enum import StrEnum


            class Color(StrEnum):
                RED = "red"
                BLUE = "blue"


            class ShirtAttrs(Attrs):
                color: Annotated[
                    Color,
                    FieldMeta(
                        kind="select",
                        attrs={
                            "options": [
                                {"value": color, "label": color.name.title()}
                                for color in Color
                            ]
                        },
                    ),
                ]
            """,
            language="python",
        ),
        Paragraph(
            t"A new form starts with an empty option, so nobody orders the first color "
            t"by accident. If nothing is chosen, the message is "
            t"{Code('Choose one of the options.')} With {Code('Color | None')}, the "
            t"value is {Code('None')} instead."
        ),
        H3("Yes or No"),
        Paragraph(
            t"A checkbox cannot say whether somebody answered. If you need an answer, "
            t"use a select with a {Code('bool')}:"
        ),
        CodeBlock(
            """
            class SurveyAttrs(Attrs):
                has_garden: Annotated[
                    bool,
                    FieldMeta(
                        kind="select",
                        label="Do you have a garden?",
                        attrs={
                            "options": [
                                {"value": "yes", "label": "Yes"},
                                {"value": "no", "label": "No"},
                            ]
                        },
                    ),
                ]
            """,
            language="python",
        ),
        H3("Options From a Database"),
        Paragraph(
            t"The options in {Code('FieldMeta')} are created once, when Python imports "
            t"the class. If they change, write the select by hand and give it the "
            t"message in {Code('error')}:"
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import Option, SelectField

            COUNTRIES = {1: "Czechia", 2: "Slovakia"}  # Read them from the database


            def parse_country(text: str) -> int:
                if text not in [str(id) for id in COUNTRIES]:
                    raise ValidationError("Choose a country.")
                return int(text)


            class AddressAttrs(Attrs):
                city: Annotated[str, FieldMeta(parser=required)]
                country_id: Annotated[int, parse_country]


            def address_form(
                data: FormData | None = None, errors: Mapping[str, str] | None = None
            ) -> Form:
                chosen = data.get("country_id") if data else None
                messages = dict(errors or {})
                country = SelectField(
                    Option("Choose a country", value=""),
                    (
                        Option(name, value=str(id), selected=str(id) == chosen)
                        for id, name in COUNTRIES.items()
                    ),
                    label="Country",
                    name="country_id",
                    error=messages.pop("country_id", None),
                )
                return Form(
                    *create_fields(data, spec=AddressAttrs, errors=messages),
                    country,
                    ButtonPrimary("Save"),
                    hx_post="/addresses",
                )


            @app.post("/addresses")
            def create_address(data: Parser[AddressAttrs]) -> Form | MessageSuccess:
                try:
                    address = data.validate()
                except ValidationError as error:
                    return address_form(data.form_data, error.errors)
                return MessageSuccess(t"Saved: {address['city']}")
            """,
            language="python",
        ),
        Paragraph(
            t"A key without {Code('FieldMeta')}, such as {Code('country_id')}, has no "
            t"field in {Code('create_fields')}, but {Code('Parser')} reads it. The "
            t"function also refuses a country that is not in the database."
        ),
        H2("Lists and Files"),
        CodeBlock(
            """
            from starlette.datastructures import UploadFile


            class PhotoAttrs(Attrs):
                sizes: Annotated[
                    list[int],
                    FieldMeta(
                        kind="select",
                        attrs={
                            "multiple": True,
                            "options": [{"value": str(size)} for size in (38, 40, 42)],
                        },
                    ),
                ]
                photo: Annotated[UploadFile | None, FieldMeta(type="file")]


            @app.get("/photos/new")
            def new_photo() -> Form:
                return Form(
                    *create_fields(spec=PhotoAttrs),
                    ButtonPrimary("Upload"),
                    hx_post="/photos",
                )


            @app.post("/photos")
            async def create_photo(data: Parser[PhotoAttrs]) -> MessageSuccess:
                values = data.validate()
                photo = values["photo"]
                size = len(await photo.read()) if photo else 0
                return MessageSuccess(t"{values['sizes']!r}, {size} bytes")
            """,
            language="python",
        ),
        List(
            Item(
                t"A list has all values with the same name. If nothing is chosen, it "
                t"is {Code('[]')}. To ask for at least one, check it after "
                t"{Code('validate()')}."
            ),
            Item(
                t"{Code('Form')} sets {Code('enctype="multipart/form-data"')} when it "
                t"has a file input. A plain {Code('form')} from {Code('ludic.html')} "
                t"does not, and then the browser sends only the name of the file."
            ),
            Item(
                t"With {Code('UploadFile')} without {Code('| None')}, a missing file "
                t"is an error."
            ),
            Item(
                "Ludic does not limit the size or the type of a file. Check them "
                "before you save it, and do not trust the name of the file."
            ),
        ),
        H2("Messages and Translations"),
        Paragraph(
            t"{Code('error_message')} replaces the message of Ludic for a value that "
            t"is missing or wrong. A message from your own function wins over it:"
        ),
        CodeBlock(
            """
            class GuestAttrs(Attrs):
                age: Annotated[
                    int, FieldMeta(type="number", error_message="How old are you?")
                ]
            """,
            language="python",
        ),
        Paragraph(
            "To have the whole website in another language, translate all messages at "
            "one place. This works with gettext and with a simple dictionary:"
        ),
        CodeBlock(
            """
            from gettext import translation

            _ = translation("messages", "locale", ["cs"], fallback=True).gettext


            def translate(error: ValidationError) -> dict[str, str]:
                return {name: _(text) for name, text in error.errors.items()}
            """,
            language="python",
        ),
        Paragraph(
            t"Then use {Code('errors=translate(error)')} in {Code('create_fields')}. "
            t"These are all messages of Ludic, so you can add them to your "
            t"translations. They change only with a note in the release:"
        ),
        List(*(Item(Code(text)) for text in MESSAGES)),
        Paragraph(
            t"A {Code('label')} in {Code('FieldMeta')} has one language, because it is "
            t"created when Python imports the class. If one app has more languages, "
            t"write the fields by hand."
        ),
        H2("Fields by Hand"),
        Paragraph(
            t"You do not need {Code('create_fields')}. All fields of the catalog take "
            t"{Code('error')}, and {Code('None')} shows nothing:"
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import InputField


            def newsletter_form(
                email: str = "", errors: Mapping[str, str] | None = None
            ) -> Form:
                return Form(
                    InputField(
                        label="Email",
                        name="email",
                        type="email",
                        value=email,
                        error=(errors or {}).get("email"),
                    ),
                    ButtonPrimary("Subscribe"),
                    hx_post="/newsletter",
                )
            """,
            language="python",
        ),
        Paragraph(
            "The message is under the field, and screen readers read it together with "
            "the field."
        ),
        H2("Other Ways to Read a Form"),
        List(
            Item(
                t"{b('Without catching the error')}, the response has the status 400 "
                t"and a short text for developers. That is enough for a request that "
                t"only your own code sends."
            ),
            Item(
                t"{b('Many rows in one form')}: use {
                    Link('ListParser', to=f'{web_framework_url}#parsing-collections')
                }. It stops at the first error and does not read lists and files. "
                t"It refuses an identifier that the class does not have."
            ),
            Item(
                t"{b('Without types')}: a parameter {Code('data: FormData')} of the "
                t"handler has the texts and files as the browser sent them."
            ),
        ),
        Message(
            Title("In FastAPI and Django"),
            Blank(
                t"{Code('Parser[...]')} as a parameter works in {Code('LudicApp')} and "
                t"in the handlers of FastAPI with {Code('LudicRoute')}. Views of "
                t"Django and functions for {Code('Depends')} do not take it. See {
                    Link(
                        'Forms in FastAPI',
                        to=f'{request.url_path_for("docs:integrations")}#forms',
                    )
                } and {
                    Link(
                        'in Django',
                        to=f'{request.url_path_for("docs:integrations")}#django-forms',
                    )
                }."
            ),
        ),
        request=request,
        active_item="docs:forms",
    )
