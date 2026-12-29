"""The code on the pages has to work, because people copy it."""

import ast
import importlib
import re
import textwrap
from html import unescape
from typing import Any

import pytest
from fastapi import Depends, FastAPI
from ludic.checks import CodeWarning
from ludic.contrib.fastapi import LudicRoute
from ludic.html import p
from ludic.types import JavaScript
from ludic.web import LudicApp
from starlette.testclient import TestClient

from web.endpoints.demos.books import INDEX_CODE
from web.navigation import SECTIONS, markdown_path
from web.plain_elements import EXAMPLES
from web.server import app

PAGES = [
    markdown_path(
        app.url_path_for(f"{section.name}:{page.name}"),
    )
    for section in SECTIONS
    for page in section.pages
]


def code_blocks(client: TestClient, path: str) -> list[str]:
    text = client.get(path).text
    found = re.findall(r"^( *)```python\n(.*?)^ *```$", text, re.DOTALL | re.MULTILINE)
    return [textwrap.dedent(code) for _, code in found]


def check_code(code: str, source: str) -> None:
    """Parse the code and check that what it imports from Ludic exists."""
    for node in ast.walk(ast.parse(code, source)):
        module = getattr(node, "module", None) or ""
        if not isinstance(node, ast.ImportFrom) or module.split(".")[0] != "ludic":
            continue
        if module.startswith("ludic.contrib.django"):
            continue  # Django is not installed here.
        for name in node.names:
            assert hasattr(importlib.import_module(module), name.name), source


def test_code_blocks_are_valid_python() -> None:
    with TestClient(app) as client:
        for path in PAGES:
            for number, code in enumerate(code_blocks(client, path)):
                check_code(code, f"{path} block {number}")


def test_forms_page_works() -> None:
    names: dict[str, Any] = {"__name__": "shop"}
    with TestClient(app) as client:
        for number, code in enumerate(code_blocks(client, "/docs/forms.md")):
            exec(compile(code, f"block {number}", "exec"), names)  # noqa: S102

    shop = TestClient(names["app"])
    assert 'name="deliver_on"' in shop.get("/orders/new").text

    wrong = {"email": "ann", "amount": "x", "deliver_on": ""}
    response = shop.post("/orders", data=wrong)
    assert response.text.count('class="form-error"') == 2
    assert 'value="ann"' in response.text
    right = {"email": "ann@example.com", "amount": "2", "deliver_on": ""}
    assert "Ordered: 2" in shop.post("/orders", data=right).text
    assert "We have your order." in shop.get("/orders/thanks").text

    names["app"].post("/redirected")(
        lambda: names["RedirectResponse"](
            names["app"].url_path_for(names["thanks"]), status_code=303
        )
    )
    assert "We have your order." in shop.post("/redirected").text

    used = {"email": "ann@example.com", "password": "secret"}
    assert "This email is already used." in shop.post("/signup", data=used).text
    new = {"email": "bob@example.com", "password": "secret"}
    assert "Welcome!" in shop.post("/signup", data=new).text

    assert 'name="phone"' in shop.get("/people/1/edit").text
    response = shop.post("/people/1", data={"name": " ", "phone": ""})
    assert "Fill in this field." in response.text
    assert "Saved." in shop.post("/people/1", data={"name": "Eve", "phone": ""}).text
    assert names["PEOPLE"][1] == names["Person"]("Eve", None)

    response = shop.post("/addresses", data={"city": "Brno", "country_id": "9"})
    assert response.text.count("Choose a country.") == 1
    response = shop.post("/addresses", data={"city": "", "country_id": "2"})
    assert '<option value="2" selected="selected">Slovakia' in response.text
    response = shop.post("/addresses", data={"city": "Brno", "country_id": "1"})
    assert "Saved: Brno" in response.text

    assert 'enctype="multipart/form-data"' in shop.get("/photos/new").text
    response = shop.post(
        "/photos", data={"sizes": ["38", "40"]}, files={"photo": ("a.png", b"12345")}
    )
    assert "[38, 40], 5 bytes" in response.text

    assert "has_garden" in str(names["create_fields"](spec=names["SurveyAttrs"]))
    assert "Red" in str(names["create_fields"](spec=names["ShirtAttrs"]))
    form = names["newsletter_form"]("ann", {"email": "Enter an email address."})
    assert "Enter an email address." in form.to_html()


def run_example(code: str, names: dict[str, Any]) -> list[str]:
    """Run the code and return the HTML of the elements that stand alone in it."""
    results = []
    for node in ast.parse(code).body:
        if isinstance(node, ast.Expr):
            source = compile(ast.Expression(node.value), "example", "eval")
            results.append(eval(source, names).to_html())  # noqa: S307
        else:
            source = compile(ast.Module([node], []), "example", "exec")
            exec(source, names)  # noqa: S102
    return results


