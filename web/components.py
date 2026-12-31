from typing import TYPE_CHECKING, cast, override

from ludic import Component
from ludic.attrs import Attrs, GlobalAttrs
from ludic.catalog.forms import InputField
from ludic.catalog.headers import H1
from ludic.catalog.layouts import Cluster
from ludic.catalog.navigation import NavBar, Navigation, NavItem
from ludic.catalog.pages import ColorSchemeToggle
from ludic.components import Block
from ludic.html import (
    a,
    b,
    blockquote,
    details,
    div,
    footer,
    form,
    h2,
    img,
    li,
    mark,
    nav,
    p,
    style,
    summary,
    ul,
)
from ludic.styles.types import CSSProperties
from ludic.types import NoChildren, Safe
from ludic.web import Request

from . import config
from .navigation import SECTIONS, get_page
from .themes import field_color

if TYPE_CHECKING:
    from .search import Index

SEARCH_STATUS_ID = "search-status"

# The types of Ludic do not know the second property, without which the third one
# does nothing.
THREE_LINES = cast(
    CSSProperties,
    {
        "display": "-webkit-box",
        "-webkit-box-orient": "vertical",
        "-webkit-line-clamp": "3",
        "overflow": "hidden",
    },
)

GITHUB_ICON = Safe(
    '<svg viewBox="0 0 16 16" width="20" height="20" fill="currentColor" '
    'aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 '
    "7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09"
    "-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 "
    "1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59"
    ".82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 "
    "0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27"
    ".82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 "
    '2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
)

BLUESKY_ICON = Safe(
    '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" '
    'aria-hidden="true"><path d="M12 10.8c-1.087-2.114-4.046-6.053-6.798-7.995C2.566'
    " .944 1.561 1.266.902 1.565.139 1.908 0 3.08 0 3.768c0 .69.378 5.65.624 6.479"
    ".815 2.736 3.713 3.66 6.383 3.364.136-.02.275-.039.415-.056-.138.022-.276.04"
    "-.415.056-3.912.58-7.387 2.005-2.83 7.078 5.013 5.19 6.87-1.113 7.823-4.308"
    ".953 3.195 2.05 9.271 7.733 4.308 4.267-4.308 1.172-6.498-2.74-7.078a8.741 "
    "8.741 0 0 1-.415-.056c.14.017.279.036.415.056 2.67.297 5.568-.628 6.383-3.364"
    ".246-.828.624-5.79.624-6.478 0-.69-.139-1.861-.902-2.206-.659-.298-1.664-.62"
    '-4.3 1.24C16.046 4.748 13.087 8.687 12 10.8z"/></svg>'
)


class BadgeAttrs(Attrs):
    url: str
    img_url: str
    title: str


class Badge(Component[NoChildren, BadgeAttrs]):
    @override
    def render(self) -> a:
        return a(
            img(src=self.attrs["img_url"], alt=self.attrs["title"]),
            href=self.attrs["url"],
            title=self.attrs["title"],
        )


class LogoAttrs(Attrs):
    home_url: str
    logo_url: str


class Logo(Component[NoChildren, LogoAttrs]):
    """The Ludic logo, with its colors inverted in the dark theme."""

    classes = ["logo"]
    styles = style.use(
        lambda theme: {
            "a.logo": {
                "display": "inline-flex",
                "line-height": 0,
            },
            "a.logo img": {
                "width": "auto",
                "height": "2.1rem",
                # The image has an empty margin around the tree.
                "margin-inline-start": "-0.55rem",
                "filter": (
                    "invert(1) hue-rotate(180deg) brightness(1.15)"
                    if theme.color_scheme == "dark"
                    else "none"
                ),
            },
        }
    )

    @override
    def render(self) -> a:
        return a(
            img(src=self.attrs["logo_url"], alt="Ludic", width=240, height=66),
            href=self.attrs["home_url"],
            aria_label="Ludic home",
        )


class IconLinkAttrs(GlobalAttrs):
    to: str
    label: str


