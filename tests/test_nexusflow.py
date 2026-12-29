"""Browser regression tests for Kanban workflows.

From the repository root, run
    python -m pip install pytest playwright
    python -m playwright install chromium
    python -m pytest -q tests/test_nexusflow.py
"""

import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    # Use an isolated origin and storage for each test. No development server required.
    app = Path(__file__).resolve().parents[1] / "index.html"
    page = browser.new_page(viewport={"width": 1150, "height": 850})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://app.test/", lambda route: route.fulfill(path=app))
    page.goto("https://app.test/")
    yield page
    page.close()
    assert not errors, errors


def add(p, a, b, c, status):
    for i, v in enumerate((a, b, c)):
        p.fill("#f" + str(i), v)
    p.select_option("#status", status)
    p.click("#form button")
    assert p.input_value("#f0") == ""


def read(p, sel):
    return p.locator(sel).all_text_contents()


def confirm(p):
    p.once("dialog", lambda d: d.accept())


def test_owner_search_moves_and_last_task_removal(page):
    p = page
    add(p, "Design", "A", "High", "In progress")
    add(p, "Review", "B", "High", "Backlog")
    add(p, "Design", "B", "Low", "Done")
    p.select_option("#owner", "B")
    assert read(p, ".stats strong") == ["2 / 3", "1", "0", "1"]
    p.fill("#search", "  design ")
    assert read(p, ".stats strong") == ["1 / 3", "0", "0", "1"]
    p.select_option(".item select", "Backlog")
    assert read(p, ".stats strong") == ["1 / 3", "1", "0", "0"]
    p.fill("#search", "")
    for i in range(2):
        confirm(p)
        p.get_by_role("button", name="Delete").first.click()
    assert p.input_value("#owner") == ""
    assert read(p, ".item strong") == ["Design"]


def test_filtering_does_not_drop_tasks_from_export(page):
    add(page, "Test", "A", "High", "Done")
    add(page, "Design", "B", "Medium", "Backlog")
    page.select_option("#owner", "A")
    assert read(page, ".item strong") == ["Test"]
    with page.expect_download() as export:
        page.click("#export")
    tasks = json.loads(export.value.path().read_text(encoding="utf-8"))
    assert [(row["fields"][0], row["status"]) for row in tasks] == [
        ("Test", "Done"),
        ("Design", "Backlog"),
    ]


def test_reassign_updates_owners_and_preserves_priority(page):
    add(page, "Review", "Sam", "High", "In progress")
    page.select_option("#owner", "Sam")
    page.once("dialog", lambda dialog: dialog.accept("  "))
    page.click("text=Reassign")
    assert page.input_value("#owner") == "Sam"
    page.once("dialog", lambda dialog: dialog.accept(" Mira "))
    page.click("text=Reassign")
    assert read(page, "#owner option") == ["All owners", "Mira"]
    page.reload()
    assert read(page, ".item p") == ["Mira · High"]
    assert page.input_value(".item select") == "In progress"


def test_undo_restores_only_the_latest_task_in_order_under_filters(page):
    for name, owner in [("Plan", "Sam"), ("Check", "Dev"), ("Ship", "Sam")]:
        add(page, name, owner, "High", "In progress")
    assert page.is_hidden("#undo")
    delete = page.get_by_role("button", name="Delete", exact=True)
    confirm(page)
    delete.first.click()
    confirm(page)
    delete.first.click()
    page.once("dialog", lambda d: d.dismiss())
    delete.first.click()
    add(page, "Review", "Sam", "Low", "Done")
    page.select_option("#owner", "Sam")
    page.fill("#search", "Ship")
    page.click("#undo")
    assert page.is_hidden("#undo")
    assert "Restored Check" in page.inner_text("#message")
    assert read(page, ".item strong") == ["Ship"]
    assert read(page, ".stats strong")[0] == "1 / 3"
    page.fill("#search", "")
    page.select_option("#owner", "")
    assert read(page, ".item strong") == ["Check", "Ship", "Review"]
    page.reload()
    assert read(page, ".item strong") == ["Check", "Ship", "Review"]
    assert read(page, ".item p")[0] == "Dev · High"
    assert page.locator(".item select").first.input_value() == "In progress"
    assert page.is_hidden("#undo")
