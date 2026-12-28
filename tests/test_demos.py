import re
import time
from unittest.mock import AsyncMock, patch

from httpx import Response
from ludic.web.routing import Mount
from starlette.testclient import TestClient

from web.database import DB
from web.endpoints import demos
from web.middlewares import CookieStorageMiddleware
from web.server import app


def remove_escape_sequences(string: str) -> str:
    return string.encode("utf-8").decode("unicode_escape").strip('"')


def get_db(response: Response) -> DB:
    data = response.cookies[CookieStorageMiddleware.COOKIE_STORAGE_KEY]
    return DB.from_json(remove_escape_sequences(data))


def test_bulk_update() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/bulk-update").status_code == 200
        response = client.get("/demos/bulk-update/people/")
        assert response.status_code == 200

        db = get_db(response)
        assert db.people["1"].active
        assert db.people["2"].active
        assert db.people["3"].active
        assert not db.people["4"].active

        activate_data = {"active:id:1": "on", "active:id:2": "on"}
        response = client.post("/demos/bulk-update/people/", data=activate_data)
        assert response.status_code == 200

        db = get_db(response)
        assert db.people["1"].active
        assert db.people["2"].active
        assert not db.people["3"].active
        assert not db.people["4"].active


def test_click_to_edit() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/click-to-edit/").status_code == 200
        assert client.get("/demos/click-to-edit/contacts/1").status_code == 200
        assert client.get("/demos/click-to-edit/contacts/1/form/").status_code == 200
        assert client.get("/demos/click-to-edit/contacts/123").status_code == 404

        response = client.get("/demos/click-to-edit/contacts/123/form/")
        assert response.status_code == 404

        db = get_db(response)
        assert db.contacts["1"].first_name == "John"

        edit_data = {
            "first_name": "Test",
            "last_name": "Doe",
            "email": "test@example.com",
        }
        response = client.put("/demos/click-to-edit/contacts/1", data=edit_data)
        assert response

        db = get_db(response)
        assert db.contacts["1"].first_name == "Test"


def test_click_to_load() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/click-to-load/").status_code == 200
        assert client.get("/demos/click-to-load/contacts/").status_code == 200
        assert client.get("/demos/click-to-load/contacts/?page=2").status_code == 200


def test_delete_row() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/delete-row/").status_code == 200
        assert client.get("/demos/delete-row/people/").status_code == 200
        # Without the header of htmx, the response would be 204.
        response = client.delete(
            "/demos/delete-row/people/1", headers={"HX-Request": "true"}
        )
        assert response.status_code == 200
        assert response.text == ""

        response = client.delete("/demos/delete-row/people/123")
        assert response.status_code == 404
        assert get_db(response).people.get("1") is None


def test_edit_row() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/edit-row/").status_code == 200
        assert client.get("/demos/edit-row/people/").status_code == 200
        assert client.get("/demos/edit-row/people/1").status_code == 200
        assert client.get("/demos/edit-row/people/1/form/").status_code == 200
        assert client.get("/demos/edit-row/people/123").status_code == 404

        response = client.get("/demos/edit-row/people/123/form/")
        assert response.status_code == 404
        assert get_db(response).people["1"].name == "Joe Smith"

        edit_data = {"name": "Test", "email": "test@example.com"}
        response = client.put("/demos/edit-row/people/1", data=edit_data)
        assert response.status_code == 200

        db = get_db(response)
        assert db.people["1"].name == "Test"
        assert db.people["1"].email == "test@example.com"


def test_lazy_loading() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/lazy-loading/").status_code == 200
        response = client.get("/demos/lazy-loading/load/0")
        assert response.status_code == 200
        assert b"Content Loaded" in response.content


def test_infinite_scroll() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/infinite-scroll/").status_code == 200
        assert client.get("/demos/infinite-scroll/contacts/").status_code == 200
        assert client.get("/demos/infinite-scroll/contacts/?page=2").status_code == 200


def test_cascading_selects() -> None:
    with TestClient(app) as client:
        assert client.get("/demos/cascading-selects/").status_code == 200
        assert client.get("/demos/cascading-selects/models/").status_code == 404
        response = client.get("/demos/cascading-selects/models/?manufacturer=audi")
        assert response.status_code == 200
        assert response.text.count('id="models"') == 1


def test_inline_validation() -> None:
    base = "/demos/inline-validation"
    invalid, taken = "Please enter a valid email", "That email is already taken"

    with TestClient(app) as client:
        index = client.get(f"{base}/")
        assert index.status_code == 200
        assert f'hx-post="{base}/contact/email/"' in index.text
        assert f'hx-post="{base}/contact/"' in index.text
        assert "form-error" not in index.text

        for url in (f"{base}/contact/email/", f"{base}/contact/"):
            for email, error in (("", invalid), ("a@b", invalid), ("a@b.c", taken)):
                response = client.post(url, data={"email": email, "first_name": "Joe"})
                assert response.status_code == 200
                assert 'aria-invalid="true"' in response.text
                assert error in response.text
        assert 'value="Joe"' in response.text

        escaped = client.post(f"{base}/contact/email/", data={"email": '"><script>'})
        assert 'value="&quot;&gt;&lt;script&gt;"' in escaped.text

        valid = client.post(f"{base}/contact/email/", data={"email": "test@test.com"})
        assert 'value="test@test.com"' in valid.text
        assert "form-error" not in valid.text

        signup = client.post(f"{base}/contact/", data={"email": "test@test.com"})
        assert "Thank you for signing up!" in signup.text


