"""Build the static GitHub Pages site with the same links used in Flask."""

from pathlib import Path
from shutil import copyfile

from flask_frozen import Freezer

from app import NAVIGATION, create_app

BUILD = Path(__file__).resolve().parent / "build"


def build_site(destination=BUILD):
    """Freeze into a dedicated output directory, replacing stale generated files."""
    app = create_app()
    # Root-relative links work from the canonical directories, legacy .html
    # files and nested demo pages. This site is hosted at the domain root.
    app.config.update(FREEZER_DESTINATION=str(destination), FREEZER_REMOVE_EXTRA_FILES=True)
    Freezer(app).freeze()

    # Previous deployments renamed extensionless files to about.html, etc.
    # Preserve those bookmarks while serving /about/ from about/index.html.
    for endpoint, _ in NAVIGATION:
        if endpoint != "index":
            copyfile(destination / endpoint / "index.html", destination / f"{endpoint}.html")


if __name__ == "__main__":
    build_site()
    print(f"Portfolio built in {BUILD}")