class GitHubLink(Component[NoChildren, IconLinkAttrs]):
    classes = ["icon-link"]
    styles = style.use(
        lambda theme: {
            "a.icon-link": {
                "display": "inline-flex",
                "padding": theme.sizes.xxxs,
                "border-radius": theme.rounding.normal,
                "color": theme.colors.dark,
            },
            "a.icon-link:hover": {
                "background-color": theme.colors.light,
                "text-decoration": "none",
            },
        }
    )

    @override
    def render(self) -> a:
        return a(
            GITHUB_ICON,
            href=self.attrs["to"],
            aria_label=self.attrs["label"],
            title=self.attrs["label"],
        )


class BlueskyLink(Component[NoChildren, IconLinkAttrs]):
    """An icon link styled like ``GitHubLink``."""

    classes = ["icon-link"]

    @override
    def render(self) -> a:
        return a(
            BLUESKY_ICON,
            href=self.attrs["to"],
            rel="me",
            aria_label=self.attrs["label"],
            title=self.attrs["label"],
        )


class SearchBarAttrs(Attrs):
    request: Request


class SearchBar(Component[NoChildren, SearchBarAttrs]):
    """The search field, which works also without JavaScript.

    The browser then opens the same page with ``?search=``, which shows the results
    too, see ``get_search_results``.
    """

    classes = ["search-bar"]
    styles = style.use(
        lambda theme: {
            ".search-bar input[type=search]": {
                "inline-size": "16rem",
                "max-inline-size": "100%",
                "height": "2.4rem",
                "padding-inline": theme.sizes.s,
                "border": f"{theme.borders.thin} solid {theme.colors.light.darken(1)}",
                "border-radius": theme.rounding.normal,
                "background-color": theme.colors.light,
                "color": theme.colors.dark,
                "font-size": theme.fonts.size * 0.9,
            },
            ".search-bar input[type=search]::placeholder": {
                "color": theme.colors.dark.lighten(1),
            },
            ".search-bar input[type=search]:focus": {
                "border-color": theme.colors.primary,
                "outline": f"{theme.borders.thin} solid {theme.colors.primary}",
            },
            # Only for screen readers, which read a new text in it.
            ".search-bar [role=status]": {
                "position": "absolute",
                "inline-size": "1px",
                "block-size": "1px",
                "margin": "0",
                "overflow": "hidden",
                "clip-path": "inset(50%)",
                "white-space": "nowrap",
            },
        }
    )

    @override
    def render(self) -> form:
        request = self.attrs["request"]
        return form(
            InputField(
                type="search",
                name="search",
                value=get_search_query(request),
                placeholder="Search the docs",
                aria_label="Search the docs",
                maxlength=config.SEARCH_MAX_LENGTH,
            ),
            p(id=SEARCH_STATUS_ID, role="status"),
            role="search",
            hx_post=request.url_for("search_docs").path,
            hx_trigger="submit, input changed delay:400ms from:find input",
            hx_target="#main-content",
            hx_select="#main-content > *",
            hx_select_oob=f"#{SEARCH_STATUS_ID}:innerHTML",
            hx_swap="innerHTML show:window:top",
            # An older answer must not replace a newer one.
            hx_sync="this:replace",
            # An empty query leads back to the page, see ``search_docs``.
            hx_replace_url="true",
        )


class SiteHeaderAttrs(Attrs):
    request: Request
    active_section: str | None