def test_inline_validation_is_fast_for_long_emails() -> None:
    # Without the length limit, the regular expression would take minutes.
    email = "a@" + "." * 200_000 + "@"
    with TestClient(app) as client:
        start = time.perf_counter()
        response = client.post(
            "/demos/inline-validation/contact/email/", data={"email": email}
        )
        assert time.perf_counter() - start < 5
        assert "Please enter a valid email" in response.text


def test_form_errors() -> None:
    url = "/demos/form-errors/"
    wrong = {"email": '"><script>', "amount": "50", "deliver_on": "tomorrow"}
    right = {"email": "ann@example.com", "amount": "2", "is_gift": "on"}

    with TestClient(app) as client:
        # The example contains the form itself, so it works without JavaScript.
        example = client.get("/examples/form-errors")
        assert f'method="post" action="{url}" hx-post="{url}"' in example.text
        assert 'class="form-error"' not in client.get(url).text

        for headers in ({}, {"HX-Request": "true"}):
            response = client.post(url, data=wrong, headers=headers)
            assert response.status_code == 200
            assert response.text.startswith("<!doctype html>")
            assert 'id="order"' in response.text
            for message in (
                "Enter an email address.",
                "Order 1 to 10 teapots.",
                "Enter a date.",
            ):
                assert message in response.text
            assert 'value="&quot;&gt;&lt;script&gt;"' in response.text
            assert 'value="50"' in response.text

        empty = client.post(url, data={"email": "", "amount": "", "deliver_on": ""})
        assert "Enter a whole number." in empty.text

        saved = client.post(url, data={**right, "deliver_on": ""})
        assert "Teapots: 2" in saved.text
        assert "delivery: as soon as possible" in saved.text
        assert "wrapped as a gift: yes" in saved.text


def test_progress_bar_stops_polling() -> None:
    with TestClient(app) as client:
        index = client.get("/demos/progress-bar/")
        assert "Start report" in index.text
        assert "hx-get" not in index.text

        response = client.post("/demos/progress-bar/start/")
        for completed in range(4):
            assert f"Processed {completed} of 4 batches" in response.text
            # Each response loads the next one just once.
            assert 'hx-trigger="load delay:1s"' in response.text
            found = re.search(r'hx-get="(/demos/progress-bar/job/\d+)"', response.text)
            assert found
            response = client.get(found[1])

        assert "Units sold: 26" in response.text
        assert "hx-get" not in response.text
        # Numbers out of range end the report as well.
        assert "hx-get" not in client.get("/demos/progress-bar/job/999").text


def test_progress_bar_is_not_shared() -> None:
    with TestClient(app) as first, TestClient(app) as second:
        first.post("/demos/progress-bar/start/")
        assert "Start report" in second.get("/demos/progress-bar/").text


def test_lazy_loading_waits_two_seconds_at_most() -> None:
    with (
        patch("web.endpoints.demos.lazy_loading.asyncio.sleep", AsyncMock()) as sleep,
        TestClient(app) as client,
    ):
        for seconds, expected in ((0, 0), (1, 1), (2, 2), (3, 2), (10**30, 2)):
            response = client.get(f"/demos/lazy-loading/load/{seconds}")
            assert response.status_code == 200
            sleep.assert_awaited_with(expected)


def test_invalid_page_is_a_bad_request() -> None:
    with TestClient(app) as client:
        for demo in ("click-to-load", "infinite-scroll"):
            for page in ("", "abc", "-1", "1.5", "²", "9" * 5000):
                response = client.get(f"/demos/{demo}/contacts/", params={"page": page})
                assert response.status_code == 400, (demo, page)


def test_bulk_update_ignores_rows_without_id() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/demos/bulk-update/people/", data={"active:_foo:1": "on"}
        )
        assert response.status_code == 200


def test_demos_do_not_show_tracebacks() -> None:
    for route in demos.router.routes:
        assert isinstance(route, Mount)
        assert not route.app.debug, route.name  # type: ignore[attr-defined]


def test_invalid_cookie_is_replaced() -> None:
    for cookie in ("nonsense", "[]", "1", "null", "[" * 10_000):
        headers = {"Cookie": f"{CookieStorageMiddleware.COOKIE_STORAGE_KEY}={cookie}"}
        with TestClient(app) as client:
            assert client.get("/", headers=headers).status_code == 200
            response = client.get("/demos/edit-row/", headers=headers)
            assert response.status_code == 200
            assert get_db(response).people["1"].name == "Joe Smith"


def test_only_demos_set_the_cookie_and_nobody_caches_them() -> None:
    with TestClient(app) as client:
        response = client.get("/demos/edit-row/")
        assert "set-cookie" in response.headers
        assert response.headers["cache-control"] == "no-store"

        for path in ("/", "/docs/", "/static/logo.png", "/llms.txt"):
            response = client.get(path)
            assert "set-cookie" not in response.headers, path
            assert "public" in response.headers["cache-control"], path


def test_too_large_data_is_not_stored() -> None:
    with TestClient(app) as client:
        data = {"name": "x" * 10_000, "email": "test@example.com"}
        response = client.put("/demos/edit-row/people/1", data=data)
        assert response.status_code == 200
        assert "set-cookie" not in response.headers


def test_visitors_do_not_share_data() -> None:
    with TestClient(app) as first, TestClient(app) as second:
        data = {"name": "Changed", "email": "test@example.com"}
        first.put("/demos/edit-row/people/1", data=data)
        assert "Changed" in first.get("/demos/edit-row/").text
        assert "Changed" not in second.get("/demos/edit-row/").text
