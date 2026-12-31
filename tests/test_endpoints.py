import hashlib
import re
from html import unescape
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

from ludic.catalog.lists import Item, List, NumberedList
from ludic.catalog.typography import Link
from ludic.styles import format_styles, from_loaded
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route
from starlette.testclient import TestClient

from web import config
from web.endpoints.catalog.index import UTILITIES
from web.markdown import to_markdown
from web.middlewares import PerformanceMiddleware
from web.navigation import SECTIONS
from web.server import app

routes: list[str] = [
    "/",
    "/catalog/",
    "/catalog/buttons/",
    "/catalog/forms/",
    "/catalog/layouts/",
    "/catalog/loaders/",
    "/catalog/messages/",
    "/catalog/tables/",
    "/catalog/typography/",
    "/docs/",
    "/docs/getting-started/",
    "/docs/components/",
    "/docs/htmx/",
    "/docs/styles/",
    "/docs/web-framework/",
    "/docs/integrations/",
    "/docs/performance/",
    "/docs/t-strings/",
    "/docs/themes/",
    "/docs/forms/",
    "/docs/checks/",
    "/docs/comparison/",
    "/examples/",
    "/examples/bulk-update/",
    "/examples/click-to-edit/",
    "/examples/click-to-load/",
    "/examples/delete-row/",
    "/examples/edit-row/",
    "/examples/form-errors/",
    "/examples/infinite-scroll/",
    "/examples/inline-validation/",
    "/examples/lazy-loading/",
    "/examples/progress-bar/",
    "/examples/complex-layout/",
    "/examples/cascading-selects/",
    "/llms.txt",
    "/llms-full.txt",
    "/sitemap.xml",
    "/robots.txt",
    "/status/live/",
    "/status/ready/",
]


def test_all_endpoints() -> None:
    with TestClient(app) as client:
        for route in routes:
            assert client.get(route).status_code == 200


def test_every_page_has_markdown_and_is_in_llms_txt() -> None:
    with TestClient(app) as client:
        llms_txt = client.get("/llms.txt")
        assert llms_txt.status_code == 200
        assert llms_txt.text.startswith("# Ludic\n\n> ")

        for section in SECTIONS:
            for page in section.pages:
                path = app.url_path_for(f"{section.name}:{page.name}")
                assert client.get(path).status_code == 200
                markdown_path = (
                    f"{path}index.md" if path.endswith("/") else f"{path}.md"
                )
                assert f"https://getludic.dev{markdown_path})" in llms_txt.text

                response = client.get(markdown_path)
                assert response.status_code == 200
                assert response.headers["content-type"].startswith("text/markdown")
                assert f"Source: https://getludic.dev{path}\n" in response.text


def test_markdown_keeps_code_and_drops_live_demos() -> None:
    with TestClient(app) as client:
        text = client.get("/examples/click-to-edit.md").text
        assert text.startswith("# Click To Edit\n")
        assert "```python\nfrom typing import Annotated, NotRequired\n" in text
        assert "## Demo" not in text
        assert "<" not in text.split("```")[0]

        full = client.get("/llms-full.txt").text
        assert "# Click To Edit\n" in full
        assert "# Getting Started\n" in full


def test_markdown_has_items_without_a_component() -> None:
    items = (Link("Docs", to="/docs/"), "text", Item("item"))
    assert to_markdown((List(*items),)) == (
        "- [Docs](https://getludic.dev/docs/)\n- text\n- item\n"
    )
    assert to_markdown((NumberedList("one", "two"),)) == "1. one\n2. two\n"


def test_unknown_markdown_page_is_404() -> None:
    with TestClient(app) as client:
        assert client.get("/docs/missing.md").status_code == 404
        assert client.get("/unknown/index.md").status_code == 404


def test_sitemap_lists_every_page() -> None:
    with TestClient(app) as client:
        sitemap = client.get("/sitemap.xml").text
        for section in SECTIONS:
            for page in section.pages:
                path = app.url_path_for(f"{section.name}:{page.name}")
                assert f"<loc>https://getludic.dev{path}</loc>" in sitemap


