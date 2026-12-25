from ludic.catalog.headers import H1, H2
from ludic.catalog.lists import Item, List
from ludic.catalog.loaders import LazyLoader
from ludic.catalog.messages import MessageWarning, Title
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.web import Request

from web import config
from web.pages import Page


async def progress_bar(request: Request) -> Page:
    examples_url = f"{config.GITHUB_REPO_URL}/blob/main/examples"
    return Page(
        H1("Progress Bar"),
        Paragraph(
            "This example shows how to start a job on the server and display its "
            "progress until it finishes. The job is a small sales report."
        ),
        List(
            Item(Link("Full Code at GitHub", to=f"{examples_url}/progress_bar.py")),
            Item(
                Link(
                    "Source at htmx.org",
                    to="https://htmx.org/examples/progress-bar/",
                )
            ),
            Item(
                "Contributed by h-gunasekara in ",
                Link("pull request 195", to=f"{config.GITHUB_REPO_URL}/pull/195"),
            ),
        ),
        H2("Demo"),
        LazyLoader(load_url=request.url_for("progress_bar:index").path),
        H2("Implementation"),
        Paragraph(
            t"The {Code('Report')} class does the work and counts the finished "
            t"batches. Waiting for a second stands for loading a page of sales:"
        ),
        CodeBlock(
            """
            from asyncio import sleep
            from dataclasses import dataclass

            BATCHES = ((5, 3), (2, 4), (3, 1), (6, 2))

            @dataclass
            class Report:
                completed: int = 0
                units: int = 0

                async def run(self) -> None:
                    for quantities in BATCHES:
                        await sleep(1)
                        self.units += sum(quantities)
                        self.completed += 1

            report: Report | None = None
            """,
            language="python",
        ),
        Paragraph(
            t"The {Code('panel')} function renders the current state. While the "
            t"report runs, the panel asks for its new version, which replaces it. The "
            t"version for a finished report has no {Code('hx_trigger')}, so the "
            t"requests stop:"
        ),
        CodeBlock(
            """
            from ludic.catalog.buttons import ButtonPrimary
            from ludic.html import div, p, progress

            def panel() -> div:
                if report is not None and report.completed < len(BATCHES):
                    return div(
                        p(
                            t"Processed {report.completed} of {len(BATCHES)} batches",
                            role="status",
                        ),
                        progress(
                            value=report.completed,
                            max=len(BATCHES),
                            aria_label="Sales batches",
                        ),
                        hx_get="/job",
                        hx_trigger="load delay:600ms",
                        hx_swap="outerHTML",
                    )

                return div(
                    p(
                        t"Units sold: {report.units}" if report else "Ready",
                        role="status",
                    ),
                    ButtonPrimary(
                        "Run again" if report else "Start report", hx_post="/start"
                    ),
                    hx_target="this",
                    hx_swap="outerHTML",
                )
            """,
            language="python",
        ),
        Paragraph(
            t"With {Code('load delay:600ms')}, every response sends the next request "
            t"just once, so the browser stops asking when the server fails. With "
            t"{Code('every 600ms')}, which the full code uses, it would keep asking "
            t"a failing server until the user leaves the page."
        ),
        Paragraph(
            t"The report starts with a {Code('POST')} request and runs in a {
                Link(
                    'background task',
                    to='https://www.starlette.io/background/',
                )
            } after the response is sent. Reading the progress is a {Code('GET')} "
            t"request which changes nothing:"
        ),
        CodeBlock(
            """
            from ludic.web import LudicApp, LudicResponse
            from starlette.background import BackgroundTask

            app = LudicApp()

            @app.get("/")
            async def index() -> div:
                return panel()

            @app.post("/start")
            async def start() -> LudicResponse:
                global report
                if report is not None and report.completed < len(BATCHES):
                    return LudicResponse(panel())  # it already runs
                report = Report()
                return LudicResponse(panel(), background=BackgroundTask(report.run))

            @app.get("/job")
            async def status() -> div:
                return panel()
            """,
            language="python",
        ),
        MessageWarning(
            Title("One report for everyone"),
            t"The variable {Code('report')} is shared by all visitors and exists only "
            t"in one process. In a real app, store each job in a database under its "
            t"own ID and check who may read it. The demo on this page only simulates "
            t"the report: it keeps the number of finished batches in the URL, so "
            t"every visitor has their own.",
        ),
        request=request,
        active_item="progress_bar",
        title="Ludic - Progress Bar",
    )
