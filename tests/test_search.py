import re
from html.parser import HTMLParser

from ludic.catalog.lists import Item, List
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.catalog.typography import CodeBlock, Link, Paragraph
from ludic.html import mark
from starlette.testclient import TestClient

from web import config
from web.search.excerpts import MAX_WORDS, MIN_WORDS, Content
from web.search.texts import get_texts
from web.server import app

# The words with the pages of which one is expected at the first or second place.
EXPECTED = {
    "test": {"/docs/web-framework#testing", "/docs/checks#in-tests"},
    "form": {"/docs/forms", "/catalog/forms"},
    "htmx": {"/docs/htmx"},
    "theme": {"/docs/themes"},
    "table": {"/catalog/tables"},
    "FastAPI": {"/docs/integrations#fastapi"},
    "t-string": {"/docs/t-strings"},
    "csp": {"/docs/styles#css-styling"},
    "install": {"/docs/#installation", "/docs/getting-started#installation-steps"},
}
VOID = {"br", "hr", "img", "input", "link", "meta"}


class Tree(HTMLParser):
    """Collects the elements with their parents, as they are written."""

    def __init__(self, html: str) -> None:
        super().__init__()
        self.open: list[tuple[str, str]] = []
        self.found: list[tuple[str, list[tuple[str, str]]]] = []
        self.feed(html)
        assert not self.open

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.found.append((tag, [*self.open]))
        if tag not in VOID:
            self.open.append((tag, dict(attrs).get("class") or ""))

    def handle_endtag(self, tag: str) -> None:
        assert self.open.pop()[0] == tag


def search(client: TestClient, query: str) -> str:
    response = client.post("/search/", data={"search": query})
    assert response.status_code == 200
    html: str = response.text
    return html


def get_urls(html: str) -> list[str]:
    return re.findall(r'<h2><a href="([^"]+)"', html)


def test_results_are_valid_small_and_in_a_good_order() -> None:
    with TestClient(app) as client:
        for word in EXPECTED:
            html = search(client, word)
            assert len(html.encode()) < 40_000, word
            assert set(get_urls(html)[:2]) & EXPECTED[word], word

            results = html.count("<li")
            assert 0 < results <= config.SEARCH_MAX_RESULTS
            assert html.count("<a ") == results
            for tag, parents in Tree(html).found:
                assert tag != "a" or "a" not in dict(parents), word
                if ("p", "excerpt") in parents:
                    assert tag == "mark", word


def test_excerpts_are_short_and_have_the_word() -> None:
    with TestClient(app) as client:
        for word in EXPECTED:
            excerpts = re.findall(r'<p class="excerpt">(.*?)</p>', search(client, word))
            assert "<mark>" in excerpts[0], word
            for excerpt in excerpts:
                text = re.sub(r"<[^>]+>", "", excerpt)
                assert 0 < len(re.findall(r"[^\s…·–]+", text)) <= MAX_WORDS


def test_links_of_the_results_lead_to_a_heading() -> None:
    with TestClient(app) as client:
        documents = client.app_state["index"].documents.values()
        pages: dict[str, str] = {}
        for document in documents:
            path, _, anchor = document.url.partition("#")
            if path not in pages:
                pages[path] = client.get(path).text
            assert not anchor or f'id="{anchor}"' in pages[path], document.url


def test_result_says_which_page_it_is_from() -> None:
    with TestClient(app) as client:
        html = search(client, "test")
        assert '<p class="place">Docs / Checks During Development</p>' in html


def test_words_are_found_and_marked_in_all_their_forms() -> None:
    with TestClient(app) as client:
        assert get_urls(search(client, "THEMES")) == get_urls(search(client, "theme"))
        assert get_urls(search(client, "thème")) == get_urls(search(client, "theme"))
        assert "<mark>theme</mark>" in search(client, "THEMES")
        assert "<mark>t-strings</mark>" in search(client, "t-string")


def test_number_of_all_results_is_shown_and_announced() -> None:
    with TestClient(app) as client:
        html = search(client, "form")
        found = re.findall(r"(\d+) results, the first 20 are here\.", html)
        assert len(found) == 2 and int(found[0]) > 20
        assert '<p id="search-status">' in html
        assert 'id="search-status" role="status"' in client.get("/").text


def test_no_results_link_to_the_parts_of_the_site() -> None:
    with TestClient(app) as client:
        for query in ("žluťoučký", "xyzzy " * 50, "?"):
            html = search(client, query)
            assert "No results found" in html
            for path in ("/docs/", "/catalog/", "/examples/"):
                assert f'href="{path}"' in html


def test_query_is_escaped() -> None:
    with TestClient(app) as client:
        query = '<script>alert("1")</script> \' "'
        for html in (
            search(client, query),
            client.get("/", params={"search": query}).text,
        ):
            assert "<script>alert" not in html
            assert "&lt;script&gt;alert" in html
            assert '1")' not in html.split('name="search"')[-1].split(">")[0]


def test_address_with_a_query_shows_the_results() -> None:
    with TestClient(app) as client:
        for path in ("/", "/docs/forms", "/missing"):
            html = client.get(path, params={"search": "table"}).text
            assert get_urls(html) == get_urls(search(client, "table"))
            assert 'value="table"' in html
            assert html.count('id="main-content"') == 1

            empty = client.get(path, params={"search": ""}).text
            assert "Search results" not in empty


def test_empty_query_leads_back_to_the_page() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/search/",
            data={"search": " "},
            headers={"HX-Current-Url": "http://testserver/docs/forms?a=1&search=table"},
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert response.headers["location"] == "http://testserver/docs/forms?a=1"


def get_content(*elements: object) -> Content:
    return Content.from_texts(text for item in elements for text in get_texts(item))


def test_excerpt_is_taken_around_the_word() -> None:
    before, after = "Before it. " * 30, " after" * 60
    content = get_content(Paragraph(before, "We read ", Link("birds", to="/"), after))
    excerpt = content.get_excerpt({"bird"}, False)
    assert excerpt[:2] == ["We read ", mark("birds")]
    text = "".join(map(str, excerpt))
    assert text.endswith("after …")
    assert MIN_WORDS <= len(text.split()) <= MAX_WORDS

    content = get_content(Paragraph("before " * 50, "bird", " after" * 50))
    excerpt = content.get_excerpt({"bird"}, False)
    assert str(excerpt[0]).startswith("… before ") and excerpt[1] == mark("bird")


def test_code_is_in_the_excerpt_only_if_the_word_is_nowhere_else() -> None:
    content = get_content(
        CodeBlock("bird()\nfish()"),
        Paragraph("A bird."),
        List(Item("One"), Item("Two")),
        Table(TableHead("Cat", "Dog"), TableRow("Tom", "Rex")),
    )
    assert content.get_excerpt({"bird"}, False) == ["A ", mark("bird"), ". One · Two"]
    assert content.get_excerpt({"fish"}, False) == ["bird() ", mark("fish"), "()"]
    assert content.get_excerpt({"rex"}, False) == ["Tom – ", mark("Rex")]