def test_pages_in_the_sitemap_have_their_own_title_and_description() -> None:
    def content(html: str, pattern: str) -> str:
        found: list[str] = re.findall(pattern, html.split("</head>")[0])
        assert len(found) == 1, pattern
        return unescape(found[0])

    titles: dict[str, str] = {}
    descriptions: dict[str, str] = {}
    with TestClient(app) as client:
        llms_txt = client.get("/llms.txt").text
        for url in re.findall("<loc>(.+?)</loc>", client.get("/sitemap.xml").text):
            path = url.removeprefix("https://getludic.dev")
            html = client.get(path).text

            title = content(html, "<title>(.*?)</title>")
            assert title.endswith(" | Ludic"), path
            assert len(title) <= 60, (path, len(title))
            assert title not in titles, (path, titles[title])
            titles[title] = path

            description = content(html, '<meta name="description" content="(.*?)">')
            assert 50 <= len(description) <= 155, (path, len(description))
            assert description not in descriptions, (path, descriptions[description])
            descriptions[description] = path

            for name, expected in (
                ('property="og:title"', title),
                ('property="og:description"', description),
                ('property="og:url"', url),
                ('name="twitter:title"', title),
                ('name="twitter:description"', description),
            ):
                assert content(html, f'<meta {name} content="(.*?)">') == expected
            assert content(html, '<link rel="canonical" href="(.*?)">') == url
            if path != "/":
                assert f"): {description}\n" in llms_txt, path
    assert len(titles) == 1 + sum(len(section.pages) for section in SECTIONS)


def test_canonical_address_ignores_the_host_and_the_query() -> None:
    canonical = '<link rel="canonical" href="https://getludic.dev/docs/htmx">'
    with TestClient(app, base_url="https://www.getludic.dev") as client:
        assert canonical in client.get("/docs/htmx?search=button").text
        assert 'rel="canonical"' not in client.get("/missing").text


def test_table_of_contents_links_to_existing_headings() -> None:
    with TestClient(app) as client:
        for section in SECTIONS:
            for page in section.pages:
                path = app.url_path_for(f"{section.name}:{page.name}")
                html = client.get(path).text
                toc = html.split('class="table-of-contents"', 1)[1].split("</nav>")[0]
                targets = re.findall(r'href="#([^"]+)"', toc)
                for target in targets:
                    assert f'id="{target}"' in html, (path, target)


def test_headings_do_not_skip_levels() -> None:
    with TestClient(app) as client:
        sitemap = client.get("/sitemap.xml").text
        for url in re.findall("<loc>https://[^/]+(.*?)</loc>", sitemap):
            html = client.get(url).text
            levels = [
                int(level)
                for level, attrs in re.findall(r"<h([1-6])\b([^>]*)>", html)
                if 'role="presentation"' not in attrs
            ]
            assert levels[0] == 1, url
            for previous, level in pairwise(levels):
                assert level <= previous + 1, (url, levels)


def test_only_small_controls_have_a_tooltip() -> None:
    small = {"a", "abbr", "button", "img", "input", "select", "textarea"}
    with TestClient(app) as client:
        paths = [
            app.url_path_for(f"{section.name}:{page.name}")
            for section in SECTIONS
            for page in section.pages
        ]
        for path in ("/", *paths):
            tags = re.findall(r"<(\w+)\s[^>]*?\btitle=", client.get(path).text)
            assert set(tags) <= small, path


def test_every_page_links_its_markdown_version() -> None:
    with TestClient(app) as client:
        for section in SECTIONS:
            for page in section.pages:
                path = app.url_path_for(f"{section.name}:{page.name}")
                html = client.get(path).text
                markdown = f"{path}index.md" if path.endswith("/") else f"{path}.md"
                assert (
                    f'<link rel="alternate" type="text/markdown" href="{markdown}">'
                ) in html
                assert f'href="{markdown}">View as Markdown</a>' in html


def test_pages_have_a_language() -> None:
    with TestClient(app) as client:
        for path in ("/", "/docs/", "/examples/progress-bar", "/missing"):
            assert '<html lang="en">' in client.get(path).text


def get_style_links(html: str) -> list[str]:
    return re.findall(r'href="(/_ludic/styles/[^"]+)"', html)


def test_every_page_links_to_the_same_styles() -> None:
    with TestClient(app) as client:
        links = get_style_links(client.get("/").text)
        assert len(links) == 2
        for path in ("/docs/performance", "/catalog/", "/examples/", "/missing"):
            assert get_style_links(client.get(path).text) == links, path


