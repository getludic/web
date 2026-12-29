"""The example of Server-Sent Events has to work, because people copy it."""

import asyncio
import re
import textwrap
from typing import Any

from ludic.html import div, pre
from starlette.testclient import TestClient

from web.server import app


def test_server_sent_events_example_works() -> None:
    with TestClient(app) as client:
        text = client.get("/docs/htmx.md").text
    section = text.split("## Server-Sent Events\n")[1]
    [code] = re.findall(r"^```python\n(.*?)^```$", section, re.DOTALL | re.MULTILINE)
    names: dict[str, Any] = {"__name__": "example"}
    exec(textwrap.dedent(code), names)  # noqa: S102

    with TestClient(names["app"]) as client:
        html = client.get("/").text
    assert 'sse-connect="/events"' in html
    assert 'sse-swap="message" hx-swap="innerHTML"' in html

    # The stream never ends, so the test client cannot read it.
    async def first_events() -> list[str]:
        events = names["count"]()
        return [await anext(events)]

    assert asyncio.run(first_events()) == [
        "event: message\ndata: <div>Count: 0</div>\n\n"
    ]
    response = asyncio.run(names["events"]())
    assert response.media_type == "text/event-stream"

    to_event = names["to_event"]
    assert to_event(pre("1\n2\r\n3\r4")) == (
        "event: message\ndata: <pre>1\ndata: 2\ndata: 3\ndata: 4</pre>\n\n"
    )
    # A text from a user stays in one event.
    event = to_event(div("Hello\n\nevent: admin\ndata: text\n\n"))
    assert re.findall("^event: .*$", event, re.MULTILINE) == ["event: message"]
    assert event.count("\n\n") == 1
