"""The texts in the elements of a page, without its live previews."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import Literal

from ludic.base import BaseElement
from ludic.catalog.headers import H3, H4
from ludic.catalog.lists import Item, List, NumberedList
from ludic.catalog.messages import Message, Title
from ludic.catalog.quotes import Quote
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import CodeBlock, Paragraph
from ludic.html import b, br, em, h3, h4, i, li, ol, p, strong, ul

from web.charts import BarChart, ChartGrid
from web.components import Quote as SiteQuote

LISTS = List | NumberedList | ul | ol
TEXTS = (
    Paragraph
    | p
    | b
    | strong
    | i
    | em
    | Item
    | li
    | Message
    | Title
    | Quote
    | SiteQuote
)


@dataclass(frozen=True)
class Text:
    """A paragraph, an item of a list, a heading, a block of code or a row."""

    content: str
    kind: Literal["text", "heading", "code"] = "text"


def get_text(node: object) -> str:
    """Get the text of a node on one line."""
    if isinstance(node, br):
        return " "
    if isinstance(node, BaseElement):
        return "".join(map(get_text, node.children))
    return "" if node is None else str(node)


def join_cells(cells: Iterable[object]) -> str:
    return " – ".join(filter(None, (get_text(cell).strip() for cell in cells)))


def get_mixed_texts(node: BaseElement) -> Iterator[Text]:
    """Get the text of the node and the texts of the blocks inside of it."""
    inline = ""
    for child in node.children:
        if isinstance(child, LISTS | CodeBlock | Table | Paragraph | p | Title):
            yield Text(inline)
            yield from get_texts(child)
            inline = ""
        else:
            inline += get_text(child)
    yield Text(inline)


def get_list_texts(node: BaseElement) -> Iterator[Text]:
    for item in node.children:
        if isinstance(item, BaseElement):
            yield from get_mixed_texts(item)
        else:
            yield Text(str(item))


def get_table_texts(node: Table) -> Iterator[Text]:
    for row in node.children:
        if isinstance(row, TableHead | TableRow):
            yield Text(join_cells(row.children), "code")


def get_chart_texts(node: BarChart) -> Iterator[Text]:
    yield Text(node.attrs["title"], "heading")
    yield from get_mixed_texts(node)
    for bar in node.attrs["bars"]:
        yield Text(f"{bar.label} – {bar.text}", "code")


def get_texts(node: object) -> Iterator[Text]:
    """Get the texts of a part of a page. Live previews have none."""
    if isinstance(node, H3 | H4 | h3 | h4):
        yield Text(get_text(node), "heading")
    elif isinstance(node, CodeBlock):
        yield Text(get_text(node), "code")
    elif isinstance(node, Table):
        yield from get_table_texts(node)
    elif isinstance(node, BarChart):
        yield from get_chart_texts(node)
    elif isinstance(node, ChartGrid):
        for chart in node.children:
            yield from get_chart_texts(chart)
    elif isinstance(node, LISTS):
        yield from get_list_texts(node)
    elif isinstance(node, TEXTS):
        yield from get_mixed_texts(node)