def test_security_page_works() -> None:
    names: dict[str, Any] = {"__name__": "security", "app": LudicApp()}
    exec("from ludic.html import *", names)  # noqa: S102
    names |= {"id": 1, "color": "red", "image": "/a.png", "url": "/profile"}
    names |= {"scheme": "https", "host": "example.com", "question": "Delete it?"}

    with TestClient(app) as client:
        text = client.get("/docs/security.md").text
        # Django is not installed here.
        examples = [
            code
            for code in code_blocks(client, "/docs/security.md")
            if "ludic.contrib.django" not in code
        ]

    # The page shows the result of the first example.
    [result] = re.findall(r"^```html\n(.*?)^```$", text, re.DOTALL | re.MULTILINE)[:1]
    assert "\n".join(run_example(examples[0], names)) == result.strip()

    for code in examples[1:]:
        run_example(code, names)

    script = TestClient(names["app"]).get("/greet.js")
    assert script.text == 'greet("O\\u0027Hara")'
    assert script.headers["content-type"].startswith("text/javascript")

    # A value of a user cannot run.
    names |= {"name": "</script>');alert(1)//", "url": "javascript:alert(1)"}
    with pytest.warns(CodeWarning, match="would run a script"):
        link = run_example('a("Profile", href=url)', names)
    assert link == ['<a href="unsafe:javascript:alert(1)">Profile</a>']
    [code] = run_example('script(t"greet({name})")', names)
    assert code.count("</script>") == 1


def test_code_warnings_are_reported() -> None:
    names: dict[str, Any] = {"JavaScript": JavaScript}
    exec("import json\nfrom ludic.html import *", names)  # noqa: S102
    names |= {"data": {"id": 1}, "is_open": False, "name": "Ann"}
    with TestClient(app) as client:
        [block] = [
            code
            for code in code_blocks(client, "/docs/checks.md")
            if "json.dumps" in code
        ]
    parts = re.split(r"^# (Wrong|Right).*$", block, flags=re.MULTILINE)[1:]
    pairs = list(zip(parts[::2], parts[1::2], strict=True))
    assert len(pairs) == 10
    for kind, code in pairs:
        if kind == "Wrong":
            with pytest.warns(CodeWarning):
                run_example(code, names)
        else:
            run_example(code, names)


def test_fastapi_forms_work() -> None:
    api = FastAPI()
    api.router.route_class = LudicRoute
    names: dict[str, Any] = {"__name__": "api", "app": api}
    with TestClient(app) as client:
        blocks = [
            code
            for code in code_blocks(client, "/docs/integrations.md")
            if "Parser[ContactAttrs]" in code and "django" not in code
        ]
    assert len(blocks) == 2
    for code in blocks:
        exec(code, names)  # noqa: S102

    def show(contact: Any = Depends(names["get_contact"])) -> p:
        return p(contact["name"])

    api.post("/dependency")(show)
    contacts = TestClient(api, follow_redirects=False)
    right = {"name": "Ann", "age": "30"}
    assert contacts.post("/contacts", data=right).status_code == 303
    assert contacts.post("/dependency", data=right).text == "<p>Ann</p>"
    wrong = contacts.post("/contacts", data={"name": "Ann", "age": "x"})
    assert "Enter a whole number." in wrong.text


def test_plain_elements_have_live_examples() -> None:
    with TestClient(app) as client:
        page = client.get("/catalog/plain-elements")
        assert page.headers["x-frame-options"] == "DENY"
        frames = re.findall(r'<iframe src="([^"]+)"', page.text)
        assert len(frames) == len(EXAMPLES)

        for path in frames:
            frame = client.get(path)
            assert frame.status_code == 200
            assert frame.headers["x-frame-options"] == "SAMEORIGIN"
            assert " class=" not in frame.text.split("<body>")[1]
            for url in re.findall(r'<link rel="stylesheet" href="([^"]+)"', frame.text):
                css = client.get(unescape(url)).text
                assert ":where(table)" in css
                # Nothing of the styles of this site
                assert "docs-layout" not in css
                assert "Nunito" not in css
        assert "#6d28d9" in client.get("/frames/styles.css?theme=brand").text
        assert client.get("/frames/unknown").status_code == 404


def test_homepage_shows_an_app_with_its_page() -> None:
    with TestClient(app) as client:
        home = client.get("/")
        [src] = re.findall(r'<iframe src="([^"]+)"', home.text)
        frame = client.get(src)
        assert frame.headers["x-frame-options"] == "SAMEORIGIN"
        assert "<td>Dracula</td>" in frame.text
        # The policy of the site allows scripts only from the site.
        assert 'src="/static/htmx/' in frame.text
        assert "unpkg.com" not in frame.text

        [url] = re.findall(r'hx-post="([^"]+)"', frame.text)
        # The CDN passes on POST only to some paths.
        assert url.startswith("/demos/")
        row = client.post(url, data={"title": "<Ulysses>", "year": "1922"})
        assert row.text == "<tr><td>&lt;Ulysses&gt;</td><td>1922</td></tr>"
        assert client.post(url, data={"title": "Emma", "year": "x"}).status_code == 400

        # Nothing is stored.
        assert client.get(src).text == frame.text
        assert 'hx_post="/books"' in INDEX_CODE
