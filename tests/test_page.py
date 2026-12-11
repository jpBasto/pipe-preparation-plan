"""Browser tests for the PI Preparation Plan page.

Run with:  pytest tests
"""
import json

from conftest import EMPTY_FILE, SAMPLE_FILE


# ---------- Data ----------

def test_sample_loads(app):
    assert app.activity_count() == 42
    assert app.page.locator(".activity-card").count() == 42


def test_builtin_sample_matches_json_file(app):
    builtin = app.js("JSON.stringify(data.sprints)")
    on_disk = json.loads(SAMPLE_FILE.read_text())["sprints"]
    assert json.loads(builtin) == on_disk


def test_every_link_is_two_way(app):
    one_way = app.js(
        """() => {
            const bad = [];
            for (const a of Object.values(allActivities)) {
                a.dependencies.forEach(d => { if (!allActivities[d].usedBy.includes(a.id)) bad.push(a.id + '->' + d); });
                a.usedBy.forEach(u => { if (!allActivities[u].dependencies.includes(a.id)) bad.push(u + '->' + a.id); });
            }
            return bad;
        }"""
    )
    assert one_way == []


def test_one_way_links_are_repaired_on_load(app, write_plan):
    plan = {"sprints": [{"name": "S1", "subtitle": "x", "teamActivities": [], "artActivities": [
        {"id": "a", "roles": ["PM"], "title": "A", "description": "d", "outcomes": ["o"], "dependencies": ["b"], "usedBy": []},
        {"id": "b", "roles": ["PM"], "title": "B", "description": "d", "outcomes": ["o"], "dependencies": [], "usedBy": []},
    ]}]}
    app.load_file(write_plan(plan))
    assert app.js("allActivities['b'].usedBy") == ["a"]


# ---------- Bug fixes ----------

def test_role_filter_survives_redraw(app):
    app.page.click('[data-role="PM"]')
    hidden = app.page.locator(".activity-card.hidden").count()
    assert hidden > 0
    app.js("moveActivity('s1-sm-1', 2, 'team')")
    assert app.page.locator(".activity-card.hidden").count() == hidden


def test_activity_is_not_offered_as_its_own_dependency(app):
    app.js("openEditModal(allActivities['s3-pm-1'])")
    values = app.js("[...document.querySelectorAll('.dependency-select option')].map(o => o.value)")
    assert "s3-pm-1" not in values


def test_hostile_file_is_shown_as_text(app, write_plan):
    plan = {"sprints": [{
        "name": "S1<img src=x onerror=window.__pwned=1>", "subtitle": "x", "teamActivities": [],
        "artActivities": [{
            "id": 'a"]1', "roles": ["PM"], "title": 'Review "Q3" <b>scope</b>',
            "description": "d<script>window.__pwned=2</script>", "outcomes": ['o "1"'],
            "dependencies": ["missing"], "usedBy": [],
        }],
    }]}
    app.load_file(write_plan(plan))
    app.js("""openEditModal(allActivities['a"]1'])""")
    assert app.page.input_value("#activity-title") == 'Review "Q3" <b>scope</b>'
    app.js("closeModal(); showDependencyMatrix()")
    assert app.js("window.__pwned || 0") == 0
    assert app.js("""allActivities['a"]1'].dependencies""") == []


# ---------- Saving ----------

def test_changes_survive_reload(app):
    app.js("deleteActivity('s1-bo-1')")
    app.reload()
    assert app.activity_count() == 41
    assert app.page.is_visible("#fileStatus")


def test_delete_can_be_undone(app):
    app.js("openEditModal(allActivities['s4-arch-1'])")
    app.page.click(".delete-section .btn-danger")
    assert app.activity_count() == 41
    app.page.click("#toastAction")
    assert app.activity_count() == 42
    assert "s4-arch-1" in app.js("allActivities['s3-arch-1'].usedBy")


def test_save_to_file_downloads_plan_and_clears_status(app):
    app.js("deleteActivity('s1-bo-1')")
    app.page.click("#exportButton")
    with app.page.expect_download() as download:
        app.page.click("#saveFileButton")
    saved = json.loads(open(download.value.path()).read())
    total = sum(len(s["artActivities"]) + len(s["teamActivities"]) for s in saved["sprints"])
    assert total == 41
    assert not app.page.is_visible("#fileStatus")


