"""Optional Playwright smoke tests for a frozen site. See README for setup."""

import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

BUILD = Path(__file__).resolve().parents[1] / "build"
PAGES = ("/", "/about/", "/skills/", "/projects/", "/projects/infrastructure/", "/resume/", "/contact/")
SIZES = [(320, 640), (390, 844), (704, 900), (705, 900), (768, 1024), (1024, 768), (1440, 900)]


class Handler(SimpleHTTPRequestHandler):
    """Suppress successful request logs. Browser assertions catch missing assets."""

    def log_message(self, *args):
        pass


def check_wordmark(page):
    """The link must stay a single loaded image, even under cached grid styles."""
    brand = page.locator("a.brand")
    expect(brand).to_have_accessible_name("/dave/null home")
    expect(brand).to_have_text("")
    logo = brand.locator("img")
    expect(logo).to_be_visible()
    assert logo.evaluate("""img => {
        const {width, height} = img.getBoundingClientRect();
        return img.complete && img.naturalWidth > 0 && width >= 80 &&
               Math.abs(width - 5 * height) < 1;
    }"""), page.url


def check_filter_layout(page, width):
    """Catch fallback browser styling and overlapping labels at both breakpoints."""
    fields = page.get_by_role("form", name="Filter projects")
    expect(fields).to_be_visible()
    category = fields.get_by_role("combobox", name="Category", exact=True)
    technology = fields.get_by_role("combobox", name="Technology", exact=True)
    left, right = category.bounding_box(), technology.bounding_box()
    assert left["height"] >= 44 and right["height"] >= 44, width
    assert abs(left["width"] - right["width"]) < 1, width
    if width <= 704:
        assert left["y"] + left["height"] < right["y"], width
    else:
        assert left["y"] == right["y"] and left["x"] + left["width"] < right["x"], width
    # Guard against a spare grid column or a control rendered at its intrinsic width.
    bounds = fields.bounding_box()
    assert abs(right["x"] + right["width"] - bounds["x"] - bounds["width"]) < 1, width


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
            check_wordmark(page)
            if path == "/projects/":
                check_filter_layout(page, width)
            if width > 704:
                assert page.evaluate("""
                    document.querySelector('.brand').getBoundingClientRect().right <
                    document.querySelector('nav').getBoundingClientRect().left
                """), (path, width)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path, width)
            assert page.locator("nav").is_visible() == (width > 704), (path, width)

    # Verify keyboard navigation, theme persistence and rotation.
    page.set_viewport_size({"width": 390, "height": 844})
    page.locator("#menu").click()
    expect(page.locator("nav a").first).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#menu")).to_be_focused()
    page.locator("#theme").click()
    # Reproduce the former grid rule that stacked the four text fragments.
    old_style = page.add_style_tag(content="a.brand { display: grid !important; }")
    check_wordmark(page)
    old_style.evaluate("style => style.remove()")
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
    page.locator("#local-websites summary").click()
    expect(page.locator("#local-websites details p")).to_be_visible()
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


