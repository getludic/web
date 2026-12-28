"""An order with a message at every wrong field, which keeps nothing on the server.

The example page contains the form itself and not a lazy loader, so it works without
JavaScript too. The form is sent here, because the CDN passes on POST requests only
below ``/demos``.
"""

from collections.abc import Mapping
from datetime import date
from typing import Annotated

from ludic.attrs import Attrs
from ludic.catalog.buttons import ButtonPrimary
from ludic.catalog.forms import FieldMeta, Form, create_fields
from ludic.catalog.headers import H1
from ludic.catalog.layouts import Box, Center, Cluster, Stack
from ludic.catalog.messages import MessageSuccess
from ludic.catalog.typography import Link, Paragraph
from ludic.html import main
from ludic.types import AnyChildren
from ludic.web import LudicApp, Request
from ludic.web.datastructures import FormData
from ludic.web.parsers import Parser, ValidationError

from web import config
from web.pages import BasePage

app = LudicApp(debug=config.DEBUG)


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


def order_box(*content: AnyChildren) -> Box:
    return Box(*content, id="order")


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
        hx_swap="outerHTML",
        novalidate=True,
    )


def order_page(request: Request, *content: AnyChildren) -> BasePage:
    back = Link("Back to the example", to=request.url_path_for("examples:form_errors"))
    return BasePage(
        main(
            Center(
                Stack(H1("Order a Teapot"), order_box(*content), Paragraph(back)),
                style={"padding-block": "2rem"},
            ),
            id="main-content",
        ),
        request=request,
    )


@app.get("/")
async def new_order(request: Request) -> BasePage:
    return order_page(request, order_form(request))


@app.post("/")
async def create_order(request: Request, data: Parser[OrderAttrs]) -> BasePage:
    try:
        order = data.validate()
    except ValidationError as error:
        form = order_form(request, data.form_data, error.errors)
        return order_page(request, form)
    day = order["deliver_on"]
    return order_page(
        request,
        MessageSuccess(
            t"Thank you! Teapots: {order['amount']}, "
            t"delivery: {day or 'as soon as possible'}, "
            t"wrapped as a gift: {'yes' if order['is_gift'] else 'no'}."
        ),
    )
