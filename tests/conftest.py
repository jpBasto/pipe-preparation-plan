"""Shared setup for the browser tests.

Each test gets a fresh browser context, so browser storage starts empty.
"""
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_FILE = ROOT / "PIPE_preparation-sample-plan.json"
EMPTY_FILE = ROOT / "PIPE_preparation-plan-EMPTY.json"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def page_url():
    """Serve the repo over http, like GitHub Pages does.

    Opening the file directly (file://) makes Chromium's storage unreliable
    in test browsers, which would make the save tests flaky.
    """
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}/index.html"
    server.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


class PageHelper:
    """Thin wrapper with the helpers most tests need."""

    def __init__(self, page, errors):
        self.page = page
        self.errors = errors

    def js(self, expression, arg=None):
        return self.page.evaluate(expression, arg)

    def activity_count(self):
        return self.js("Object.keys(allActivities).length")

    def card(self, activity_id):
        return self.page.locator(f'.activity-card[data-id="{activity_id}"]')

    def load_file(self, path):
        """Load a plan through the file picker and wait until it is read."""
        self.js("document.getElementById('toastMessage').textContent = ''")
        self.page.set_input_files("#fileInput", str(path))
        self.page.wait_for_function(
            "document.getElementById('toastMessage').textContent.startsWith('Loaded')"
        )

    def ids(self, sprint, layer):
        key = "artActivities" if layer == "art" else "teamActivities"
        return self.js(f"data.sprints[{sprint}].{key}.map(a => a.id)")

    def reload(self):
        self.page.reload()
        self.page.wait_for_selector(".activity-card, .swimlane")


def _new_page(browser, url, init_script=None, touch=False):
    # Touch tests use a taller window, like a tablet held upright, so the
    # cards they drag are on screen.
    viewport = {"width": 1600, "height": 1400 if touch else 900}
    context = browser.new_context(viewport=viewport, accept_downloads=True, has_touch=touch)
    if init_script:
        context.add_init_script(init_script)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    # Dialogs would block the page; none are expected, so fail loudly if one appears.
    page.on("dialog", lambda d: (errors.append(f"unexpected dialog: {d.message}"), d.dismiss()))
    page.goto(url)
    page.wait_for_selector(".activity-card")
    return context, PageHelper(page, errors)


@pytest.fixture
def app(browser, page_url):
    context, helper = _new_page(browser, page_url)
    yield helper
    assert helper.errors == [], f"Page errors: {helper.errors}"
    context.close()


@pytest.fixture
def touch_app(browser, page_url):
    context, helper = _new_page(browser, page_url, touch=True)
    yield helper
    assert helper.errors == [], f"Page errors: {helper.errors}"
    context.close()


@pytest.fixture
def blocked_storage_app(browser, page_url):
    context, helper = _new_page(
        browser, page_url, "Storage.prototype.setItem = function () { throw new Error('blocked'); };"
    )
    yield helper
    context.close()


@pytest.fixture
def write_plan(tmp_path):
    """Write a plan dict to a JSON file and return its path."""

    def _write(plan, name="plan.json"):
        path = tmp_path / name
        path.write_text(json.dumps(plan))
        return str(path)

    return _write
