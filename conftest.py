from __future__ import annotations

from pathlib import Path
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright
from config.settings import Settings, load_settings, load_test_data


@pytest.fixture(scope="session")
def settings() -> Settings:
    s = load_settings()
    s.screenshot_dir.mkdir(parents=True, exist_ok=True)
    return s


@pytest.fixture(scope="session")
def test_data(settings: Settings) -> dict:
    return load_test_data(settings.data_file)


@pytest.fixture(scope="session")
def playwright_instance() -> Playwright:
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright, settings: Settings) -> Browser:
    browser_type = getattr(playwright_instance, settings.browser, None)
    if browser_type is None:
        raise ValueError(f"Unsupported browser: {settings.browser}")
    browser = browser_type.launch(headless=settings.headless, slow_mo=settings.slow_mo_ms)
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser, settings: Settings) -> BrowserContext:
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="en-IN")
    ctx.set_default_timeout(settings.timeout_ms)
    yield ctx
    ctx.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Page:
    p = context.new_page()
    request.node.page = p
    yield p
    p.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    if report.when != "call" or not report.failed:
        return

    page = getattr(item, "page", None)
    settings = item.funcargs.get("settings") if hasattr(item, "funcargs") else None
    if page is None or settings is None:
        return

    name = item.nodeid.replace("::", "__").replace("/", "_").replace("\\", "_").replace(":", "_")
    screenshot = Path(settings.screenshot_dir) / f"{name}.png"
    page.screenshot(path=str(screenshot), full_page=True)
