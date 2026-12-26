import hashlib
import re
from pathlib import Path
from unittest.mock import patch

from starlette.testclient import TestClient

from web import config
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
    "/examples/",
    "/examples/bulk-update/",
    "/examples/click-to-edit/",
    "/examples/click-to-load/",
    "/examples/delete-row/",
    "/examples/edit-row/",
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
        assert "```python\nfrom typing import Annotated\n" in text
        assert "## Demo" not in text
        assert "<" not in text.split("```")[0]

        full = client.get("/llms-full.txt").text
        assert "# Click To Edit\n" in full
        assert "# Getting Started\n" in full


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


def test_pages_have_light_and_dark_styles() -> None:
    with TestClient(app) as client:
        html = client.get("/docs/").text
        assert html.count("<style") == 3  # fonts, light theme, dark theme
        assert 'media="(prefers-color-scheme: dark)" id="ludic-dark-styles"' in html
        assert "html { color-scheme: light; }" in html
        assert "html { color-scheme: dark; }" in html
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


def test_search_without_any_word_finds_nothing() -> None:
    with TestClient(app) as client:
        for query in ("the", "?", " ", "the of ..."):
            response = client.post("/search/", data={"search": query})
            assert response.status_code == 200, query
            assert "No results found" in response.text


def test_search_uses_only_the_start_of_a_long_query() -> None:
    with TestClient(app) as client:
        response = client.post("/search/", data={"search": "button " * 10_000})
        assert response.status_code == 200
        title = response.text.split("</h2>")[0]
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
