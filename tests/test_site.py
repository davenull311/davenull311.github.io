"""Exercise the exported files, including links that Flask never handles in production."""

import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit

from app import NAVIGATION, create_app
from app.projects import PROJECTS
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

    def test_wordmark(self):
        """Ensure the main and standalone headers share one vector asset."""
        logo = "/static/icons/wordmark.svg"
        routes = ["/", "/projects/infrastructure/", "/legacy/puzzle/puzzle.html",
                  "/legacy/webcomponents/index.html"]
        for route in routes:
            path = self.root / route.lstrip("/")
            document = self.pages[path / "index.html" if path.is_dir() else path]
            with self.subTest(route=route):
                self.assertEqual([urljoin(route, link) for link in document.links].count(logo), 1)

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

    def test_interactive_projects(self):
        """Check both launch links and every file used outside the HTML markup."""
        projects = self.pages[self.root / "projects/index.html"]
        for name, entry in (("puzzle", "puzzle.html"), ("webcomponents", "index.html")):
            path = f"legacy/{name}/{entry}"
            self.assertIn("/" + path, projects.links)
            self.assertIn(f"/projects/#{name}", self.pages[self.root / path].links)
        for asset in ("pieces.js", "sounds/click.wav", "sounds/win.wav"):
            self.assertTrue((self.root / "legacy/puzzle" / asset).is_file())
        self.assertFalse((self.root / "legacy/index.html").exists())

    def test_component_sources(self):
        """Source links must point to tracked examples in the published layout."""
        gallery = self.pages[self.root / "legacy/webcomponents/index.html"]
        examples = sorted((self.root / "legacy/webcomponents").glob("*/*.html"))
        self.assertEqual(len(examples), 9)
        for demo in examples:
            relative = demo.relative_to(self.root / "legacy/webcomponents").as_posix()
            # Each demo has one preview and one standalone link.
            self.assertEqual(gallery.links.count(relative), 2)
            for path in (demo, demo.with_suffix(".css")):
                source = path.relative_to(self.root).as_posix()
                self.assertIn(f"{Config.REPOSITORY}/blob/main/{source}", gallery.links)
                self.assertEqual(path.read_bytes(), (Path(__file__).resolve().parents[1] / source).read_bytes())

    def test_catalog(self):
        """Protect external destinations, filter metadata and default ordering."""
        projects = self.pages[self.root / "projects/index.html"]
        ids = [item["id"] for item in PROJECTS]
        self.assertEqual(ids[0], "local-websites")
        self.assertEqual(len(ids), len(set(ids)))
        for item in PROJECTS:
            self.assertIn(item["id"], projects.ids)
            self.assertTrue(item["category"] and item["tech_stack"])
            targets = ("repository", "entry", "endpoint", "demos")
            self.assertEqual(sum(key in item for key in targets), 1)
        for repo in ("GenAI_RAG", "image-recognition-app", "SeaPort"):
            self.assertIn("https://github.com/davenull311/" + repo, projects.links)

    def test_architecture_and_experience(self):
        route = "/projects/infrastructure/"
        for page in ("projects", "resume", "about"):
            self.assertIn(route, self.pages[self.root / page / "index.html"].links)
        diagram = self.pages[self.root / "projects/infrastructure/index.html"]
        self.assertIn("/projects/#infrastructure", diagram.links)
        self.assertTrue({"launch", "read", "workers", "scenario"} <= diagram.ids)
        self.assertEqual(diagram.current, ["/projects/"])
        for page in ("about", "resume"):
            html = (self.root / page / "index.html").read_text(encoding="utf-8")
            self.assertIn("Oak Ridge National Laboratory", html)
            self.assertIn("Research Computing", html)

    def test_downloads(self):
        card = (self.root / "contact/dave-null.vcf").read_bytes()
        self.assertTrue(card.endswith(b"END:VCARD\r\n"))
        self.assertIn(Config.PHONE.encode(), card)
        self.assertIn(Config.EMAIL.encode(), card)
        self.assertTrue((self.root / "static/resume.pdf").read_bytes().startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()
