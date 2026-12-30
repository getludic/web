from typing import Annotated

from ludic.attrs import Attrs
from ludic.catalog.buttons import ButtonSuccess
from ludic.catalog.forms import (
    ChoiceField,
    FieldMeta,
    Form,
    InputField,
    Option,
    SelectField,
    TextAreaField,
    create_fields,
)
from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.layouts import Cluster
from ludic.catalog.lists import Item, List
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.elements import Blank
from ludic.web import Request

from web.pages import Page


class PersonAttrs(Attrs):
    first_name: Annotated[str, FieldMeta()]
    last_name: Annotated[str, FieldMeta()]


def forms(request: Request) -> Page:
    forms_url = request.url_path_for("docs:forms")
    return Page(
        H1("Forms"),
        Paragraph(
            t"The components in {Code('ludic.catalog.forms')} create fields with a "
            t"label and a message. To create a whole form from a class with types, "
            t"read it and show the errors, see {Link('Forms', to=forms_url)} in the "
            t"documentation. This module is experimental, so its API may change."
        ),
        H2("Input Field"),
        Paragraph(
            t"The {Code('InputField')} component is the most basic form field. It "
            t"is a wrapper around the {Code('input')} HTML element which also "
            t"generates a label if not disabled. Here is what it looks like:"
        ),
        InputField(
            name="sample-input-field",
            label="First Name",
            placeholder="Your First Name",
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import InputField

            InputField(
                label="First Name",
                placeholder="Your First Name",
                name="sample-input-field",
            )
            """,
            language="python",
        ),
        Paragraph(
            t"Without {Code('label')}, the field has no visible label. Give it a name "
            t"for screen readers with {Code('aria_label')}:"
        ),
        InputField(name="sample-search-field", type="search", aria_label="Search"),
        CodeBlock(
            """
            from ludic.catalog.forms import InputField

            InputField(name="sample-search-field", type="search", aria_label="Search")
            """,
            language="python",
        ),
        Paragraph(
            t"The {Code('id')} of a field is its {Code('name')}, and the label "
            t"points to it. Pass an {Code('id')} when the page has more fields with "
            t"the same name. The label follows it:"
        ),
        CodeBlock(
            """
            InputField(label="E-mail", name="email", id="billing-email")
            """,
            language="python",
        ),
        Paragraph(
            t"This works for {Code('SelectField')} and {Code('TextAreaField')} too. "
            t"In a {Code('ChoiceField')}, the whole field gets the {Code('id')} and "
            t"its inputs get {Code('{id}-{value}')}."
        ),
        H3("Errors"),
        Paragraph(
            t"{Code('error')} shows a message under the field. Screen readers read it "
            t"together with the field:"
        ),
        InputField(
            label="Email",
            name="sample-error-field",
            type="email",
            value="joe",
            error="Enter an email address.",
        ),
        CodeBlock(
            """
            InputField(
                label="Email",
                name="sample-error-field",
                type="email",
                value="joe",
                error="Enter an email address.",
            )
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('error=None')} shows nothing, so you can write "
            t"{Code('error=errors.get("email")')}. It works for {Code('SelectField')}, "
            t"{Code('TextAreaField')} and {Code('ChoiceField')} too."
        ),
        H2("Select Field"),
        Paragraph(
            t"The {Code('SelectField')} component is a wrapper around the "
            t"{Code('select')} HTML element. It also generates a label if not "
            t"disabled. Here is what it looks like:"
        ),
        SelectField(
            Option("Option 1"),
            Option("Option 2", selected=True),
            Option("Option 3"),
            label="Select Option",
            name="sample-select-field",
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import SelectField, Option

            SelectField(
                Option("Option 1"),
                Option("Option 2", selected=True),
                Option("Option 3"),
                label="Select Option",
                name="sample-select-field",
            )
            """,
            language="python",
        ),
        H2("Text Area"),
        Paragraph(
            t"The {Code('TextAreaField')} component is a wrapper around the "
            t"{Code('textarea')} HTML element. It also generates a label if not "
            t"disabled. Here is what it looks like:"
        ),
        TextAreaField(
            name="sample-text-area",
            label="Description",
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import TextAreaField

            TextAreaField(
                name="sample-text-area",
                label="Description",
            )
            """,
            language="python",
        ),
        Paragraph(
            "Similarly as for the input field, you can create the text area without "
            "the label."
        ),
        H2("Choices"),
        Paragraph(
            t"The {Code('ChoiceField')} component is a wrapper around the "
            t"{Code("<input type='radio'>")} HTML element. It also generates a label "
            t"if not disabled. Here is what it looks like:"
        ),
        ChoiceField(
            name="sample-choice-field",
            label="Are you a vegetarian?",
            choices=[("yes", "Yes"), ("no", "No")],
            selected="no",
        ),
        CodeBlock(
            """
            from ludic.catalog.forms import ChoiceField

            ChoiceField(
                name="sample-choice-field",
                label="Are you a vegetarian?",
                choices=[("yes", "Yes"), ("no", "No")],
                selected="no",
            ),
            """,
            language="python",
        ),
        H2("Form"),
        Paragraph(
            t"The {Code('Form')} component is a wrapper around the {Code('form')} "
            t"HTML element. Here is a sample form:"
        ),
        Form(
            InputField(
                name="sample-form-name",
                label="First Name",
                placeholder="Your First Name",
            ),
            TextAreaField(
                name="sample-form-description",
                label="Description",
            ),
            Cluster(ButtonSuccess("Submit")),
        ),
        CodeBlock(
            """
            from ludic.catalog.buttons import ButtonSuccess
            from ludic.catalog.forms import Form, InputField, TextAreaField
            from ludic.catalog.layouts import Cluster

            Form(
                InputField(
                    name="sample-form-name",
                    label="First Name",
                    placeholder="Your First Name",
                ),
                TextAreaField(
                    name="sample-form-description",
                    label="Description",
                ),
                Cluster(ButtonSuccess("Submit")),
            )
            """,
            language="python",
        ),
        Paragraph(
            t"We use the {Code('Cluster')} component to create a form with multiple "
            t"input fields and buttons. This component is described in the {
                Link('Layouts section', to=request.url_for('catalog:layouts').path)
            }. "
            t"You can also have the input field and the button aligned horizontally "
            t"using this layout component:"
        ),
        Form(
            Cluster(
                InputField(placeholder="First Name", aria_label="First Name"),
                SelectField(
                    Option("Age", disabled=True, selected=True),
                    Option("0-18"),
                    Option("18+"),
                    aria_label="Age",
                ),
                ButtonSuccess("Submit"),
            )
        ),
        CodeBlock(
            """
            from ludic.catalog.buttons import ButtonSuccess
            from ludic.catalog.forms import Form, InputField, Option, SelectField
            from ludic.catalog.layouts import Cluster

            Form(
                Cluster(
                    InputField(placeholder="First Name", aria_label="First Name"),
                    SelectField(
                        Option("Age", disabled=True, selected=True),
                        Option("0-18"),
                        Option("18+"),
                        aria_label="Age",
                    ),
                    ButtonSuccess("Submit"),
                )
            )
            """,
            language="python",
        ),
        H2("Generating Form Fields"),
        Paragraph(
            t"{Code('create_fields')} creates the fields from the types of a class. It "
            t"makes a field for every key with {Code('FieldMeta')}:"
        ),
        Form(
            *create_fields(
                PersonAttrs(first_name="John", last_name="Doe"), spec=PersonAttrs
            ),
        ),
        CodeBlock(
            """
            from typing import Annotated

            from ludic.attrs import Attrs
            from ludic.catalog.forms import FieldMeta, create_fields

            class PersonAttrs(Attrs):
                first_name: Annotated[str, FieldMeta()]
                last_name: Annotated[str, FieldMeta()]

            person = PersonAttrs(first_name="John", last_name="Doe")
            fields = create_fields(person, spec=PersonAttrs)
            """,
            language="python",
        ),
        List(
            Item(
                t"{Code('create_fields(spec=PersonAttrs)')} creates an empty form for "
                t"a new record."
            ),
            Item(
                t"For an object or a dictionary, a value that is missing or "
                t"{Code('None')} has no field. {Code('all_fields=True')} shows it as "
                t"an empty field."
            ),
            Item(
                t"{Code('errors={"first_name": "Enter a name."}')} shows messages at "
                t"the fields."
            ),
        ),
        H3("FieldMeta"),
        Table(
            TableHead("Argument", "What it does"),
            TableRow(
                Code("label"),
                Blank(
                    t"The text of the label. By default, it is the name of the key. "
                    t"With {Code('None')}, only screen readers get the name."
                ),
            ),
            TableRow(
                Code("kind"),
                Blank(
                    t"{Code('input')}, {Code('textarea')}, {Code('checkbox')} or "
                    t"{Code('select')}."
                ),
            ),
            TableRow(
                Code("type"),
                Blank(
                    t"The type of the input, such as {Code('text')}, {Code('email')}, "
                    t"{Code('number')}, {Code('date')}, {Code('password')} or "
                    t"{Code('file')}."
                ),
            ),
            TableRow(
                Code("attrs"),
                Blank(
                    t"Other attributes of the element, for example "
                    t"{Code('{"maxlength": 80}')}, and the options of a select."
                ),
            ),
            TableRow(
                Code("parser"),
                "A function that checks the submitted value and returns it.",
            ),
            TableRow(
                Code("error_message"),
                "The message if the value is missing or wrong.",
            ),
        ),
        Paragraph(
            t"A field with {Code('kind="select"')} takes its options "
            t"from {Code('attrs')} and selects the one with the current value. If the "
            t"current value is not among them, the field adds it, so saving the form "
            t"does not change it:"
        ),
        CodeBlock(
            """
            class TaskAttrs(Attrs):
                priority: Annotated[
                    int,
                    FieldMeta(
                        kind="select",
                        attrs={
                            "options": [
                                {"value": "1", "label": "Low"},
                                {"value": "2", "label": "High"},
                            ]
                        },
                    ),
                ]

            create_fields({"priority": 2}, spec=TaskAttrs)  # selects "High"
            """,
            language="python",
        ),
        Paragraph(
            t"{Code('parser')} checks the value when {
                Link('Parser', to=forms_url)
            } reads the form. Its message appears at the field:"
        ),
        CodeBlock(
            """
            from typing import Annotated

            from ludic.attrs import Attrs
            from ludic.catalog.forms import FieldMeta
            from ludic.web.parsers import ValidationError

            def parse_email(email: str) -> str:
                if len(email.split("@")) != 2:
                    raise ValidationError("Enter an email address.")
                return email

            class CustomerAttrs(Attrs):
                name: Annotated[str, FieldMeta(label="Full Name")]
                email: Annotated[str, FieldMeta(type="email", parser=parse_email)]
            """,
            language="python",
        ),
        request=request,
        active_item="catalog:forms",
    )
