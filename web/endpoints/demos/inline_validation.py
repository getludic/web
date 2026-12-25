"""Inline validation of a sign-up form, which keeps nothing on the server.

Based on the example contributed by Ali-Karaki:
https://github.com/getludic/ludic/pull/194
"""

import re
from typing import Self, override

from ludic.attrs import Attrs
from ludic.catalog.buttons import ButtonPrimary
from ludic.catalog.forms import Form, InputField
from ludic.catalog.layouts import Box, Cluster
from ludic.catalog.messages import MessageSuccess
from ludic.html import div, style
from ludic.web import Endpoint, LudicApp
from ludic.web.parsers import Parser

app = LudicApp()

# The longest valid address. The regular expression takes quadratic time, so a
# longer text must not get to it.
MAX_EMAIL_LENGTH = 254


class SignupAttrs(Attrs, total=False):
    email: str
    first_name: str
    last_name: str


def get_email_error(email: str) -> str | None:
    if len(email) > MAX_EMAIL_LENGTH or not re.fullmatch(
        r"[^\s@]+@[^\s@]+\.[^\s@]+", email
    ):
        return "Please enter a valid email address."
    if email != "test@test.com":
        return "That email is already taken. Please enter another email."
    return None


@app.get("/")
async def index() -> Box:
    return Box(SignupForm())


@app.endpoint("/contact/")
class SignupForm(Endpoint[SignupAttrs]):
    @classmethod
    async def post(cls, data: Parser[SignupAttrs]) -> Self | MessageSuccess:
        attrs = data.validate()
        if get_email_error(attrs.setdefault("email", "")):
            return cls(**attrs)
        return MessageSuccess("Thank you for signing up!")

    @override
    def render(self) -> Form:
        first_name = self.attrs.get("first_name", "")
        last_name = self.attrs.get("last_name", "")
        return Form(
            EmailField(**self.attrs),
            InputField(label="First Name", name="first_name", value=first_name),
            InputField(label="Last Name", name="last_name", value=last_name),
            Cluster(ButtonPrimary("Submit")),
            hx_post=self.url_for(SignupForm).path,
            hx_target="this",
            hx_swap="outerHTML",
        )


@app.endpoint("/contact/email/")
class EmailField(Endpoint[SignupAttrs]):
    styles = style.use(
        lambda theme: {
            ".email-field .error-message": {
                "margin-block-start": theme.sizes.xxs,
                "color": theme.colors.danger,
            },
            ".email-field.error input": {"border-color": theme.colors.danger},
            ".email-field.valid input": {"border-color": theme.colors.success},
        }
    )

    @classmethod
    async def post(cls, data: Parser[SignupAttrs]) -> Self:
        return cls(**data.validate())

    @override
    def render(self) -> div:
        email = self.attrs.get("email")
        error = None if email is None else get_email_error(email)
        status = [] if email is None else ["error" if error else "valid"]
        return div(
            InputField(
                label="Email Address",
                name="email",
                type="email",
                value=email or "",
                maxlength=MAX_EMAIL_LENGTH,
                hx_post=self.url_for(EmailField).path,
                # Submitting the form aborts the validation request of the field.
                hx_sync="closest form:abort",
            ),
            *([div(error, classes=["error-message"])] if error else []),
            hx_target="this",
            hx_swap="outerHTML",
            classes=["email-field", *status],
        )
