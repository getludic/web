import asyncio

from ludic.catalog.headers import H3
from ludic.catalog.layouts import Box, Frame
from ludic.catalog.loaders import LazyLoader
from ludic.web import LudicApp, Request

app = LudicApp()

# Nobody can make the server wait longer, whatever the URL says.
MAX_SECONDS = 2


@app.get("/")
async def index(request: Request) -> LazyLoader:
    return LazyLoader(load_url=request.url_for(load_content, seconds=MAX_SECONDS).path)


@app.get("/load/{seconds:int}")
async def load_content(seconds: int) -> Box:
    await asyncio.sleep(min(seconds, MAX_SECONDS))
    return Box(
        Frame(
            H3("Content Loaded", anchor=False),
        )
    )
