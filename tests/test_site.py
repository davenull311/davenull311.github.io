"""Exercise the exported files, including links that Flask never handles in production."""

import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit

from app import NAVIGATION, create_app
from config import Config
from freeze import build_site


class Document(HTMLParser):
    """Collect link targets and fragment IDs without a browser dependency."""

    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = set()
        self.current = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        if attributes.get("aria-current") == "page":
            self.current.append(attributes.get("href"))
        for key in ("src", "href", "data" if tag == "object" else "poster"):
            if attributes.get(key):
                self.links.append(attributes[key])


class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Never overwrite someone's local build when running the test suite.
        output = TemporaryDirectory()
        cls.addClassCleanup(output.cleanup)
        cls.root = Path(output.name)
        build_site(cls.root)
        cls.pages = {path: Document(path) for path in cls.root.rglob("*.html")}

    def test_preview_and_bookmarks(self):
        client = create_app().test_client()
        for endpoint, _ in NAVIGATION:
            route = "/" if endpoint == "index" else f"/{endpoint}/"
            page = self.root / route.strip("/") / "index.html"
            with self.subTest(route=route):
                self.assertEqual(self.pages[page].current, [route])
                self.assertEqual(client.get(route).status_code, 200)
                if endpoint != "index":
                    self.assertEqual(client.get(route.rstrip("/"), follow_redirects=True).status_code, 200)
                    self.assertEqual(page.read_bytes(), (self.root / f"{endpoint}.html").read_bytes())

    def test_internal_links_and_fragments(self):
        # Resolve links relative to each actual filename, including the nested
        # generated demos. Directory redirects preserve their fragment.
        for source, document in self.pages.items():
            base = "/" + source.relative_to(self.root).as_posix()
            for link in document.links:
                url = urlsplit(urljoin(base, link))
                if url.scheme or url.netloc:
                    continue
                target = self.root / unquote(url.path).lstrip("/")
                if target.is_dir():
                    target /= "index.html"
                with self.subTest(source=base, link=link):
                    self.assertTrue(target.is_file(), f"Missing {target}")
                    if url.fragment and target in self.pages:
                        self.assertIn(unquote(url.fragment), self.pages[target].ids)

    def test_public_demo_paths(self):
        # Independent of PROJECTS so an accidental change to the catalog fails.
        showcase = self.pages[self.root / "projects/index.html"]
        self.assertIn("local-websites", showcase.ids)
        for slug in ("automotive", "home-services", "contractors", "appointments", "storefront"):
            folder = f"/static/local-websites/{slug}/"
            self.assertIn(folder + "index.html", showcase.links)
            self.assertIn(folder + "preview.jpg", showcase.links)
            for path in (self.root / folder.lstrip("/")).glob("*.html"):
                self.assertIn("/projects#local-websites", self.pages[path].links)

    def test_downloads(self):
        card = (self.root / "contact/dave-null.vcf").read_bytes()
        self.assertTrue(card.endswith(b"END:VCARD\r\n"))
        self.assertIn(Config.PHONE.encode(), card)
        self.assertIn(Config.EMAIL.encode(), card)
        self.assertTrue((self.root / "static/resume.pdf").read_bytes().startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()
