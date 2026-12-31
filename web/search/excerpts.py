"""Short excerpts of a text around the searched words."""

import re
from bisect import bisect_right
from collections.abc import Collection, Iterable
from dataclasses import dataclass, field

from ludic.html import mark

from .analysis import WORD, Token, tokenize
from .texts import Text

type Excerpt = list[str | mark]

MIN_WORDS = 25
MAX_WORDS = 35
# Three lines have to be enough on a computer, also with long words.
MAX_LENGTH = 230
# Words before the found one. More of them would push it out of three short lines.
MAX_LEAD = 12
MAX_LEAD_LENGTH = 90
CUT_LEAD = 5

SENTENCE_END = re.compile(r"""(?<!e\.g)(?<!i\.e)(?<!etc)[.!?]['"”’)]*$""")


@dataclass
class Flow:
    """Texts written one after another, with the places where sentences start."""

    content: str = ""
    words: list[tuple[int, int]] = field(default_factory=list)
    sentences: list[int] = field(default_factory=list)
    tokens: list[Token] = field(default_factory=list)

    def add(self, text: str, separator: str = " ") -> None:
        if self.content:
            self.content += separator
        offset = len(self.content)
        self.content += text
        previous = ""
        for match in WORD.finditer(text):
            word = match.group()
            if not previous or (
                SENTENCE_END.search(previous) and not word[0].islower()
            ):
                self.sentences.append(len(self.words))
            self.words.append((offset + match.start(), offset + match.end()))
            previous = word
        self.tokens += [
            Token(token.term, offset + token.start, offset + token.end)
            for token in tokenize(text)
        ]

    def find(self, terms: Collection[str]) -> tuple[int, int] | None:
        """Find the first place with the most of the terms near to each other.

        Returns:
            The number of the terms there and the number of the first word, if any.
        """
        found = [
            (bisect_right(self.words, (token.start, len(self.content))) - 1, token.term)
            for token in self.tokens
            if token.term in terms
        ]
        best: tuple[int, int] | None = None
        for index, (word, _) in enumerate(found):
            near = set()
            for other, term in found[index:]:
                if other >= word + MIN_WORDS - MAX_LEAD:
                    break
                near.add(term)
            if best is None or len(near) > best[0]:
                best = (len(near), word)
        return best

    def cut(self, word: int) -> str:
        """Cut out about 30 words around the given one."""
        rest = len(self.words) - word
        place = self.words[word][0]
        first = word
        while (
            first > max(0, word - MAX_LEAD)
            and place - self.words[first - 1][0] <= MAX_LEAD_LENGTH
        ):
            first -= 1
        starts = [start for start in self.sentences if first <= start <= word]
        if starts:
            # The end of a section can be short, so it gets the sentences before it.
            start = starts[0] if rest < MIN_WORDS else starts[-1]
        else:
            start = max(first, word - CUT_LEAD)

        end = start + 1
        while end < min(len(self.words), start + MAX_WORDS):
            if self.words[end][1] - self.words[start][0] > MAX_LENGTH:
                break
            end += 1
        if end < len(self.words) and end not in self.sentences:
            ends = [i for i in self.sentences if start + MIN_WORDS <= i < end]
            end = ends[-1] if ends else min(end, start + MAX_WORDS - 5)

        text = self.content[self.words[start][0] : self.words[end - 1][1]]
        if start not in self.sentences:
            text = f"… {text}"
        if end < len(self.words) and end not in self.sentences:
            text = f"{text.rstrip(',;:–(')} …"
        return text


@dataclass
class Content:
    """The texts of a section, from which the excerpts are taken."""

    texts: Flow = field(default_factory=Flow)
    # With the number of the first word after the heading.
    headings: list[tuple[Flow, int]] = field(default_factory=list)
    codes: list[Flow] = field(default_factory=list)
    # The description of the page, for words that are not in the texts.
    summary: Flow = field(default_factory=Flow)

    @classmethod
    def from_texts(cls, texts: Iterable[Text], summary: str = "") -> Content:
        content = cls()
        content.summary.add(summary)
        separator = " "
        for text in texts:
            line = " ".join(text.content.split())
            if not line:
                continue
            if text.kind == "text":
                content.texts.add(line, separator)
                # The items of a list often end without a period.
                separator = " " if line[-1] in ".!?:;,”" else " · "
                continue
            separator = " … "
            flow = Flow()
            flow.add(line)
            if text.kind == "heading":
                content.headings.append((flow, len(content.texts.words)))
            else:
                content.codes.append(flow)
        return content

    def get_excerpt(self, terms: Collection[str], in_title: bool) -> Excerpt:
        """Get the text around the terms, which are marked.

        Code and tables are used only if the terms are nowhere else.
        """
        return mark_terms(self._get_text(terms, in_title), terms)

    def _get_text(self, terms: Collection[str], in_title: bool) -> str:
        for flow in (self.texts, self.summary):
            if place := flow.find(terms):
                return flow.cut(place[1])

        words = len(self.texts.words)
        for heading, word in self.headings:
            if word < words and heading.find(terms):
                return self.texts.cut(word)
        texts = [flow for flow in (self.texts, self.summary) if flow.words]
        if texts and in_title:
            return texts[0].cut(0)

        places = [(place, code) for code in self.codes if (place := code.find(terms))]
        if places:
            (_, word), code = max(places, key=lambda item: item[0][0])
            return code.cut(word)
        texts += self.codes
        return texts[0].cut(0) if texts else ""


def mark_terms(text: str, terms: Collection[str]) -> Excerpt:
    """Put the words with one of the terms in the element ``mark``."""
    excerpt: Excerpt = []
    position = 0
    for token in tokenize(text):
        if token.term in terms and token.start >= position:
            excerpt.append(text[position : token.start])
            excerpt.append(mark(text[token.start : token.end]))
            position = token.end
    excerpt.append(text[position:])
    return [part for part in excerpt if part]