def test_discard_returns_to_last_saved_file(app):
    app.js("deleteActivity('s1-bo-1')")
    app.page.click("#exportButton")
    with app.page.expect_download():
        app.page.click("#saveFileButton")
    app.js("deleteActivity('s3-pm-1')")
    app.reload()
    app.page.click("#discardButton")
    assert app.activity_count() == 41
    assert app.js("!!allActivities['s3-pm-1'] && !allActivities['s1-bo-1']")
    app.page.click("#toastAction")  # undo the discard
    assert app.activity_count() == 40


def test_load_file_can_be_undone(app):
    app.load_file(str(EMPTY_FILE))
    assert app.activity_count() == 0
    app.page.click("#toastAction")
    assert app.activity_count() == 42


def test_blocked_storage_warns(blocked_storage_app):
    app = blocked_storage_app
    app.js("moveActivity('s1-sm-1', 1, 'team')")
    assert "Not saved" in app.page.inner_text("#toastMessage")
    warns = app.js(
        "(() => { const e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); return e.defaultPrevented; })()"
    )
    assert warns is True


# ---------- Editing ----------

def test_create_activity_with_links(app):
    app.js("openNewActivityModal()")
    app.page.fill("#activity-title", "New thing")
    app.page.fill("#activity-description", "desc")
    app.page.click("label[for=role-PM]")
    app.page.fill(".outcome-input", "out")
    app.page.click("text=+ Add activity it needs")
    app.page.select_option(".dependency-select", "s1-bo-1")
    app.page.click("text=Create activity")
    new_id = app.js("Object.keys(allActivities).find(k => allActivities[k].title === 'New thing')")
    assert app.js(f"allActivities['{new_id}'].dependencies") == ["s1-bo-1"]
    assert new_id in app.js("allActivities['s1-bo-1'].usedBy")


def test_dependency_dropdown_is_grouped_by_sprint(app):
    app.js("openEditModal(allActivities['s3-pm-1'])")
    labels = app.js("[...document.querySelector('.dependency-select').querySelectorAll('optgroup')].map(g => g.label)")
    assert labels[0] == "Sprint 1 · ART layer"
    assert len(labels) == 12


# ---------- Finding things ----------

def test_search_highlights_matches(app):
    app.page.keyboard.press("/")
    app.page.keyboard.type("risk")
    assert app.page.inner_text("#searchCount") == "5 of 42"
    assert app.page.locator(".search-hit").count() == 5
    app.page.keyboard.press("Escape")
    assert app.page.input_value("#searchInput") == ""
    assert app.page.locator(".search-dim").count() == 0


def test_keyboard_selection_and_legend(app):
    app.card("s2-pm-1").focus()
    app.page.keyboard.press("Enter")
    assert app.js("selectedActivity") == "s2-pm-1"
    assert app.page.is_visible("#selectionBar")
    assert app.page.locator(".dependency-source").count() > 0
    app.page.keyboard.press("Escape")
    assert app.js("selectedActivity") is None
    assert not app.page.is_visible("#selectionBar")


def test_matrix_jump_reveals_hidden_card(app):
    app.page.click('[data-role="BO"]')
    app.page.click(".swimlane-header >> nth=1")  # fold the Team layer
    app.js("showDependencyMatrix()")
    app.page.click('tr[data-jump="s4-tl-1"] td >> nth=3')
    assert app.js("selectedActivity") == "s4-tl-1"
    assert not app.page.is_visible("#matrixModal")
    assert app.card("s4-tl-1").is_visible()


# ---------- View ----------

def test_lane_stays_folded_after_edit(app):
    app.page.click(".swimlane-header >> nth=0")
    app.js("moveActivity('s1-sm-1', 1, 'team')")
    assert app.js("document.querySelectorAll('.swimlane')[0].classList.contains('collapsed')")


def test_dark_mode_is_remembered(app):
    app.page.click("#themeToggle")
    app.reload()
    assert app.js("document.documentElement.dataset.theme") == "dark"


def test_print_uses_light_theme(app):
    app.page.click("#themeToggle")
    app.js("window.dispatchEvent(new Event('beforeprint'))")
    assert app.js("document.documentElement.dataset.theme") is None
    app.js("window.dispatchEvent(new Event('afterprint'))")
    assert app.js("document.documentElement.dataset.theme") == "dark"


