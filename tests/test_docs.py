"""The code on the pages has to work, because people copy it."""

import ast
import importlib
import re
import textwrap
from typing import Any

from starlette.testclient import TestClient

from web.navigation import SECTIONS, markdown_path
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