def check_projects(browser, origin):
    """Check intersecting filters, shared URLs and the interactive capacity model."""
    page = browser.new_page(base_url=origin, viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto("/projects/")
    visible = page.locator(".project:visible")
    expect(visible.first).to_have_attribute("id", "local-websites")
    category = page.locator('[name="category"]')
    technology = page.locator('[name="tech"]')
    # The custom icons must leave native keyboard controls and labels intact.
    category.focus()
    page.keyboard.press("Tab")
    expect(technology).to_be_focused()
    page.keyboard.press("Tab")
    expect(page.get_by_role("button", name="Clear filters")).to_be_focused()
    technology.select_option("Java")
    expect(visible).to_have_count(1)
    expect(visible.first).to_have_attribute("id", "seaport")
    category.select_option("AI & machine learning")
    expect(page.locator("#no-results")).to_be_visible()
    expect(page.locator("#filters output")).to_have_text("0 of 7 projects")
    technology.select_option("Python")
    expect(visible).to_have_count(2)
    technology.select_option("TensorFlow")
    page.reload()
    expect(visible).to_have_count(1)
    expect(visible.first).to_have_attribute("id", "image-recognition")
    page.get_by_role("button", name="Clear filters").press("Enter")
    expect(category).to_have_value("")
    expect(technology).to_have_value("")
    expect(page.locator("#filters output")).to_have_text("7 of 7 projects")
    expect(visible).to_have_count(7)
    expect(visible.first).to_have_attribute("id", "local-websites")
    page.goto("/projects/?tech=Python#puzzle")
    expect(page.locator("#puzzle")).to_be_visible()
    page.goto("/projects/?category=Infrastructure")
    expect(visible).to_have_count(1)
    page.locator("#infrastructure .button").click()
    for path in ("launch", "read"):
        page.locator(f'.path-switch [aria-controls="{path}"]').click()
        panel = page.locator("#" + path)
        for index in range(1, 5):
            panel.locator(".nodes button").nth(index - 1).press("Enter")
            expect(page.locator(f"#{path}-{index}")).to_be_visible()
            expect(panel.locator(".step:visible")).to_have_count(1)
        panel.locator(".next").click()
        expect(page.locator(f"#{path}-1")).to_be_visible()
    workers = page.locator("#workers")
    result = page.locator(".estimate")
    workers.press("Home")
    expect(result).to_contain_text("100 MB/s total")
    workers.fill("16")
    expect(result).to_contain_text("62.5 MB/s per worker")
    for profile, limit in [("busy", "Compute"), ("link", "Network"), ("shared", "Storage")]:
        page.select_option("#scenario", profile)
        expect(result).to_contain_text(limit + " is at capacity")
        expect(page.locator(".limiting")).to_have_count(1)
    page.locator(".back").click()
    expect(page.locator("#infrastructure")).to_be_in_viewport()
    assert not errors, errors
    page.close()

    plain = browser.new_page(base_url=origin, java_script_enabled=False)
    plain.goto("/projects/")
    expect(plain.locator(".project:visible")).to_have_count(7)
    plain.locator("#infrastructure .button").click()
    expect(plain.locator(".step:visible")).to_have_count(8)
    plain.close()


def check_interactive(browser, origin):
    """Exercise the published pages using synthetic input, never a real webcam."""
    page = browser.new_page(base_url=origin, has_touch=True)
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)

    # A deterministic, local MediaStream exercises real video playback and
    # track cleanup. No developer camera or permission prompt is involved.
    page.add_init_script("""
        window.requests = 0;
        navigator.mediaDevices.getUserMedia = async () => {
            window.requests++;
            if (!window.allowCamera) throw new Error('Denied');
            const canvas = document.createElement('canvas');
            const stream = canvas.captureStream(10);
            canvas.getContext('2d').fillRect(0, 0, 120, 120);
            window.track = stream.getVideoTracks()[0];
            return stream;
        };
    """)
    page.goto("/projects/")
    page.locator("#puzzle .button").click()
    check_wordmark(page)
    expect(page.locator("#targets button")).to_have_count(9)
    assert page.evaluate("window.requests") == 0

    def target(piece):
        return page.locator(f'#targets [data-id="{piece.get_attribute("data-id")}"]')

    # Place one by dragging, then rotate to phone width without losing progress.
    first = page.locator("#tray button").first
    first.drag_to(target(first))
    expect(page.locator("#progress")).to_have_text("1 / 9 placed")
    page.set_viewport_size({"width": 320, "height": 640})
    expect(page.locator("#tray button")).to_have_count(3)
    page.locator("#next").tap()
    first.tap()
    wrong = (int(first.get_attribute("data-id")) + 1) % 9
    page.locator(f'#targets [data-id="{wrong}"]').tap()
    expect(page.locator("#status")).to_contain_text("elsewhere")
    target(first).tap()
    expect(page.locator("#progress")).to_have_text("2 / 9 placed")
    first.press("Enter")
    page.keyboard.press("ArrowRight")
    expect(page.locator("#targets button").nth(1)).to_be_focused()
    page.locator("#hint").press("Enter")
    page.keyboard.press("Enter")
    expect(page.locator("#progress")).to_have_text("3 / 9 placed")
    for _ in range(6):
        first.tap()
        target(first).tap()
    expect(page.locator("#status")).to_contain_text("Puzzle complete")
    expect(page.locator("#again")).to_be_visible()

    for size in (5, 10, 20):
        page.click("#new-game")
        page.select_option("#difficulty", str(size))
        page.click("#start")
        expect(page.locator("#targets button")).to_have_count(size ** 2)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.click("#new-game")
    page.check('input[value="camera"]')
    page.click("#start")
    expect(page.locator("#error")).to_contain_text("Camera unavailable")
    page.set_input_files("#photo", str(BUILD / "static/images/profile.webp"))
    page.select_option("#difficulty", "3")
    page.click("#start")
    expect(page.locator("#targets button")).to_have_count(9)
    page.evaluate("window.allowCamera = true")
    page.click("#new-game")
    page.check('input[value="camera"]')
    page.click("#start")
    page.click("#stop")
    assert page.evaluate("window.track.readyState") == "ended"
    first.tap()
    target(first).tap()
    expect(page.locator("#progress")).to_have_text("1 / 9 placed")
    page.locator('a[href="/projects/#puzzle"]').click()
    page.locator("#webcomponents .button").click()
    check_wordmark(page)

    for width, height in SIZES:
        page.set_viewport_size({"width": width, "height": height})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for category, count in (("Controls", 4), ("Motion", 3), ("Layout", 2), ("All", 9)):
        page.get_by_role("button", name=category, exact=True).click()
        expect(page.locator("article:visible")).to_have_count(count)

    def demo(slug):
        frame = page.locator(f"#{slug} iframe")
        frame.scroll_into_view_if_needed()
        return frame.content_frame

    demo("checkbox").locator("label").click()
    expect(demo("checkbox").locator("input")).to_be_checked()
    for slug in ("socialdropdown", "collapsible-html"):
        component = demo(slug)
        component.locator("summary").press("Enter")
        expect(component.locator("details[open]")).to_be_visible()
    for slug in ("shadowbutton", "hoveranimation"):
        button = demo(slug).locator("button")
        button.click()
        expect(button).to_have_attribute("aria-pressed", "true")
    cards = demo("responsivecards")
    cards.locator("input").check()
    assert cards.locator(".cards").evaluate("el => el.offsetHeight > 100")
    for slug in ("lighthouseanimation", "loadinganimation", "rotatingborder"):
        component = demo(slug)
        component.locator(".pause input").check()
        assert component.locator("main").evaluate("""
            root => document.getAnimations().length > 0 &&
                    document.getAnimations().every(a => a.playState === 'paused')
        """)
    page.emulate_media(reduced_motion="reduce")
    expect(demo("lighthouseanimation").locator(".pause")).to_be_hidden()
    page.locator('a[href="/projects/#webcomponents"]').click()
    expect(page.locator("#webcomponents")).to_be_in_viewport()
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    if not (BUILD / "index.html").exists():
        raise SystemExit("Run python freeze.py first.")
    handler = partial(Handler, directory=str(BUILD))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as playwright:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            check_site(browser, f"http://127.0.0.1:{server.server_port}")
            check_projects(browser, f"http://127.0.0.1:{server.server_port}")
            check_interactive(browser, f"http://127.0.0.1:{server.server_port}")
            browser.close()
        finally:
            server.shutdown()
    print(f"Passed {len(PAGES) * len(SIZES)} layout checks and interaction tests.")