class SiteHeader(Component[NoChildren, SiteHeaderAttrs]):
    """The sticky bar at the top of every page."""

    classes = ["site-header"]
    styles = style.use(
        lambda theme: {
            ".site-header > .navbar-content": {
                "max-inline-size": "90rem",
                "margin-inline": "auto",
            },
            # The header is a part of the green hero on the homepage.
            "body:has(main.home) .site-header": {
                "background-color": field_color(theme),
                "border-color": "transparent",
            },
            "body:has(main.home) .site-header .search-bar input[type=search]": {
                "border-color": "transparent",
                "background-color": theme.colors.white,
            },
            "body:has(main.home) .site-header a:not(.logo):hover": {
                # Less white in the dark theme, so that the text stays readable.
                "background-color": (
                    "rgb(255 255 255 / 0.18)"
                    if theme.color_scheme == "dark"
                    else "rgb(255 255 255 / 0.25)"
                ),
            },
            ".site-header nav.site-nav ul": {
                "display": "flex",
                "gap": theme.sizes.xxs,
                "list-style": "none",
                "padding": "0",
            },
            ".site-header nav.site-nav a": {
                "display": "inline-block",
                "padding": f"{theme.sizes.xxxxs} {theme.sizes.xs}",
                "border-radius": theme.rounding.normal,
                "color": theme.colors.dark,
                "font-weight": "500",
            },
            ".site-header nav.site-nav a:hover": {
                "background-color": theme.colors.light,
                "text-decoration": "none",
            },
            ".site-header nav.site-nav a[aria-current=page]": {
                "color": theme.colors.primary.darken(1),
            },
            # Keeps the header on one row on tablets.
            "@media (max-width: 56rem)": {
                ".site-header .search-bar input[type=search]": {
                    "inline-size": "13rem",
                },
            },
            "@media (max-width: 40rem)": {
                "header.site-header": {
                    "position": "static",
                },
                ".site-header a.logo img": {
                    "height": "1.6rem",
                },
                ".site-header > .navbar-content": {
                    "padding-inline": theme.sizes.m,
                    "gap": theme.sizes.xs,
                },
                ".site-header nav.site-nav a": {
                    "padding-inline": theme.sizes.xxxs,
                },
                ".site-header .search-bar": {
                    "flex-grow": "1",
                    # The search field gives way to the icons, not the reverse.
                    "min-inline-size": "0",
                },
                ".site-header a.icon-link": {
                    "flex-shrink": "0",
                },
                ".site-header .search-bar input[type=search]": {
                    "inline-size": "100%",
                },
                ".site-header .header-actions": {
                    "flex-basis": "100%",
                    "flex-wrap": "nowrap",
                },
            },
        }
    )

    @override
    def render(self) -> NavBar:
        request = self.attrs["request"]
        active = self.attrs["active_section"]
        links = []
        for section in SECTIONS:
            title = section.short_title
            url = request.url_for(f"{section.name}:index").path
            if active == section.name:
                links.append(li(a(title, href=url, aria_current="page")))
            else:
                links.append(li(a(title, href=url)))
        return NavBar(
            Cluster(
                Logo(
                    home_url=request.url_for("index").path,
                    logo_url=request.url_for("static", path="logo.png").path,
                ),
                nav(ul(*links), classes=["site-nav"], aria_label="Main"),
                classes=["small"],
            ),
            Cluster(
                SearchBar(request=request),
                GitHubLink(to=config.GITHUB_REPO_URL, label="Ludic on GitHub"),
                BlueskyLink(to=config.BLUESKY_URL, label="Ludic on Bluesky"),
                ColorSchemeToggle(),
                classes=["small", "header-actions"],
            ),
        )


class Div(Block):
    classes = ["showcase"]
    styles = style.use(
        lambda theme: {
            ".showcase": {
                "color": theme.colors.primary.darken(1),
                "background-color": theme.colors.primary.lighten(1),
                "border-radius": theme.rounding.less,
                "padding-block": theme.sizes.xs,
                "text-align": "center",
            },
        }
    )


class MenuAttrs(Attrs):
    request: Request
    active_item: str | None


class Menu(Component[NoChildren, MenuAttrs]):
    """The navigation of the documentation, catalog and examples."""

    classes = ["docs-menu"]
    styles = style.use(
        lambda theme: {
            ".docs-menu li.section > a.btn": {
                "padding-inline": "0.6rem",
                "background": "none",
                "color": theme.colors.dark.darken(1),
                "font-weight": "700",
            },
            ".docs-menu li.subsection": {
                "padding-inline-start": "0",
            },
            ".docs-menu ul.stack.small > * + *": {
                "margin-block-start": "0.125rem",
            },
            ".docs-menu li.subsection a.btn": {
                "padding": "0.3rem 0.6rem",
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 0.925,
                "font-weight": "normal",
            },
            ".docs-menu li.subsection.active a.btn": {
                "color": theme.colors.primary.darken(1),
                "font-weight": "600",
            },
        }
    )

    @override
    def render(self) -> Navigation:
        request = self.attrs["request"]
        active = None
        if found := get_page(self.attrs["active_item"]):
            active = (found[0].name, found[1].name)

        items = []
        for section in SECTIONS:
            items.append(
                NavItem(
                    section.title,
                    to=request.url_for(f"{section.name}:index").path,
                    classes=["section"],
                )
            )
            for page in section.pages:
                items.append(
                    NavItem(
                        page.title,
                        to=request.url_for(f"{section.name}:{page.name}").path,
                        active=(section.name, page.name) == active,
                        classes=["subsection"],
                    )
                )

        return Navigation(*items, aria_label="Documentation")


