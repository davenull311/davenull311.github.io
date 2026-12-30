# Dave Null · Software engineering portfolio

[Portfolio](https://davenull311.github.io/) · [Projects](https://davenull311.github.io/projects/#local-websites) · [Résumé](https://davenull311.github.io/static/resume.pdf)

A digital business card with a Smoky Mountains backdrop, a downloadable contact card and five interactive website demos. Flask renders the templates during development. Frozen-Flask turns them into ordinary HTML, CSS, scripts and assets for GitHub Pages. Visitors need no Python runtime or account.

[![Business card on desktop](docs/desktop.webp)](docs/desktop.webp)

<details>
<summary>See the phone layout</summary>

<img src="docs/mobile.webp" alt="Mobile card with portrait, links and compact navigation" width="320">

</details>

## Run the site

Use Python 3.12 or 3.13. The deployment workflow uses 3.13. From a terminal on macOS or Linux, run the following commands.

```sh
git clone https://github.com/davenull311/davenull311.github.io.git
cd davenull311.github.io
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run --debug
```

On Windows, use `py -3.13 -m venv .venv` and activate with `.\.venv\Scripts\Activate.ps1` in PowerShell. Open [the development server](http://127.0.0.1:5000/). Stop it with Ctrl+C.

## Check the published version

```sh
python -m unittest discover -s tests -v
python freeze.py
python -m http.server 8000 --bind 127.0.0.1 --directory build
```

Open [the static preview](http://127.0.0.1:8000/). Serve the directory over HTTP at the domain root so absolute paths in the demos work. Treat `build/` as disposable. Freezing removes stale files. Only source files belong in Git.

The tests freeze into a temporary directory and check links, anchors, navigation, legacy HTML bookmarks, demo paths and downloads. They use no external network services. For optional browser checks, run these commands after freezing.

```sh
python -m pip install playwright
python -m playwright install chromium
python tools/check_browser.py
```

Set `CHROMIUM_PATH` to an existing Chromium executable to skip the browser installation. The script starts its own loopback server. It checks six pages at seven widths, opens all five demos and returns to Projects, tests the theme and keyboard menu, exercises the terminal and verifies a script-free visit. Confirm actual phone, messaging and contact-import behavior on a device before publishing changes to the contact data.

## Where to edit

| Change | Source and behavior |
| --- | --- |
| Name, title, contact links and profiles | [config.py](config.py) supplies public values for the templates and contact download. Keep the formatted phone label and dialable number in sync. The structured surname and given name are in the vCard route. |
| Portrait | [app/static/images](app/static/images) retains the original JPG. The card uses a square 512 px WebP derivative. Replace both when updating the portrait. |
| Navigation and routes | [app/__init__.py](app/__init__.py) contains the application factory, navigation order and project list. Match each endpoint to its directory name. |
| Page copy and shared elements | [app/templates](app/templates) contains the base layout, interior page layout, shared macros and six pages. The home page uses a separate card inside the same navigation and footer. |
| Typography, color and breakpoints | [styles.css](app/static/css/styles.css) defines the palette, grid and phone layout. [terminal.css](app/static/css/terminal.css) loads only on Skills. |
| Skills and examples | [skills.json](app/static/skills.json) supplies the catalog. The browser reads the rendered entries, including multiword skill names. The terminal only matches text commands and never executes code. |
| Résumé | Replace [resume.pdf](app/static/resume.pdf) in place to keep existing links. Small screens get direct open and download actions. Larger screens also get an embedded preview. |
| Static build | [freeze.py](freeze.py) writes directory indexes plus copies for existing links such as `/about.html`. The original `legacy/` archive stays outside the export. |

The theme toggle stores only the selected color scheme in local storage. If storage is disabled, it still works until the next page load. Without JavaScript the navigation stays visible, and the skills catalog and project notes use native disclosure controls.

## Preserve project URLs

The five demos live in [app/static/local-websites/](app/static/local-websites/). Each is a standalone generated site with its own design and assets. All form submissions are simulated. Use sample data only.

| Demo | Directory under app/static/local-websites |
| --- | --- |
| Torque Ridge | `automotive/` |
| Bluebird Air | `home-services/` |
| Stone & Sedge | `contractors/` |
| Wagglewood | `appointments/` |
| Daybreak | `storefront/` |

Each directory has an `index.html` entry point and a `preview.jpg` thumbnail. Preserve the `local-websites` section ID because every demo links to `/projects#local-websites`. The server redirects the directory request to `/projects/` and the browser keeps the fragment.

To refresh these builds, first generate all five templates in the separate Local-Websites workspace using its demo settings. Then run `python tools/update_local_websites.py ../Local-Websites` from this repository. Review the diff for obsolete files before committing. The importer writes into the five existing directories and adds the return ribbon. Manual edits to generated pages will be overwritten.

For an additional project, create its own folder under `app/static/` and append a record to `PROJECTS`. Give it a unique `id`, title, description, tech stack, optional notes and a `folder` relative to the static root. The `demos` list contains tuples of subdirectory, display name and category. Supply an entry page and preview for each tuple. Add a path assertion in [tests/test_site.py](tests/test_site.py) for any new permanent URL.

## Publishing and assets

The [deployment workflow](.github/workflows/deploy.yml) publishes the frozen output to `gh-pages` on pushes to `main`. Review changes in a pull request before merging. After deployment, check a deep link, a demo return link and both downloads on the published domain.

The card uses Dave’s existing portrait and social icons, a generated illustration inspired by the Great Smoky Mountains and a local copy of Manrope from the home-services demo. Keep the [SIL Open Font License](app/static/fonts/OFL.txt) with the font.
