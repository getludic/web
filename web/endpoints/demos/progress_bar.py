"""A progress bar of a simulated sales report.

Based on the example contributed by h-gunasekara:
https://github.com/getludic/ludic/pull/195

The original example keeps one report in the memory of the process. This site
is public and runs in several processes that stop between requests, so here the
number of finished batches is a part of the URL. Visitors cannot affect each
other and nothing runs in the background.

Each response loads the next one just once. The original polls "every 600ms",
which goes on when the server stops responding.
"""

from ludic.catalog.buttons import ButtonPrimary
from ludic.catalog.layouts import Box, Cluster
from ludic.html import div, p, progress
from ludic.web import LudicApp, Request

app = LudicApp()

BATCHES = ((5, 3), (2, 4), (3, 1), (6, 2))


def running_report(request: Request, completed: int) -> div:
    return div(
        p(t"Processed {completed} of {len(BATCHES)} batches", role="status"),
        progress(
            value=completed,
            max=len(BATCHES),
            aria_label="Sales batches",
            style={
                "inline-size": "100%",
                "accent-color": "currentcolor",  # type: ignore[typeddict-unknown-key]
            },
        ),
        hx_get=request.url_for(status, completed=completed + 1).path,
        hx_trigger="load delay:1s",
        hx_swap="outerHTML",
    )


@app.get("/")
async def index(request: Request) -> Box:
    return Box(
        div(
            p("Ready", role="status"),
            Cluster(ButtonPrimary("Start report", hx_post=request.url_for(start).path)),
            hx_target="this",
            hx_swap="outerHTML",
            classes=["stack"],
        )
    )


@app.post("/start/")
async def start(request: Request) -> div:
    return running_report(request, completed=0)


@app.get("/job/{completed:int}")
async def status(request: Request, completed: int) -> div:
    if completed < len(BATCHES):
        return running_report(request, completed)

    # This fragment requests nothing, so the polling stops here.
    return div(
        p(t"Units sold: {sum(map(sum, BATCHES))}", role="status"),
        Cluster(ButtonPrimary("Run again", hx_post=request.url_for(start).path)),
        hx_target="this",
        hx_swap="outerHTML",
        classes=["stack"],
    )
