from ludic.catalog.headers import H1, H2
from ludic.catalog.lists import Item, List
from ludic.catalog.loaders import LazyLoader
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.web import Request

from web import config
from web.pages import Page


async def inline_validation(request: Request) -> Page:
    examples_url = f"{config.GITHUB_REPO_URL}/blob/main/examples"
    return Page(
        H1("Inline Validation"),
        Paragraph(
            "This example shows how to validate a form field on the server when it "
            "changes, before the user submits the whole form."
        ),
        List(
            Item(
                Link("Full Code at GitHub", to=f"{examples_url}/inline_validation.py")
            ),
            Item(
                Link(
                    "Source at htmx.org",
                    to="https://htmx.org/examples/inline-validation/",
                )
            ),
            Item(
                "Contributed by Ali-Karaki in ",
                Link("pull request 194", to=f"{config.GITHUB_REPO_URL}/pull/194"),
            ),
        ),
        H2("Demo"),
        Paragraph(
            t"The form accepts only the email {Code('test@test.com')}. Type another "
            t"one and leave the field to see an error. The site does not store what "
            t"you type."
        ),
        LazyLoader(load_url=request.url_for("inline_validation:index").path),
        H2("Implementation"),
        Paragraph(
            t"First, we define the attributes of the form and a function that checks "
            t"the email. It returns the message to show, or {Code('None')} when the "
            t"email is valid:"
        ),
        CodeBlock(
            """
            import re

            from ludic.attrs import Attrs

            MAX_EMAIL_LENGTH = 254

            class SignupAttrs(Attrs, total=False):
                email: str
                first_name: str
                last_name: str

            def get_email_error(email: str) -> str | None:
                if len(email) > MAX_EMAIL_LENGTH or not re.fullmatch(
                    r"[^\\s@]+@[^\\s@]+\\.[^\\s@]+", email
                ):
                    return "Please enter a valid email address."
                if email != "test@test.com":
                    return "That email is already taken. Please enter another email."
                return None
            """,
            language="python",
        ),
        Paragraph(
            "Check the length first. Without a limit, a very long text could keep the "
            "regular expression, and with it the whole server, busy for minutes."
        ),
        Paragraph(
            t"The {Code('EmailField')} endpoint renders the field together with its "
            t"error. The field sends its value when it changes, and the response "
            t"replaces it:"
        ),
        CodeBlock(
            """
            from typing import Self, override

            from ludic.catalog.forms import InputField
            from ludic.html import div, style
            from ludic.web import Endpoint, LudicApp
            from ludic.web.parsers import Parser

            app = LudicApp()

            @app.endpoint("/contact/email/")
            class EmailField(Endpoint[SignupAttrs]):
                styles = style.use(
                    lambda theme: {
                        ".error-message": {"color": theme.colors.danger},
                        ".error input": {"border-color": theme.colors.danger},
                        ".valid input": {"border-color": theme.colors.success},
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
                            hx_sync="closest form:abort",
                        ),
                        *([div(error, classes=["error-message"])] if error else []),
                        hx_target="this",
                        hx_swap="outerHTML",
                        classes=status,
                    )
            """,
            language="python",
        ),
        List(
            Item(
                t"A new form has no {Code('email')} attribute, so the field shows "
                t"neither an error nor a success."
            ),
            Item(
                t"{Code('hx_sync="closest form:abort"')} cancels the validation of "
                t"the field when the user submits the form in the meantime."
            ),
        ),
        Paragraph(
            t"The {Code('SignupForm')} endpoint checks the email again, because "
            t"nothing forces a client to validate the field first. It returns either "
            t"the form with the submitted values and the error, or a message:"
        ),
        CodeBlock(
            """
            from ludic.catalog.buttons import ButtonPrimary
            from ludic.catalog.forms import Form
            from ludic.catalog.messages import MessageSuccess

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
                        InputField(
                            label="First Name", name="first_name", value=first_name
                        ),
                        InputField(
                            label="Last Name", name="last_name", value=last_name
                        ),
                        ButtonPrimary("Submit"),
                        hx_post=self.url_for(SignupForm).path,
                        hx_target="this",
                        hx_swap="outerHTML",
                    )
            """,
            language="python",
        ),
        request=request,
        active_item="inline_validation",
        title="Ludic - Inline Validation",
    )
