"""Render the same pages in the Flask preview and the GitHub Pages export."""

import json
from datetime import datetime, timezone
from pathlib import Path

from flask import Blueprint, Flask, Response, render_template

from config import Config

# Flask endpoint names double as keys for navigation and aria-current.
NAVIGATION = (
    ("index", "Home"),
    ("about", "About"),
    ("skills", "Skills"),
    ("projects", "Projects"),
    ("resume", "Resume"),
    ("contact", "Contact"),
)

# Folder names are part of the public URL. The imported demos also link back
# to /projects#local-websites, so keep the section id stable across redesigns.
PROJECTS = [
    {
        "id": "puzzle",
        "title": "Puzzle",
        "description": "Piece together a photograph or turn your live camera feed into a jigsaw.",
        "tech_stack": ["JavaScript", "Canvas", "MediaDevices"],
        "notes": "Each pair of neighbors shares one curved edge. The board remembers placed "
                 "pieces by position, so rotating a phone keeps the game intact.",
        "entry": "puzzle.html",
        "action": "Play Puzzle",
    },
    {
        "id": "webcomponents",
        "title": "Web Components",
        "description": "Try nine interactive examples, from an animated checkbox to a lighthouse at dusk.",
        "tech_stack": ["HTML", "CSS", "JavaScript"],
        "notes": "Each example runs in its own document so its styles stay independent. "
                 "Open a demo on its own or follow the links to its HTML and CSS.",
        "entry": "index.html",
        "action": "Explore components",
    },
    {
        "id": "local-websites",
        "title": "Local Business Websites",
        "description": (
            "I built five sites with one shared TypeScript library. Try a service "
            "request, compare landscaping projects or plan a stay for your dog. "
            "The businesses are fictional and all requests are simulated."
        ),
        "tech_stack": ["TypeScript", "HTML & CSS", "Playwright", "GitHub Actions"],
        "notes": (
            "Each site has its own configuration, design and Git history. "
            "The shared library validates the content and generates static pages. "
            "All five demos run entirely in your browser."
        ),
        "folder": "local-websites",
        "demos": [
            ("automotive", "Torque Ridge", "Diesel & auto repair"),
            ("home-services", "Bluebird Air", "Heating & cooling"),
            ("contractors", "Stone & Sedge", "Landscape design"),
            ("appointments", "Wagglewood", "Dog care & boarding"),
            ("storefront", "Daybreak", "Coffee & bakery"),
        ],
    },
]


def create_app():
    """Create a preview app with directory routes that freeze to index.html."""
    app = Flask(__name__)
    app.config.from_object(Config)
    app.jinja_env.globals.update(navigation=NAVIGATION, year=datetime.now(timezone.utc).year)

    # Mount only the two public demo folders. Frozen-Flask discovers each
    # blueprint's static files, so preview and export use the same source.
    legacy = Path(app.root_path).parent / "legacy"
    for name in ("puzzle", "webcomponents"):
        app.register_blueprint(Blueprint(
            name, __name__,
            static_folder=str(legacy / name),
            static_url_path=f"/legacy/{name}",
        ))

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/about/")
    def about():
        return render_template("about.html")

    @app.get("/skills/")
    def skills():
        # Render the catalog at build time. The optional terminal reads the
        # rendered entries, so it never races a second HTTP request.
        catalog = Path(app.static_folder, "skills.json")
        return render_template("skills.html", skills=json.loads(catalog.read_text("utf-8"))["skills"])

    @app.get("/projects/")
    def projects():
        return render_template("projects.html", projects=PROJECTS)

    @app.get("/resume/")
    def resume():
        return render_template("resume.html")

    @app.get("/contact/")
    def contact():
        return render_template("contact.html")

    @app.get("/contact/dave-null.vcf")
    def vcard():
        """Ship a static contact file using the same details as the front of the card."""
        details = app.config
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            "N:Null;Dave;;;",
            f"FN:{details['NAME']}",
            f"TITLE:{details['ROLE']}",
            f"TEL;TYPE=CELL:{details['PHONE']}",
            f"EMAIL;TYPE=INTERNET,PREF:{details['EMAIL']}",
            f"URL:{details['SITE_URL']}",
            "END:VCARD",
        ]
        return Response("\r\n".join(lines) + "\r\n", mimetype="text/vcard")

    return app