# ---------- Starting over ----------

def test_new_plan_keeps_sprints_and_can_be_undone(app):
    app.page.click("text=New plan")
    assert app.activity_count() == 0
    assert app.js("data.sprints.map(s => s.name)") == [f"Sprint {i}" for i in range(1, 7)]
    app.page.click("#toastAction")
    assert app.activity_count() == 42


# ---------- Drag and drop ----------

def _drop_before(app, source_id, target_id):
    target = app.card(target_id).bounding_box()
    app.card(source_id).drag_to(app.card(target_id), target_position={"x": target["width"] / 2, "y": 4})


def test_drag_to_a_position_in_another_sprint(app):
    _drop_before(app, "s1-pm-1", "s2-pm-1")
    assert app.ids(1, "art")[:3] == ["s2-bo-1", "s1-pm-1", "s2-pm-1"]
    assert "s1-pm-1" not in app.ids(0, "art")


def test_drag_to_reorder_within_a_sprint(app):
    _drop_before(app, "s1-rte-1", "s1-bo-1")
    assert app.ids(0, "art") == ["s1-rte-1", "s1-bo-1", "s1-pm-1", "s1-arch-1"]


def test_dropping_in_place_changes_nothing(app):
    _drop_before(app, "s1-pm-1", "s1-arch-1")  # already right above it
    assert app.ids(0, "art") == ["s1-bo-1", "s1-pm-1", "s1-arch-1", "s1-rte-1"]
    assert not app.page.is_visible("#fileStatus")


def test_touch_press_and_hold_then_drag(touch_app):
    app = touch_app
    cdp = app.page.context.new_cdp_session(app.page)
    src = app.card("s1-rte-1").bounding_box()
    dst = app.card("s2-arch-1").bounding_box()
    sx, sy = src["x"] + src["width"] / 2, src["y"] + src["height"] / 2
    tx, ty = dst["x"] + dst["width"] / 2, dst["y"] + 6

    def touch(kind, x, y):
        points = [] if kind == "touchEnd" else [{"x": x, "y": y}]
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})

    touch("touchStart", sx, sy)
    app.page.wait_for_timeout(500)  # press and hold
    assert app.js("draggedActivity") == "s1-rte-1"
    steps = 12
    for i in range(1, steps + 1):
        touch("touchMove", sx + (tx - sx) * i / steps, sy + (ty - sy) * i / steps)
    assert app.page.locator(".drag-ghost").count() == 1
    assert app.page.locator(".drop-indicator").count() == 1
    touch("touchEnd", tx, ty)
    assert app.ids(1, "art") == ["s2-bo-1", "s2-pm-1", "s1-rte-1", "s2-arch-1", "s2-rte-1"]
    assert app.page.locator(".drag-ghost").count() == 0
    assert app.js("selectedActivity") is None  # the long press did not also select the card


def test_touch_swipe_scrolls_instead_of_dragging(touch_app):
    app = touch_app
    cdp = app.page.context.new_cdp_session(app.page)
    box = app.card("s1-rte-1").bounding_box()
    x, y = box["x"] + 40, box["y"] + 40
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y - 80}]})
    app.page.wait_for_timeout(500)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    assert app.js("draggedActivity") is None
    assert app.ids(0, "art")[-1] == "s1-rte-1"


# ---------- Form errors ----------

def test_form_problems_show_in_the_dialog(app):
    app.page.click("text=New activity")
    app.page.click("text=Create activity")  # a pop-up here would fail the test
    for name in ["title", "description", "roles", "outcomes"]:
        assert app.page.is_visible(f"#error-{name}")
    assert app.js("document.activeElement.id") == "activity-title"
    app.page.fill("#activity-title", "Something")
    assert not app.page.is_visible("#error-title")
    assert app.page.is_visible("#activity-title")


def test_bad_file_shows_a_notice(app, write_plan):
    path = write_plan({"hello": "world"}, "not-a-plan.json")
    app.page.set_input_files("#fileInput", path)
    app.page.wait_for_function("document.getElementById('toast').classList.contains('toast-warning')")
    assert "not-a-plan.json" in app.page.inner_text("#toastMessage")
    assert app.activity_count() == 42


# ---------- Keyboard in dialogs ----------

