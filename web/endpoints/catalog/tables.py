from typing import Annotated

from ludic.attrs import Attrs
from ludic.catalog.forms import FieldMeta, Form
from ludic.catalog.headers import H1, H2, H3
from ludic.catalog.tables import ColumnMeta, Table, TableHead, TableRow, create_rows
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.web import Request

from web.pages import Page


class SamplePersonAttrs(Attrs):
    id: Annotated[int, ColumnMeta(label="ID")]
    name: Annotated[str, ColumnMeta(label="Full Name")]
    email: Annotated[str, ColumnMeta(label="Email")]


class SampleContactAttrs(Attrs):
    id: Annotated[int, ColumnMeta(identifier=True)]
    name: Annotated[str, ColumnMeta(label="Full Name")]
    email: Annotated[str, ColumnMeta(label="Email")]
    active: Annotated[bool, ColumnMeta(label="Active", kind=FieldMeta(kind="checkbox"))]


def tables(request: Request) -> Page:
    people_attrs_list: list[SamplePersonAttrs] = [
        {"id": 1, "name": "John Doe", "email": "john@j.com"},
        {"id": 2, "name": "Jane Smith", "email": "jane@s.com"},
    ]
    contacts_attrs_list: list[SampleContactAttrs] = [
        {"id": 1, "name": "John Doe", "email": "john@j.com", "active": True},
        {"id": 2, "name": "Jane Smith", "email": "jane@s.com", "active": False},
    ]

    return Page(
        H1("Tables"),
        Paragraph(
            t"The components in {Code('ludic.catalog.tables')} create a table by hand "
            t"or from a class with types, also with form fields in the cells. This "
            t"module is experimental, so its API may change."
        ),
        H2("Creating a Table"),
        Paragraph(
            t"The {Code('Table')} component accepts a {Code('TableHead')} as the first "
            t"item and any number of {Code('TableRow')} items. Type checkers do not "
            t"verify this order by default, see "
            t"{Link('Checking the Order', to='#checking-the-order')}."
        ),
        Table(
            TableHead("First Name", "Last Name", "Age"),
            TableRow("John", "Doe", 42),
            TableRow("Jane", "Smith", 23),
            classes=["text-align-center"],
        ),
        CodeBlock(
            """
            from ludic.catalog.tables import Table, TableHead, TableRow

            Table(
                TableHead("First Name", "Last Name", "Age"),
                TableRow("John", "Doe", 42),
                TableRow("Jane", "Smith", 23),
                classes=["text-align-center"],
            )
            """,
            language="python",
        ),
        Paragraph(
            "You can also specify different types of header and body. It might happen "
            "that you created your own component representing the table head and body:"
        ),
        CodeBlock(
            """
            from ludic.catalog.tables import Table

            from your_app.components import PersonHead, PersonRow

            Table[PersonHead, PersonRow](
                PersonHead("Name", "Age"),
                PersonRow("John", 42),
                PersonRow("Jane", 23),
            )
            """,
            language="python",
        ),
        H3("Checking the Order"),
        Paragraph(
            t"{Code('Table')} is generic. Without the square brackets, mypy infers the "
            t"types from the arguments, so a table with the head and the row swapped "
            t"passes. With the types in the square brackets, mypy checks the order:"
        ),
        CodeBlock(
            """
            Table(TableRow("1"), TableHead("Id"))  # passes

            Table[TableHead, TableRow](TableRow("1"), TableHead("Id"))
            # error: Argument 1 to "Table" has incompatible type "TableRow";
            #        expected "TableHead"
            # error: Argument 2 to "Table" has incompatible type "TableHead";
            #        expected "TableRow"
            """,
            language="python",
        ),
        Paragraph(
            "The square brackets are only for type checkers. They do not change how "
            "the table renders, and nothing checks the order at runtime."
        ),
        H2("Wide Tables on Paper"),
        Paragraph(
            "On a screen, a wide table scrolls. On paper, the browser makes the page "
            "smaller, so that the table fits. About 11 short columns fit on A4. For "
            "more columns, print the page in landscape:"
        ),
        CodeBlock(
            """
            from ludic.catalog.pages import Head
            from ludic.html import style

            Head(style({"@page": {"size": "landscape"}}), title="Report")
            """,
            language="python",
        ),
        H2("Generating Table Rows"),
        Paragraph(
            t"The {Code('create_rows')} function can be used to generate rows in the "
            t"table based on given specification. Here is an example:"
        ),
        CodeBlock(
            """
            from typing import Annotated

            from ludic.attrs import Attrs
            from ludic.catalog.tables import ColumnMeta, Table, create_rows

            class PersonAttrs(Attrs):
                id: Annotated[int, ColumnMeta(label="ID")]
                name: Annotated[str, ColumnMeta(label="Full Name")]
                email: Annotated[str, ColumnMeta(label="Email")]

            people: list[PersonAttrs] = [
                {"id": 1, "name": "John Doe", "email": "john@j.com"},
                {"id": 2, "name": "Jane Smith", "email": "jane@s.com"},
            ]

            rows = create_rows(people, spec=PersonAttrs)
            table = Table(*rows)
            """,
            language="python",
        ),
        Paragraph("This would render the following table:"),
        Table(
            *create_rows(people_attrs_list, spec=SamplePersonAttrs),
            classes=["text-align-center"],
        ),
        H3("Table With Form Fields"),
        Paragraph(
            t"Cells can have form fields. Put the table in a form and give "
            t"{Code('ColumnMeta')} a {Code('FieldMeta')} as {Code('kind')}:"
        ),
        Form(
            Table(*create_rows(contacts_attrs_list, spec=SampleContactAttrs)),
            classes=["text-align-center"],
        ),
        CodeBlock(
            """
            from typing import Annotated

            from ludic.attrs import Attrs
            from ludic.catalog.forms import FieldMeta, Form
            from ludic.catalog.tables import ColumnMeta, Table, create_rows

            class ContactAttrs(Attrs):
                id: Annotated[int, ColumnMeta(identifier=True)]
                name: Annotated[str, ColumnMeta(label="Full Name")]
                email: Annotated[str, ColumnMeta(label="Email")]
                active: Annotated[
                    bool,
                    ColumnMeta(label="Active", kind=FieldMeta(kind="checkbox")),
                ]

            contacts: list[ContactAttrs] = [
                {"id": 1, "name": "John Doe", "email": "john@j.com", "active": True},
                {"id": 2, "name": "Jane Smith", "email": "jane@s.com", "active": False},
            ]

            rows = create_rows(contacts, spec=ContactAttrs)
            form = Form(Table(*rows))
            """,
            language="python",
        ),
        Paragraph(
            t"The field has no visible label, because the column has a header. Screen "
            t"readers get the text of the header. With {Code('label')} in "
            t"{Code('FieldMeta')}, the label is visible."
        ),
        Paragraph(
            t"The value of the column with {Code('identifier=True')} is a part of the "
            t"name of each field, so that {Code('ListParser')} can tell the rows "
            t"apart, see the {
                Link(
                    'Parsers section',
                    to=f'{request.url_for("docs:web_framework").path}#parsing-collections',
                )
            } of the documentation."
        ),
        request=request,
        active_item="tables",
    )
