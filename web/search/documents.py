from collections import Counter
from collections.abc import Collection
from dataclasses import dataclass, field

from .analysis import tokenize
from .excerpts import Content, Excerpt


def count_terms(text: str) -> Counter[str]:
    return Counter(token.term for token in tokenize(text))


@dataclass
class Document:
    """A section of a page, which is one result of the search."""

    id: int
    title: str
    # The names of the page and of its part of the site, e.g. ("Docs", "Forms").
    place: tuple[str, str]
    content: Content
    url: str
    # The text before the first subheading stands for the whole page.
    is_page: bool = False

    title_terms: Counter[str] = field(init=False)
    page_terms: Counter[str] = field(init=False)
    heading_terms: Counter[str] = field(init=False)
    text_terms: Counter[str] = field(init=False)
    code_terms: Counter[str] = field(init=False)

    def __post_init__(self) -> None:
        self.title_terms = count_terms(self.title)
        self.page_terms = count_terms(self.place[1])
        self.heading_terms = Counter(
            token.term for flow, _ in self.content.headings for token in flow.tokens
        )
        self.text_terms = Counter(
            token.term
            for flow in (self.content.texts, self.content.summary)
            for token in flow.tokens
        )
        self.code_terms = Counter(
            token.term for flow in self.content.codes for token in flow.tokens
        )

    @property
    def terms(self) -> set[str]:
        return {
            *self.title_terms,
            *self.page_terms,
            *self.heading_terms,
            *self.text_terms,
            *self.code_terms,
        }

    @property
    def length(self) -> int:
        return self.text_terms.total() + self.code_terms.total()

    def get_excerpt(self, terms: Collection[str]) -> Excerpt:
        titles = self.title_terms.keys() | self.page_terms.keys()
        return self.content.get_excerpt(terms, not titles.isdisjoint(terms))