class MobileMenu(Component[NoChildren, MenuAttrs]):
    """The documentation menu folded into a disclosure on narrow screens."""

    classes = ["mobile-menu"]
    styles = style.use(
        lambda theme: {
            "details.mobile-menu": {
                "border": f"{theme.borders.thin} solid {theme.colors.light.darken(1)}",
                "border-radius": theme.rounding.normal,
                "padding": f"{theme.sizes.xxs} {theme.sizes.s}",
            },
            "details.mobile-menu > summary": {
                "font-weight": "600",
            },
            "details.mobile-menu[open] > summary": {
                "margin-block-end": theme.sizes.xs,
            },
        }
    )

    @override
    def render(self) -> details:
        return details(summary("Menu"), Menu(**self.attrs))


class PageActionsAttrs(Attrs):
    request: Request
    markdown_url: str | None


class PageActions(Component[NoChildren, PageActionsAttrs]):
    """Links to edit the page on GitHub and to its Markdown version."""

    classes = ["page-actions"]
    styles = style.use(
        lambda theme: {
            "ul.page-actions": {
                "display": "flex",
                "flex-wrap": "wrap",
                "gap": f"{theme.sizes.xxxs} {theme.sizes.m}",
                "padding": "0",
                "list-style": "none",
            },
            "ul.page-actions a": {
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 0.875,
            },
            "ul.page-actions a:hover": {
                "color": theme.colors.primary.darken(1),
            },
        }
    )

    @override
    def render(self) -> ul:
        path = self.attrs["request"].url.path.replace("-", "_")
        file_path = f"{path}index.py" if path.endswith("/") else f"{path}.py"
        edit_url = f"{config.GITHUB_REPO_WEB_URL}/blob/main/web/endpoints{file_path}"
        items = [li(a("Edit this page on GitHub", href=edit_url))]
        if markdown_url := self.attrs["markdown_url"]:
            items.append(li(a("View as Markdown", href=markdown_url)))
        return ul(*items)


class SiteFooterAttrs(Attrs):
    request: Request