def test_tab_stays_inside_the_dialog_and_focus_returns(app):
    app.card("s2-pm-1").focus()
    app.page.keyboard.press("Tab")  # the card's edit button
    app.page.keyboard.press("Enter")
    assert app.page.is_visible("#activityModal")
    inside = "document.getElementById('activityModal').contains(document.activeElement)"
    for _ in range(60):
        app.page.keyboard.press("Tab")
        assert app.js(inside)
    app.page.keyboard.press("Shift+Tab")
    assert app.js(inside)
    app.page.keyboard.press("Escape")
    assert app.js("document.activeElement.dataset.id") == "s2-pm-1"


def test_roles_can_be_chosen_with_the_keyboard(app):
    app.page.click("text=New activity")
    app.page.focus("#role-PM")
    app.page.keyboard.press("Space")
    assert app.js("document.getElementById('role-PM').checked")


def test_focus_returns_to_matrix_button(app):
    app.page.click("text=Dependency matrix")
    app.page.keyboard.press("Escape")
    assert app.js("document.activeElement.textContent.trim()") == "Dependency matrix"


def test_buttons_work_right_after_a_touch_drag(touch_app):
    app = touch_app
    cdp = app.page.context.new_cdp_session(app.page)
    box = app.card("s1-rte-1").bounding_box()
    x, y = box["x"] + 60, box["y"] + 40
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    app.page.wait_for_timeout(450)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + 300, "y": y}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    app.page.click("text=New activity", timeout=3000)
    assert app.page.is_visible("#activityModal")


# ---------- New features ----------

def test_load_button_has_import_tooltip(app):
    btn = app.page.locator("#loadFileButton")
    assert btn.inner_text().strip() == "Load"
    assert btn.get_attribute("title") == "Import"


def test_export_jira_downloads_csv(app):
    import csv
    app.page.click("#exportButton")
    with app.page.expect_download() as download:
        app.page.click("#exportJiraButton")
    assert download.value.suggested_filename.endswith(".csv")
    with open(download.value.path(), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0][:7] == ["Issue ID", "Issue Type", "Summary", "Description", "Sprint", "Components", "Labels"]
    assert len(rows) == 43  # header + 42 activities


def test_double_click_opens_edit_modal(app):
    app.card("s1-bo-1").dblclick()
    assert app.page.is_visible("#activityModal")
    assert app.page.input_value("#activity-title") == "Define strategic objectives"


def test_edit_activity_can_move_sprint_and_layer(app):
    app.card("s1-bo-1").dblclick()
    app.page.select_option("#activity-sprint", "2")
    app.page.select_option("#activity-layer", "team")
    app.page.click("text=Save changes")
    assert "s1-bo-1" in app.ids(2, "team")
    assert "s1-bo-1" not in app.ids(0, "art")


def test_edit_sprint_header_renames_sprint(app):
    app.page.click(".sprint-edit-btn >> nth=0", force=True)
    app.page.fill("#sprint-name", "IP Sprint")
    app.page.fill("#sprint-subtitle", "Prep Week")
    app.page.click("text=Save sprint")
    assert app.js("data.sprints[0].name") == "IP Sprint"
    assert app.js("data.sprints[0].subtitle") == "Prep Week"


def test_undo_and_redo_move(app):
    app.js("moveActivity('s1-sm-1', 2, 'team')")
    assert "s1-sm-1" in app.ids(2, "team")
    app.page.click("#undoButton")
    assert "s1-sm-1" in app.ids(0, "team")
    app.page.click("#redoButton")
    assert "s1-sm-1" in app.ids(2, "team")


def test_schedule_and_cycle_conflict_warnings(app):
    # Move prerequisite s1-bo-1 after s1-pm-1 (which needs it)
    app.js("moveActivity('s1-bo-1', 3, 'art')")
    assert app.card("s1-pm-1").locator(".card-warning").is_visible()
    app.js("showDependencyMatrix()")
    assert app.page.locator(".matrix-cell-conflict").count() > 0


def test_svg_connectors_drawn_on_selection(app):
    app.card("s2-pm-1").click()
    assert app.page.locator("#connectorLayer .connector-path").count() > 0
    app.page.keyboard.press("Escape")
    assert app.page.locator("#connectorLayer .connector-path").count() == 0

