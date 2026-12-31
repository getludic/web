import importlib
import math
from collections import Counter
from collections.abc import Callable, Iterator
from typing import Any

from ludic.base import BaseElement
from ludic.catalog.headers import H1, H2
from ludic.catalog.utils import text_to_kebab
from ludic.web import LudicApp, Request
from ludic.web.datastructures import URLPath
from starlette._utils import is_async_callable

from web.navigation import SECTIONS, PageInfo
from web.pages import Page

from .analysis import WORD, analyze, tokenize
from .documents import Document
from .excerpts import Content
from .texts import get_texts

# How much a word counts in the title of a section or a page. All its places in the
# text together count less than 1, however many there are.
TITLE_WEIGHT = 2.0
PAGE_WEIGHT = 2.0
SUBPAGE_WEIGHT = 0.25
HEADING_WEIGHT = 0.5
# A word in a paragraph says more than one in code.
CODE_WEIGHT = 0.25

# The usual parameters of BM25: how fast more places of a word stop to matter, and
# how much a long text is at a disadvantage.
SATURATION = 1.2
LENGTH_PENALTY = 0.75


def get_share(term: str, title: Counter[str]) -> float:
    """Get how much of the title is the term, which is all of it in "Forms"."""
    if term not in title:
        return 0.0
    return 0.5 + 0.5 * title[term] / title.total()


class Index:
    """Ludic Web search index."""

    index: dict[str, set[int]]
    documents: dict[int, Document]

    def __init__(self) -> None:
        self.index = {}
        self.documents = {}
        self.total_length = 0

    def index_document(self, document: Document) -> None:
        self.documents[document.id] = document
        self.total_length += document.length
        for term in document.terms:
            self.index.setdefault(term, set()).add(document.id)

    def inverse_document_frequency(self, term: str) -> float:
        frequency = len(self.index.get(term, ()))
        return math.log(1 + len(self.documents) / (1 + frequency))

    def get_terms(self, query: str) -> list[str]:
        """Get the terms to search for.

        A word such as `forms/errors` that is nowhere on the site is searched by its
        parts.
        """
        terms = []
        for word in WORD.findall(query):
            whole = analyze(word)
            if whole and whole[0] not in self.index:
                parts = [token.term for token in tokenize(word)]
                terms += parts[1:] or whole
            else:
                terms += whole
        return list(dict.fromkeys(terms))

    def search(self, query: str) -> list[Document]:
        """Find the documents with all the words of the query, the best ones first."""
        terms = self.get_terms(query)
        if not terms:
            # The query has only stop words or punctuation, e.g. "the" or "?".
            return []

        found = set.intersection(*(self.index.get(term, set()) for term in terms))
        return sorted(
            (self.documents[id] for id in found),
            # The order of the site decides between equal ones.
            key=lambda document: (-self.get_score(document, terms), document.id),
        )

    def get_score(self, document: Document, terms: list[str]) -> float:
        average = self.total_length / len(self.documents) or 1
        length = 1 - LENGTH_PENALTY + LENGTH_PENALTY * document.length / average
        page_weight = PAGE_WEIGHT if document.is_page else SUBPAGE_WEIGHT

        score = 0.0
        for term in terms:
            count = (
                document.text_terms[term] + CODE_WEIGHT * document.code_terms[term]
            ) / length
            score += self.inverse_document_frequency(term) * (
                TITLE_WEIGHT * get_share(term, document.title_terms)
                + page_weight * get_share(term, document.page_terms)
                + HEADING_WEIGHT * (term in document.heading_terms)
                + count / (SATURATION + count)
            )
        return score


class _FakeRequest:
    def __init__(self, app: LudicApp) -> None:
        self.app = app

    def url_for(
        self, endpoint: Callable[[Request], Page] | str, *args: Any, **kwargs: Any
    ) -> URLPath:
        result = self.app.url_path_for(endpoint, *args, **kwargs)
        result.path = result  # type: ignore
        return result

    def url_path_for(
        self, endpoint: Callable[[Request], Page] | str, *args: Any, **kwargs: Any
    ) -> URLPath:
        return self.app.url_path_for(endpoint, *args, **kwargs)


def get_sections(page: Page) -> Iterator[tuple[H1 | H2, list[BaseElement]]]:
    """Split the page by its headings, except for those that are only shown there."""
    heading: H1 | H2 | None = None
    content: list[BaseElement] = []
    for child in page.children:
        if isinstance(child, H1 | H2) and (
            heading is None or child.attrs.get("anchor") is not False
        ):
            if heading:
                yield heading, content
            heading, content = child, []
        elif heading and isinstance(child, BaseElement):
            content.append(child)
    if heading:
        yield heading, content


def get_documents(
    page: Page, info: PageInfo, section: str, path: str
) -> Iterator[Document]:
    for heading, elements in get_sections(page):
        texts = [text for element in elements for text in get_texts(element)]
        is_page = isinstance(heading, H1)
        if not texts and not is_page:
            continue  # It has only a live preview, such as "Demo".
        anchor = heading.attrs.get("id") or text_to_kebab(heading.text)
        yield Document(
            id=0,
            title=heading.text,
            place=(section, info.title),
            content=Content.from_texts(texts, info.description if is_page else ""),
            url=path if is_page else f"{path}#{anchor}",
            is_page=is_page,
        )


async def build_index(app: LudicApp) -> Index:
    indexer = Index()

    for section in SECTIONS:
        for info in section.pages:
            module = importlib.import_module(
                f"web.endpoints.{section.name}.{info.name}"
            )
            endpoint = getattr(module, info.name)

            if is_async_callable(endpoint):
                response = await endpoint(_FakeRequest(app))
            else:
                response = endpoint(_FakeRequest(app))

            if not isinstance(response, Page):
                continue

            path = app.url_path_for(f"{section.name}:{info.name}")
            for document in get_documents(response, info, section.short_title, path):
                document.id = len(indexer.documents)
                indexer.index_document(document)

    return indexer