def test_pages_have_light_and_dark_styles() -> None:
    with TestClient(app) as client:
        html = client.get("/docs/").text
        assert html.count("<style") == 1  # fonts
        assert 'media="(prefers-color-scheme: dark)" id="ludic-dark-styles"' in html
        light, dark = get_style_links(html)
        assert "color-scheme: light;" in client.get(light).text
        assert "color-scheme: dark;" in client.get(dark).text
        assert 'class="color-scheme-toggle"' in html


def test_homepage_sections() -> None:
    with TestClient(app) as client:
        html = client.get("/").text
        assert "Typed HTML components in" in html
        assert 'id="frameworks"' in html
        assert html.count('class="tab-input"') == 4
        assert 'id="counter"' in html
        assert "Guides for coding agents" in html
        assert 'id="agents"' in html
        assert 'href="/llms.txt"' in html
        assert "&lt;p&gt;Hello" not in html.split("<pre")[0]
        assert client.get("/code-samples/0").status_code == 404


def test_click_replaces_only_the_counter_in_its_panel() -> None:
    with TestClient(app) as client:
        for path in ("/", "/docs/"):
            assert client.get(path).text.count('class="counter-panel"') == 1, path
        html = client.get("/docs/counter/1").text
        assert 'id="counter"' in html
        assert "counter-panel" not in html


def test_table_rows_have_as_many_cells_as_the_header() -> None:
    with TestClient(app) as client:
        for section in SECTIONS:
            for page in section.pages:
                path = app.url_path_for(f"{section.name}:{page.name}")
                for table in client.get(path).text.split("<table")[1:]:
                    rows = table.split("</table>")[0].split("<tr")[1:]
                    cells = {len(re.findall(r"<t[hd][ >]", row)) for row in rows}
                    assert len(cells) == 1, (path, cells)


def test_search() -> None:
    with TestClient(app) as client:
        response = client.post("/search/", data={"search": "button"})
        assert response.status_code == 200
        assert "/catalog/buttons" in response.text


def test_repeated_search_gives_the_same_html() -> None:
    # The search index keeps the elements, so every search renders the same ones.
    with TestClient(app) as client:
        first, second = (
            client.post("/search/", data={"search": "button"}).text for _ in range(2)
        )
        assert "<mark>Buttons</mark>" in first
        assert first == second


def test_search_without_any_word_finds_nothing() -> None:
    with TestClient(app) as client:
        for query in ("the", "?", "the of ..."):
            response = client.post("/search/", data={"search": query})
            assert response.status_code == 200, query
            assert "No results found" in response.text


def test_search_uses_only_the_start_of_a_long_query() -> None:
    with TestClient(app) as client:
        response = client.post("/search/", data={"search": "button " * 10_000})
        assert response.status_code == 200
        title = response.text.split("</h1>")[0]
        assert len(title) < config.SEARCH_MAX_LENGTH + 200


def test_search_accepts_invalid_requests() -> None:
    with TestClient(app) as client:
        headers = {"HX-Current-Url": "http://["}
        response = client.post("/search/", data={"search": "button"}, headers=headers)
        assert response.status_code == 200
        assert response.headers["hx-replace-url"] == "/?search=button"

        files = {"search": ("file.txt", b"button")}
        response = client.post("/search/", files=files, follow_redirects=False)
        assert response.status_code == 303


def test_htmx_is_hosted_by_the_site() -> None:
    with TestClient(app) as client:
        for path in ("/", "/docs/", "/examples/edit-row", "/missing"):
            response = client.get(path)
            assert (
                f'<script src="/static/{config.HTMX_FILE}"></script>' in response.text
            )
            assert 'src="https://unpkg.com' not in response.text
            assert "unpkg" not in response.headers["content-security-policy"]

        response = client.get(f"/static/{config.HTMX_FILE}")
        assert response.status_code == 200
        assert "javascript" in response.headers["content-type"]
        # The same file as in the npm package htmx.org 2.0.11.
        assert hashlib.sha256(response.content).hexdigest() == (
            "d6fdc75f204e6bdefa99b69bf1e6d4ac69b8a364f77929f45c13476b4000f717"
        )
        assert Path("static/htmx/LICENSE").exists()


def test_site_starts_without_the_search_index() -> None:
    with (
        patch("web.server.build_index", side_effect=RuntimeError("broken")),
        TestClient(app) as client,
    ):
        assert client.get("/").status_code == 200
        response = client.post("/search/", data={"search": "button"})
        assert response.status_code == 200
        assert "No results found" in response.text


