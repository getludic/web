"""The app from the README of Ludic, whose code and page are on the homepage.

Keep the code the same as in the README. Only the handler of the form is different:
it does not store the book, so every visitor starts with the same table.
"""

import inspect
from collections.abc import Sequence
from typing import Literal

from ludic import Attrs
from ludic.catalog.pages import Body, Head, HtmlPage
from ludic.html import button, form, h1, input, label, table, tbody, td, th, thead, tr
from ludic.types import AnyChildren
from ludic.web import LudicApp
from ludic.web.parsers import Parser

app = LudicApp()


class Book(Attrs):
    title: str
    year: int


books: list[Book] = [
    {"title": "Emma", "year": 1815},
    {"title": "Frankenstein", "year": 1818},
    {"title": "Dracula", "year": 1897},
]


def BookRow(book: Book) -> tr:
    return tr(td(book["title"]), td(book["year"]))


def Field(name: str, type: Literal["text", "number"] = "text") -> label:
    return label(name.capitalize(), input(name=name, type=type, required=True))


def index() -> HtmlPage:
    return HtmlPage(
        Head(title="Books"),
        Body(
            h1("Books"),
            table(
                thead(tr(th("Title"), th("Year"))),
                tbody(map(BookRow, books), id="books"),
            ),
            form(
                Field("title"),
                Field("year", type="number"),
                button("Add"),
                hx_post="/books",
                hx_target="#books",
                hx_swap="beforeend",
            ),
            htmx_version="2.0.11",
        ),
        lang="en",
    )


INDEX_CODE = f'@app.get("/")\n{inspect.getsource(index)}'


def get_content(url: str) -> Sequence[AnyChildren]:
    """Get the content of the page, with a form that sends the book to the URL."""
    _, body = index().children
    for child in body.children:
        if isinstance(child, form):
            child.attrs["hx_post"] = url
    return body.children


@app.post("/")
def add_book(data: Parser[Book]) -> tr:
    return BookRow(data.validate())
