"""Render the same pages in the Flask preview and the GitHub Pages export."""

import json
from datetime import datetime, timezone
from pathlib import Path

from flask import Blueprint, Flask, Response, render_template

from config import Config

from .architecture import PATHS
from .projects import PROJECTS

# Flask endpoint names double as keys for navigation and aria-current.
NAVIGATION = (
    ("index", "Home"),
    ("about", "About"),
    ("skills", "Skills"),
    ("projects", "Projects"),
    ("resume", "Resume"),
    ("contact", "Contact"),
)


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
        categories = {project["category"] for project in PROJECTS}
        technologies = {tech for project in PROJECTS for tech in project["tech_stack"]}
        return render_template(
            "projects.html", projects=PROJECTS,
            categories=sorted(categories), technologies=sorted(technologies, key=str.casefold),
        )

    @app.get("/projects/infrastructure/")
    def infrastructure():
        return render_template("infrastructure.html", paths=PATHS)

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
