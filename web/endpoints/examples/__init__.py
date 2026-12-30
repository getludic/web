from ludic.web.routing import Router

from . import (
    bulk_update,
    cascading_selects,
    click_to_edit,
    click_to_load,
    complex_layout,
    delete_row,
    edit_row,
    form_errors,
    index,
    infinite_scroll,
    inline_validation,
    lazy_loading,
    progress_bar,
)

router = Router()

router.add_route("/", index.index)
router.add_route("/cascading-selects", cascading_selects.cascading_selects)
router.add_route("/complex-layout", complex_layout.complex_layout)
router.add_route("/bulk-update", bulk_update.bulk_update)
router.add_route("/click-to-edit", click_to_edit.click_to_edit)
router.add_route("/click-to-load", click_to_load.click_to_load)
router.add_route("/delete-row", delete_row.delete_row)
router.add_route("/edit-row", edit_row.edit_row)
router.add_route("/form-errors", form_errors.form_errors)
router.add_route("/infinite-scroll", infinite_scroll.infinite_scroll)
router.add_route("/inline-validation", inline_validation.inline_validation)
router.add_route("/lazy-loading", lazy_loading.lazy_loading)
router.add_route("/progress-bar", progress_bar.progress_bar)
