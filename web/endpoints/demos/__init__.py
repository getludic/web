from ludic.web.routing import Mount, Router

from . import books
from . import bulk_update as bu
from . import cascading_selects as cs
from . import click_to_edit as ce
from . import click_to_load as cl
from . import complex_layout as cla
from . import delete_row as dr
from . import edit_row as er
from . import form_errors as fe
from . import infinite_scroll as isc
from . import inline_validation as iv
from . import lazy_loading as ll
from . import progress_bar as pb

router = Router(
    routes=[
        Mount("/books/", books.app, name="books"),
        Mount("/bulk-update/", bu.app, name="bulk_update"),
        Mount("/cascading-selects/", cs.app, name="cascading_selects"),
        Mount("/click-to-edit/", ce.app, name="click_to_edit"),
        Mount("/click-to-load/", cl.app, name="click_to_load"),
        Mount("/complex-layout/", cla.app, name="complex_layout"),
        Mount("/delete-row/", dr.app, name="delete_row"),
        Mount("/edit-row/", er.app, name="edit_row"),
        Mount("/form-errors/", fe.app, name="form_errors"),
        Mount("/infinite-scroll/", isc.app, name="infinite_scroll"),
        Mount("/inline-validation/", iv.app, name="inline_validation"),
        Mount("/lazy-loading/", ll.app, name="lazy_loading"),
        Mount("/progress-bar/", pb.app, name="progress_bar"),
    ],
)
