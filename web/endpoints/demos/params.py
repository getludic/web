from ludic.web.datastructures import QueryParams
from ludic.web.exceptions import BadRequestError


def get_page(params: QueryParams) -> int:
    """Read the number of the page, which anybody can change in the URL."""
    page = params.get("page", "1")
    if not (page.isascii() and page.isdigit() and len(page) <= 6):
        raise BadRequestError("Invalid page number")
    return int(page)
