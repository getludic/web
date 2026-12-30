from ludic.catalog.headers import H1, H2
from ludic.catalog.lists import Item, List
from ludic.catalog.loaders import LazyLoader
from ludic.catalog.typography import Code, CodeBlock, Link, Paragraph
from ludic.web import Request

from web import config
from web.pages import Page


async def infinite_scroll(request: Request) -> Page:
    return Page(
        H1("Infinite Scroll"),
        Paragraph(
            t"The infinite scroll pattern provides a way to load content dynamically "
            t"on user scrolling action. This example is almost identical to the "
            t"{
                Link('Click To Load', to=request.url_for('examples:click_to_load').path)
            }. "
        ),
        List(
            Item(
                Link(
                    "Full Code at GitHub",
                    to=f"{config.GITHUB_REPO_URL}/blob/main/examples/infinite_scroll.py",
                )
            ),
            Item(
                Link(
                    "Source at htmx.org",
                    to="https://htmx.org/examples/infinite-scroll/",
                )
            ),
        ),
        H2("Implementation"),
        Paragraph(
            t"Check the {
                Link('Click To Load', to=request.url_for('examples:click_to_load').path)
            } example. "
            t"The only difference is the {Code('render()')} implementation with the "
            t"introduction of the {Code('hx_trigger')} and {Code('hx_swap')} "
            t"attributes. In the Click To Load example, we used the "
            t"{Code('LoadMoreButton')} to trigger the load action. Here is the "
            t"updated {Code('render()')} method:"
        ),
        CodeBlock(
            """
            from typing import override

            from ludic.catalog.tables import TableRow
            from ludic.components import Blank
            from ludic.web import Endpoint, LudicApp

            from your_app.attrs import ContactsSliceAttrs

            app = LudicApp()

            @app.endpoint("/contacts/")
            class ContactsSlice(Endpoint[ContactsSliceAttrs]):
                ...

                @override
                def render(self) -> Blank[TableRow]:
                    *init, last = (
                        (contact["id"], contact["name"], contact["email"])
                        for contact in self.attrs["contacts"]
                    )
                    return Blank(
                        (TableRow(*rows) for rows in init),
                        TableRow(
                            *last,
                            hx_get=(
                                f"{self.url_for(ContactsSlice).path}"
                                f"?page={self.attrs['page'] + 1}"
                            ),
                            hx_trigger="revealed",
                            hx_swap="afterend",
                        ),
                    )
            """,
            language="python",
        ),
        H2("Demo"),
        LazyLoader(load_url=request.url_for("infinite_scroll:index").path),
        request=request,
        active_item="infinite_scroll",
    )
