"""The pages inside of the frames with live examples."""

from ludic.web import LudicApp, Request
from ludic.web.exceptions import NotFoundError
from starlette.responses import Response

from web import config
from web.endpoints.demos import books
from web.plain_elements import EXAMPLES, LIGHT, THEMES, FramedPage, get_styles

app = LudicApp()


@app.get("/frames/styles.css", name="frame_styles")
def frame_styles(theme: str | None = None) -> Response:
    return Response(
        get_styles(THEMES.get(theme or "", LIGHT)),
        media_type="text/css",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@app.get("/frames/books", name="books_frame")
def books_frame(request: Request) -> FramedPage:
    return FramedPage(
        *books.get_content(request.url_path_for("books:add_book")),
        request=request,
        title="Books",
        htmx_path=request.url_path_for("static", path=config.HTMX_FILE),
    )


@app.get("/frames/{name}", name="frame")
def frame(request: Request, name: str) -> FramedPage:
    if name not in EXAMPLES:
        raise NotFoundError("Example not found")
    example, title, theme = EXAMPLES[name]
    return FramedPage(example(), request=request, title=title, theme=theme)