class SiteFooter(Component[NoChildren, SiteFooterAttrs]):
    classes = ["site-footer"]
    styles = style.use(
        lambda theme: {
            "main.home + footer.site-footer": {
                "margin-block-start": "0",
            },
            "footer.site-footer": {
                "margin-block-start": theme.sizes.xxxxl * 2,
                "border-block-start": (
                    f"{theme.borders.thin} solid {theme.colors.light.darken(1)}"
                ),
                "background-color": theme.colors.light.lighten(1),
            },
            ".site-footer > .footer-content": {
                "display": "grid",
                "grid-template-columns": "repeat(auto-fit, minmax(11rem, 1fr))",
                "gap": theme.sizes.xxl,
                "max-inline-size": "90rem",
                "margin-inline": "auto",
                "padding": f"{theme.sizes.xxxl} {theme.sizes.l}",
            },
            ".site-footer .footer-brand": {
                "grid-column": "span 2",
            },
            ".site-footer .footer-brand p": {
                "margin-block-start": theme.sizes.xs,
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 0.9,
            },
            ".site-footer .footer-title": {
                "margin-block-end": theme.sizes.xs,
                "color": theme.colors.dark.darken(1),
                "font-size": theme.fonts.size * 0.875,
                "font-weight": "600",
            },
            ".site-footer ul": {
                "list-style": "none",
                "padding": "0",
            },
            ".site-footer li + li": {
                "margin-block-start": theme.sizes.xxxs,
            },
            ".site-footer li a": {
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 0.9,
            },
            ".site-footer li a:hover": {
                "color": theme.colors.primary.darken(1),
            },
            "@media (max-width: 40rem)": {
                ".site-footer > .footer-content": {
                    "grid-template-columns": "repeat(2, minmax(0, 1fr))",
                },
            },
        }
    )

    @override
    def render(self) -> footer:
        request = self.attrs["request"]

        def column(title: str, *links: tuple[str, str]) -> div:
            return div(
                p(title, classes=["footer-title"]),
                ul(*(li(a(text, href=url)) for text, url in links)),
            )

        return footer(
            div(
                div(
                    Logo(
                        home_url=request.url_for("index").path,
                        logo_url=request.url_for("static", path="logo.png").path,
                    ),
                    p("Typed HTML components in pure Python."),
                    p(
                        t"This site is written in Ludic and htmx. "
                        t"{a('Read its source', href=config.GITHUB_REPO_WEB_URL)}."
                    ),
                    classes=["footer-brand"],
                ),
                column(
                    "Learn",
                    ("Documentation", request.url_for("docs:index").path),
                    ("Getting Started", request.url_for("docs:getting_started").path),
                    ("Catalog", request.url_for("catalog:index").path),
                    ("Examples", request.url_for("examples:index").path),
                ),
                column(
                    "Community",
                    ("GitHub", config.GITHUB_REPO_URL),
                    ("Discord", config.DISCORD_INVITE_URL),
                    ("Bluesky", config.BLUESKY_URL),
                    ("PyPI", "https://pypi.org/project/ludic/"),
                    ("Discussions", f"{config.GITHUB_REPO_URL}/discussions"),
                ),
                column(
                    "For coding agents",
                    ("llms.txt", request.url_for("llms_txt").path),
                    ("llms-full.txt", request.url_for("llms_full_txt").path),
                    ("Agent skill", f"{config.GITHUB_REPO_URL}/tree/main/skills/ludic"),
                    ("Context7", "https://context7.com/getludic/ludic"),
                ),
                classes=["footer-content"],
            ),
        )


class SearchResultAttrs(Attrs):
    title: str
    place: str
    excerpt: list[str | mark]
    url: str


class SearchResult(Component[NoChildren, SearchResultAttrs]):
    """One result. The title is its only link and covers the whole result."""

    classes = ["search-result"]
    styles = style.use(
        lambda theme: {
            "li.search-result": {
                "position": "relative",
                "margin": "0",
                "padding-block": theme.sizes.m,
                "border-block-start": (
                    f"{theme.borders.thin} solid {theme.colors.light.darken(1)}"
                ),
                "overflow-wrap": "anywhere",
            },
            ".search-result h2": {
                "font-size": theme.fonts.size * 1.15,
                "font-family": theme.fonts.primary,
                "font-weight": "700",
                "letter-spacing": "normal",
                "line-height": 1.4,
            },
            ".search-result h2 a": {
                "color": theme.colors.primary.darken(1),
                "text-decoration": "none",
            },
            ".search-result h2 a::after": {
                "content": "''",
                "position": "absolute",
                "inset": "0",
            },
            ".search-result:hover h2 a": {
                "text-decoration": "underline",
            },
            ".search-result .place": {
                "margin": "0",
                "color": theme.colors.dark.lighten(1),
                "font-size": theme.fonts.size * 0.875,
            },
            ".search-result .excerpt": {
                **THREE_LINES,
                "max-inline-size": "none",
                "margin-block-start": theme.sizes.xxxs,
                "font-size": theme.fonts.size * 0.95,
                "line-height": 1.55,
            },
            ".search-result mark": {
                "background": "none",
                "color": theme.colors.dark.darken(1),
                "font-weight": "700",
            },
        }
    )

    @override
    def render(self) -> li:
        return li(
            h2(a(self.attrs["title"], href=self.attrs["url"])),
            p(self.attrs["place"], classes=["place"]),
            p(*self.attrs["excerpt"], classes=["excerpt"]),
        )


