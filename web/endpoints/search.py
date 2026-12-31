from ludic.catalog.layouts import Stack
from ludic.elements import Blank
from ludic.html import p
from ludic.types import HXHeaders
from ludic.web import LudicApp, Request
from ludic.web.datastructures import FormData, Headers
from starlette.datastructures import URL
from starlette.responses import RedirectResponse

from web import config
from web.components import SEARCH_STATUS_ID, get_search_results

app = LudicApp(debug=config.DEBUG)


def get_current_url(headers: Headers) -> URL:
    """Get the page the visitor searches from, or the homepage if it is invalid."""
    url = URL(headers.get("HX-Current-Url", "/").split("#")[0])
    try:
        url.components  # noqa: B018  # parses the URL
    except ValueError:
        return URL("/")
    return url


@app.post("/search/")
def search_docs(
    form: FormData, headers: Headers, request: Request
) -> tuple[Blank[Stack | p], HXHeaders] | RedirectResponse:
    current_url = get_current_url(headers)
    query = form.get("search")
    query = query.strip()[: config.SEARCH_MAX_LENGTH] if isinstance(query, str) else ""

    results = get_search_results(request, query)
    if results is None:
        # The page without the query, which then replaces the results.
        url = current_url.remove_query_params("search")
        return RedirectResponse(url=url, status_code=303)

    return (
        Blank(
            Stack(results, id="main-content"),
            p(results.summary, id=SEARCH_STATUS_ID),
        ),
        {"HX-Replace-Url": str(current_url.replace_query_params(search=query))},
    )
