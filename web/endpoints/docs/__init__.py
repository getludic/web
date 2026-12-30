from ludic.web.routing import Router

from . import (
    checks,
    comparison,
    components,
    forms,
    getting_started,
    htmx,
    index,
    integrations,
    performance,
    security,
    styles,
    t_strings,
    themes,
    web_framework,
)

router = Router()

router.add_route("/", index.index)
router.add_route("/counter/{number:int}", index.Counter)
router.add_route("/components", components.components)
router.add_route("/getting-started", getting_started.getting_started)
router.add_route("/t-strings", t_strings.t_strings)
router.add_route("/security", security.security)
router.add_route("/forms", forms.forms)
router.add_route("/htmx", htmx.htmx)
router.add_route("/htmx/example", htmx.htmx_example)
router.add_route("/htmx/content", htmx.htmx_content)
router.add_route("/styles", styles.styles)
router.add_route("/themes", themes.themes)
router.add_route("/web-framework", web_framework.web_framework)
router.add_route("/checks", checks.checks)
router.add_route("/integrations", integrations.integrations)
router.add_route("/performance", performance.performance)
router.add_route("/comparison", comparison.comparison)
