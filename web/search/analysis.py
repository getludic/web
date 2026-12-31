import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass

from Stemmer import Stemmer  # type: ignore

STOPWORDS = {
    "the",
    "be",
    "to",
    "of",
    "and",
    "a",
    "in",
    "that",
    "have",
    "i",
    "it",
    "for",
    "not",
    "on",
    "with",
    "he",
    "as",
    "you",
    "do",
    "at",
    "this",
    "but",
    "his",
    "by",
    "from",
    "ludic",
}

# People search for the short name, the documentation has the long one.
ABBREVIATIONS = {
    "csp": "contentsecuritypolicy",
    "js": "javascript",
}

WORD = re.compile(r"\S+")
PART = re.compile(r"[^\W_]+")
STEMMER = Stemmer("english")


@dataclass(frozen=True)
class Token:
    """A searchable word and its place in the text."""

    term: str
    start: int
    end: int


def get_term(word: str) -> str:
    """Get the form of the word that the index has, or "" if it is not searchable."""
    # Accents become characters of their own, which are left out.
    word = unicodedata.normalize("NFKD", word.lower())
    word = "".join(PART.findall(word))
    if word in STOPWORDS:
        return ""
    return str(STEMMER.stemWord(ABBREVIATIONS.get(word, word)))


def tokenize(text: str) -> Iterator[Token]:
    """Get the words of the text, and also the parts of words such as `theme.colors`."""
    for word in WORD.finditer(text):
        parts = [(m.start(), m.end()) for m in PART.finditer(text, *word.span())]
        if not parts:
            continue
        start, end = parts[0][0], parts[-1][1]
        if term := get_term(text[start:end]):
            yield Token(term, start, end)
        if len(parts) > 1:
            for start, end in parts:
                # A letter alone, such as the one in "t-string", says nothing.
                if end - start > 1 and (term := get_term(text[start:end])):
                    yield Token(term, start, end)


def analyze(text: str) -> list[str]:
    """Get the terms of a query, where a word such as `t-string` stays whole."""
    terms = (get_term(word) for word in WORD.findall(text))
    return list(dict.fromkeys(term for term in terms if term))