class SearchResultsAttrs(Attrs):
    request: Request
    query: str
    total: int


class SearchResults(Component[SearchResult, SearchResultsAttrs]):
    """The results of the search, which replace the content of the page."""

    classes = ["search-results"]
    styles = style.use(
        lambda theme: {
            ".search-results h1": {
                "overflow-wrap": "anywhere",
            },
            ".search-results > p": {
                "margin-block-start": theme.sizes.xs,
                "color": theme.colors.dark.lighten(1),
            },
            ".search-results > ul": {
                "margin-block-start": theme.sizes.l,
                "padding": "0",
                "list-style": "none",
            },
            ".home > .search-results": {
                "max-inline-size": "50rem",
                "margin-inline": "auto",
                "padding": f"{theme.sizes.xxl} {theme.sizes.l} {theme.sizes.xxxxl}",
            },
            # These belong to the page that the results replaced.
            (
                ".docs-layout:has(.search-results) > .docs-aside > *",
                ".docs-layout:has(.search-results) .page-footer",
            ): {
                "display": "none",
            },
        }
    )

    @property
    def summary(self) -> str:
        """The number of the results, shown and read by screen readers."""
        total, shown = self.attrs["total"], len(self.children)
        if not total:
            return "No results found."
        count = "1 result" if total == 1 else f"{total} results"
        return count if shown == total else f"{count}, the first {shown} are here."

    @override
    def render(self) -> div:
        heading = H1(f"Search results for “{self.attrs['query']}”", anchor=False)
        if self.children:
            return div(heading, p(self.summary), ul(*self.children))

        request = self.attrs["request"]
        docs, catalog, examples = (
            a(section.short_title, href=request.url_for(f"{section.name}:index").path)
            for section in SECTIONS
        )
        return div(
            heading,
            p(self.summary),
            p(
                t"Try fewer words or another one, or look for it in the {docs}, the "
                t"{catalog} and the {examples}."
            ),
        )


def get_search_query(request: Request) -> str:
    return request.query_params.get("search", "").strip()[: config.SEARCH_MAX_LENGTH]


def get_search_results(request: Request, query: str) -> SearchResults | None:
    """Search for the query, or return nothing if it is empty."""
    if not query:
        return None
    index: Index = request.state.index
    terms = index.get_terms(query)
    documents = index.search(query)
    return SearchResults(
        *(
            SearchResult(
                title=document.title,
                place=" / ".join(document.place),
                excerpt=document.get_excerpt(terms),
                url=document.url,
            )
            for document in documents[: config.SEARCH_MAX_RESULTS]
        ),
        request=request,
        query=query,
        total=len(documents),
    )


class QuoteAttrs(Attrs):
    source: str


class Quote(Component[str, QuoteAttrs]):
    """A testimonial quote."""

    classes = ["user-quote"]
    styles = style.use(
        lambda theme: {
            "blockquote.user-quote .quote-text": {
                "color": theme.colors.dark.darken(1),
                "font-size": theme.fonts.size * 1.15,
            },
            "blockquote.user-quote .quote-source": {
                "margin-block-start": theme.sizes.xxs,
                "color": theme.colors.dark.lighten(1),
            },
            # On the homepage the quote is a section of its own.
            ".home blockquote.user-quote": {
                "max-inline-size": "none",
                "text-align": "center",
            },
            ".home blockquote.user-quote .quote-text": {
                "max-inline-size": "26ch",
                "margin-inline": "auto",
                "font-family": theme.fonts.secondary,
                "font-size": "clamp(1.6rem, 1.1rem + 2.2vw, 2.75rem)",
                "font-weight": "800",
                "line-height": 1.25,
            },
            ".home blockquote.user-quote .quote-source": {
                "margin-block-start": theme.sizes.m,
                "margin-inline": "auto",
            },
        }
    )

    @override
    def render(self) -> blockquote:
        return blockquote(
            p(f"“{''.join(self.children)}”", classes=["quote-text"]),
            p(b(f"– {self.attrs['source']}"), classes=["quote-source"]),
        )