def test_endpoints_keep_their_cache_times() -> None:
    with TestClient(app) as client:
        for path, seconds in (
            ("/", 300),
            ("/docs/", 3600),
            ("/llms.txt", 3600),
            ("/llms-full.txt", 3600),
            ("/examples/edit-row.md", 3600),
            ("/sitemap.xml", 86400),
        ):
            cache_control = client.get(path).headers["cache-control"]
            assert cache_control == f"public, max-age={seconds}", path


def test_cdn_can_store_the_styles() -> None:
    with TestClient(app) as client:
        for link in get_style_links(client.get("/").text):
            response = client.get(link)
            assert response.status_code == 200
            assert response.headers["content-type"].startswith("text/css")
            assert (
                response.headers["cache-control"]
                == "public, max-age=31536000, immutable"
            )

            # A page from another version, which gets the current styles.
            old = re.sub(r"-[0-9a-f]{16}\.css", f"-{'0' * 16}.css", link)
            response = client.get(old)
            assert response.status_code == 200
            assert response.headers["cache-control"] == "no-store"


def test_cdn_cannot_store_styles_with_a_cookie_or_that_can_change() -> None:
    immutable = "private, max-age=31536000, immutable"

    def styles(request: Request) -> Response:
        name = request.path_params["name"]
        cache_control = "private, max-age=60" if name == "changing" else immutable
        response = Response("a {}", headers={"Cache-Control": cache_control})
        if name == "cookie":
            response.set_cookie("visitor", "1")
        return response

    app = Starlette(
        routes=[Route("/_ludic/styles/{name}", styles), Route("/{name}", styles)],
        middleware=[Middleware(PerformanceMiddleware)],
    )
    client = TestClient(app)
    for path, expected in (
        ("/_ludic/styles/exact", immutable.replace("private", "public")),
        ("/_ludic/styles/cookie", "no-store"),
        ("/_ludic/styles/changing", "private, max-age=60"),
        ("/other", immutable),
    ):
        assert client.get(path).headers["cache-control"] == expected, path


def test_only_successful_responses_are_cached() -> None:
    with TestClient(app, follow_redirects=False) as client:
        static_file = f"/static/{config.HTMX_FILE}"
        response = client.get(static_file)
        assert response.status_code == 200
        assert response.headers["cache-control"] == "public, max-age=3600"

        etag = {"If-None-Match": response.headers["etag"]}
        response = client.get(static_file, headers=etag)
        assert response.status_code == 304
        assert response.headers["cache-control"] == "public, max-age=3600"

        response = client.get(static_file, headers={"Range": "bytes=0-9"})
        assert response.status_code == 206
        assert response.headers["cache-control"] == "public, max-age=3600"

        for path in (
            "/static/htmx/missing.js",
            "/docs/missing/",
            "/catalog/missing/",
            "/missing",
        ):
            response = client.get(path)
            assert response.status_code == 404, path
            assert response.headers["cache-control"] == "no-store", path

        response = client.post(static_file)
        assert response.status_code == 405
        assert response.headers["cache-control"] == "no-store"

        response = client.get("/docs")
        assert response.status_code == 307
        assert response.headers["cache-control"] == "no-store"

        response = client.post("/search/", data={"search": ""})
        assert response.status_code == 303
        assert response.headers["cache-control"] == "no-store"


def test_server_errors_are_not_cached() -> None:
    with (
        TestClient(app, raise_server_exceptions=False) as client,
        patch("web.server.Index.search", side_effect=RuntimeError),
    ):
        response = client.post("/search/", data={"search": "table"})

        assert response.status_code == 500
        assert "Server Error" in response.text
        assert response.headers["cache-control"] == "no-store"


def test_links_to_headings_of_the_documentation_work() -> None:
    with TestClient(app) as client:
        pages = {
            path: client.get(path).text
            for section in SECTIONS
            for page in section.pages
            if (path := app.url_path_for(f"{section.name}:{page.name}"))
        }
    for path, html in pages.items():
        for target, heading in re.findall(r'href="([^"#:]*)#([\w-]+)"', html):
            if (target or path) in pages:
                assert f'id="{heading}"' in pages[target or path], (path, heading)


def test_css_utilities_in_the_catalog_exist() -> None:
    styles = format_styles(from_loaded())
    for names, _ in UTILITIES:
        for name in names:
            assert f".{name} {{" in styles, name
