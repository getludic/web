from ludic.catalog.headers import H1, H2
from ludic.catalog.lists import Item, List
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.web import Request

from web.endpoints.demos.form_errors import order_box, order_form
from web.pages import Page


async def form_errors(request: Request) -> Page:
    return Page(
        H1("Form With Errors"),
        Paragraph(
            "This example shows a form that comes back with a message at every wrong "
            "field and with everything that the person typed. It works with htmx, and "
            "also without JavaScript."
        ),
        H2("Demo"),
        Paragraph(
            "Send the form empty, or write a text into the wrong field. The site does "
            "not store what you type."
        ),
        order_box(order_form(request)),
        H2("Implementation"),
        Paragraph(
            t"A class describes the fields. The functions in {Code('parser')} check "
            t"what the types cannot, and their message is for the person:"
        ),
        CodeBlock(
            """
            from datetime import date
            from typing import Annotated

            from ludic.attrs import Attrs
            from ludic.catalog.forms import FieldMeta
            from ludic.web.parsers import ValidationError


            def parse_email(text: str) -> str:
                if "@" not in text:
                    raise ValidationError("Enter an email address.")
                return text.strip()


            def parse_amount(text: str) -> int:
                amount = int(text)
                if not 1 <= amount <= 10:
                    raise ValidationError("Order 1 to 10 teapots.")
                return amount


            class OrderAttrs(Attrs):
                email: Annotated[str, FieldMeta(type="email", parser=parse_email)]
                amount: Annotated[int, FieldMeta(type="number", parser=parse_amount)]
                deliver_on: Annotated[date | None, FieldMeta(type="date")]
                is_gift: Annotated[bool, FieldMeta(kind="checkbox")]
            """,
            language="python",
        ),
        Paragraph(
            "One function creates the empty form and also the one with the messages:"
        ),
        CodeBlock(
            """
            from collections.abc import Mapping

            from ludic.catalog.buttons import ButtonPrimary
            from ludic.catalog.forms import Form, create_fields
            from ludic.catalog.layouts import Cluster
            from ludic.web import LudicApp, Request
            from ludic.web.datastructures import FormData

            app = LudicApp()


            def order_form(
                request: Request,
                data: FormData | None = None,
                errors: Mapping[str, str] | None = None,
            ) -> Form:
                url = request.url_path_for(create_order)
                return Form(
                    *create_fields(data, spec=OrderAttrs, errors=errors),
                    Cluster(ButtonPrimary("Order")),
                    method="post",
                    action=url,
                    hx_post=url,
                    hx_target="#order",
                    hx_select="#order",
                    novalidate=True,
                )
            """,
            language="python",
        ),
        List(
            Item(
                t"{Code('method')} and {Code('action')} are for a browser without "
                t"JavaScript. It shows the whole page from the response."
            ),
            Item(
                t"{Code('hx_select')} takes only the element with the id "
                t"{Code('order')} from the same page, and htmx replaces the old one."
            ),
            Item(
                t"{Code('novalidate')} turns off the messages of the browser, so that "
                t"you see those of the server."
            ),
        ),
        Paragraph("Both handlers return the same page:"),
        CodeBlock(
            """
            from ludic.catalog.headers import H1
            from ludic.catalog.layouts import Box, Stack
            from ludic.catalog.messages import MessageSuccess
            from ludic.catalog.pages import Body, Head, HtmlPage
            from ludic.types import AnyChildren
            from ludic.web.parsers import Parser


            def order_page(*content: AnyChildren) -> HtmlPage:
                return HtmlPage(
                    Head(title="Order a Teapot"),
                    Body(
                        Stack(H1("Order a Teapot"), Box(*content, id="order")),
                        htmx_version="2.0.11",
                    ),
                    lang="en",
                )


            @app.get("/orders/new")
            async def new_order(request: Request) -> HtmlPage:
                return order_page(order_form(request))


            @app.post("/orders")
            async def create_order(
                request: Request, data: Parser[OrderAttrs]
            ) -> HtmlPage:
                try:
                    order = data.validate()
                except ValidationError as error:
                    form = order_form(request, data.form_data, error.errors)
                    return order_page(form)
                return order_page(
                    MessageSuccess(t"Thank you! Teapots: {order['amount']}")
                )
            """,
            language="python",
        ),
        Paragraph(
            t"{Link('Forms', to=request.url_path_for('docs:forms'))} explains the "
            t"types, choices, files, the editing of an object and translations. {
                Link(
                    'Inline Validation',
                    to=request.url_path_for('examples:inline_validation'),
                )
            } checks a field before the person sends the form."
        ),
        request=request,
        active_item="form_errors",
    )
