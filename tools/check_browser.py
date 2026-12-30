"""Optional Playwright smoke tests for a frozen site. See README for setup."""

import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

BUILD = Path(__file__).resolve().parents[1] / "build"
PAGES = ("/", "/about/", "/skills/", "/projects/", "/resume/", "/contact/")
SIZES = [(320, 640), (390, 844), (704, 900), (705, 900), (768, 1024), (1024, 768), (1440, 900)]


class Handler(SimpleHTTPRequestHandler):
    """Suppress successful request logs. Browser assertions catch missing assets."""

    def log_message(self, *args):
        pass


def check_site(browser, origin):
    page = browser.new_page(base_url=origin)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)

    # Include both sides of the navigation breakpoint and wait for the real
    # font metrics so a late font swap cannot conceal an overflow.
    for width, height in SIZES:
        page.set_viewport_size({"width": width, "height": height})
        for path in PAGES:
            page.goto(path)
            page.evaluate("document.fonts.ready")
            expect(page.locator("h1")).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path, width)
            assert page.locator("nav").is_visible() == (width > 704), (path, width)

    # Verify keyboard navigation, theme persistence and rotation.
    page.set_viewport_size({"width": 390, "height": 844})
    page.locator("#menu").click()
    expect(page.locator("nav a").first).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#menu")).to_be_focused()
    page.locator("#theme").click()
    page.locator("#menu").click()
    page.locator("nav").get_by_text("Skills").click()
    expect(page.locator("#theme")).to_have_attribute("aria-pressed", "true")
    page.set_viewport_size({"width": 1024, "height": 768})
    expect(page.locator("nav")).to_be_visible()

    # A command containing markup must appear literally in the history.
    field = page.locator("#commandInput")
    for command, result in [
        ("show projects --skill=pYTHON", "PPP Review Solution"),
        ("show projects --skill=REST APIs", "Federal Data Exchange"),
        ("show projects --skill=C#", "Secure API Gateway"),
        ("list skills", "Docker"),
        ("<em>example</em>", "Unknown command"),
    ]:
        field.fill(command)
        field.press("Enter")
        expect(page.locator("#output p").last).to_contain_text(result)
    expect(page.locator("#output em")).to_have_count(0)
    page.get_by_role("button", name="Clear").click()
    expect(page.locator("#output")).to_be_empty()

    # Follow links as a visitor would, including the original slashless
    # backlink shipped on every page of the independent demos.
    page.goto("/projects/")
    page.locator(".project summary").click()
    expect(page.locator(".project details p")).to_be_visible()
    demos = page.locator(".demo-list a")
    expect(demos).to_have_count(5)
    for link in demos.all():
        link.click()
        page.locator(".demo-ribbon a").click()
        expect(page).to_have_url(origin + "/projects/#local-websites")
        expect(page.locator("#local-websites")).to_be_in_viewport()
    assert not errors, errors

    # The primary navigation and content must still work without scripts.
    plain = browser.new_page(base_url=origin, java_script_enabled=False, viewport={"width": 390, "height": 844})
    plain.goto("/")
    plain.locator("nav").get_by_text("Skills").click()
    plain.locator(".catalog summary").first.click()
    expect(plain.locator(".catalog .work").first).to_be_visible()




if __name__ == "__main__":
    if not (BUILD / "index.html").exists():
        raise SystemExit("Run python freeze.py first.")
    handler = partial(Handler, directory=str(BUILD))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as playwright:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            check_site(browser, f"http://127.0.0.1:{server.server_port}")
            browser.close()
        finally:
            server.shutdown()
    print(f"Passed {len(PAGES) * len(SIZES)} layout checks and interaction tests.")
