# /dave/null · Research computing and software engineering

[Portfolio](https://davenull311.github.io/) · [Projects](https://davenull311.github.io/projects/#local-websites) · [Résumé](https://davenull311.github.io/static/resume.pdf)

My digital business card connects my work in research computing with projects in AI, simulation and web development. Explore the [project catalog](https://davenull311.github.io/projects/) or [trace a workload through a sample research cloud](https://davenull311.github.io/projects/infrastructure/). Flask renders the templates during development. Frozen-Flask turns them into ordinary HTML, CSS, scripts and assets for GitHub Pages. Visitors need no Python runtime or account.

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

Set `CHROMIUM_PATH` to an existing Chromium executable to skip the browser installation. The script starts its own loopback server. It checks seven pages at seven widths, tests category and technology filters, verifies the capacity model and both architecture diagrams, opens all five business demos, tests the theme and keyboard menu, exercises the terminal and verifies a script-free visit. It also completes a puzzle with drag, touch and keyboard input, tests camera denial and a synthetic video stream, and exercises the gallery filters and all nine examples. Use a physical camera and phone for final device checks. Confirm actual phone, messaging and contact-import behavior on a device before publishing changes to the contact data.

## Where to edit

| Change | Source and behavior |
| --- | --- |
| Name, title, contact links and profiles | [config.py](config.py) supplies public values for the templates and contact download. Keep the formatted phone label and dialable number in sync. The structured surname and given name are in the vCard route. |
| Work history | Edit [experience.html](app/templates/experience.html) once to update About and the web résumé. The downloadable PDF is maintained separately. |
| Projects | [projects.py](app/projects.py) defines the display order, links, categories and technology badges. |
| Header logo | [wordmark.svg](app/static/icons/wordmark.svg) contains Manrope ExtraBold outlines and blue slashes as one image. Keep its 5∶1 aspect ratio and match its two palettes to [theme.css](app/static/css/theme.css). See the [light](docs/header-light.png) and [dark](docs/header-dark.png) previews. |
| Portrait | [app/static/images](app/static/images) retains the original JPG. The card uses a square 512 px WebP derivative. Replace both when updating the portrait. |
| Navigation and routes | [app/__init__.py](app/__init__.py) contains the application factory and navigation order. Match each endpoint to its directory name. |
| Page copy and shared elements | [app/templates](app/templates) contains the base layout, interior page layout, shared macros and six pages. The home page uses a separate card inside the same navigation and footer. |
| Typography, color and breakpoints | [styles.css](app/static/css/styles.css) defines the palette, grid and phone layout. [terminal.css](app/static/css/terminal.css) loads only on Skills. |
| Skills and examples | [skills.json](app/static/skills.json) supplies the catalog. The browser reads the rendered entries, including multiword skill names. The terminal only matches text commands and never executes code. |
| Résumé | Replace [resume.pdf](app/static/resume.pdf) in place to keep existing links. Small screens get direct open and download actions. Larger screens also get an embedded preview. |
| Static build | [freeze.py](freeze.py) writes directory indexes plus copies for existing links such as `/about.html`. Two Flask blueprints publish only `legacy/puzzle/` and `legacy/webcomponents/`. Everything inside those folders becomes public. Keep documentation and tests outside them. |

The theme toggle stores only the selected color scheme in local storage. If storage is disabled, it still works until the next page load. Without JavaScript the navigation stays visible, and the skills catalog and project notes use native disclosure controls.

The project pages share [theme.css](app/static/css/theme.css) and [theme.js](app/static/js/theme.js) with the portfolio. [lab.css](app/static/css/lab.css) contains the smaller demo header and controls. Both pages honor the portfolio’s saved color scheme. Individual component previews keep their own palettes.

## Explore the catalog

[Projects preview](docs/projects.webp) · [Dark filters](docs/filters-dark.png) · [Mobile filters](docs/filters-mobile.png) · [Architecture preview](docs/architecture.webp)

The default order follows [PROJECTS](app/projects.py), with **Local Business Websites** first. The catalog links directly to the public repositories for [GenAI RAG](https://github.com/davenull311/GenAI_RAG), [Image Recognition](https://github.com/davenull311/image-recognition-app) and [SeaPort](https://github.com/davenull311/SeaPort). Each repository explains how to run the software locally. The portfolio itself runs only static browser demos.

Category and technology selections apply together. Try [Python projects](https://davenull311.github.io/projects/?tech=Python) or [Java simulations](https://davenull311.github.io/projects/?category=Simulation&tech=Java). Selections are stored in the URL, so you can copy a filtered link. Clear filters to restore every project. A direct project fragment such as `#puzzle` takes priority over conflicting filters. If scripts are blocked, all seven entries and their links remain available.

### Research cloud

[Launch the example](https://davenull311.github.io/projects/infrastructure/). Choose a path, then select a node or use **Next step**. Each stage pairs an explanation with a diagnostic question. The architecture is a fictional teaching example. It contains no employer topology, operational telemetry or connections to a running cloud.

- [architecture.py](app/architecture.py) describes a VM launch and a dataset read. [The template](app/templates/infrastructure.html) renders the complete walkthroughs before JavaScript selects individual steps.
- [infrastructure.js](app/static/js/infrastructure.js) estimates aggregate throughput as the smallest of worker demand, compute capacity, network capacity and storage capacity. Each worker requests 100 MB/s. With 16 workers and the shared storage scenario, demand reaches 1,600 MB/s and storage limits throughput to 1,000 MB/s. The estimated rate per worker is 62.5 MB/s.
- The numbers are illustrative. Real applications depend on additional factors such as cache behavior and latency. The example links to the [Nova scheduler](https://docs.openstack.org/nova/latest/admin/scheduling.html) and [Ceph block device](https://docs.ceph.com/en/latest/rbd/rbd-openstack/) documentation.

## Play Puzzle

Open [Puzzle](https://davenull311.github.io/legacy/puzzle/puzzle.html) from Projects. A photo loads immediately. Choose **New game** to switch pictures, select an image on your device or opt in to a live camera. The four original difficulty settings use 3 × 3, 5 × 5, 10 × 10 and 20 × 20 boards. The largest sizes work best on a larger screen.

- Drag a piece into place, or tap a piece and tap its destination. The timer starts on the first selection. The tray pages through three pieces on compact screens and nine on larger screens.
- With a keyboard, tab to a piece, press Enter or Space, move with the arrow keys and press Enter to place it. Escape clears a selection. **Hint** highlights the destination and announces its row and column.
- Switch **Guide** off to hide the reference picture. **Sound** enables the original placement and victory effects.
- Choose **Stop camera** to freeze the last frame and continue. The game also releases the stream when you finish, replace the puzzle or leave the page. Camera mode needs permission and a secure context such as HTTPS or localhost. Cancel a denied request to return to the previous puzzle.

The browser draws a centered square crop. Photos, video and scores stay in memory for the game. The code does not upload them. The four sample pictures reuse the local dog care, landscaping, coffee and auto repair cover images. Keep their paths intact when refreshing the business demos.

### How the board works

[pieces.js](legacy/puzzle/pieces.js) builds one path per piece in a unit square. Each interior seam is defined once, then traversed in reverse by the adjacent piece. A second path translates the shape into its solved position. The drawing code caches compound paths for solved cells and open seams, and reuses a single square frame across the board and visible thumbnails.

[puzzle.js](legacy/puzzle/puzzle.js) keeps the solution in row order and shuffles only the remaining IDs. A move removes one ID, updates the drawing paths and refreshes the tray. Pointer capture keeps drags active outside the tray. A layer of native buttons provides keyboard targets with one tab stop for the whole board. A responsive layout change never rebuilds the solution. Keep the breakpoint in [puzzleStyle.css](legacy/puzzle/puzzleStyle.css) and the matching media query in the script together.

A new game takes over only after the image decodes or the muted video starts playing. The pending request is checked again after each asynchronous load so an abandoned camera prompt cannot replace the current game. To check this manually, cancel a request before granting permission and confirm that the device stops and the existing board stays playable.

## Explore Web Components

[Open the gallery](https://davenull311.github.io/legacy/webcomponents/index.html) to try nine standalone HTML and CSS examples. These small examples use native elements and a little JavaScript. They require no custom element registration. Each preview has its own document, so a rule for one component cannot change a neighbor. **Open demo** shows the full example. **HTML** and **CSS** link to its exact source files on the main branch. The two button examples include their event handlers in the HTML.

| Demo | What to inspect |
| --- | --- |
| [Lighthouse](legacy/webcomponents/lighthouseanimation/lighthouseanimation.html) | An inline SVG replaces missing artwork. The light rotates around the lantern while wave layers move in opposite directions. |
| [Animated checkbox](legacy/webcomponents/checkbox/checkbox.html) | A native labeled checkbox drives a border transition and remains available in forced colors. |
| [Responsive cards](legacy/webcomponents/responsivecards/responsivecards.html) | An intrinsic CSS grid responds to the container. Narrow the frame to force wrapping. |
| [Social dropdown](legacy/webcomponents/socialdropdown/socialdropdown.html) | Native disclosure keeps profile links usable with a keyboard or touch. |
| [Rotating border](legacy/webcomponents/rotatingborder/rotatingborder.html) | A pseudo-element rotates without moving the wordmark. |
| [Expanding button](legacy/webcomponents/hoveranimation/hoveranimation.html) | Hover and focus preview the fill. Pressing the button pins it. |
| [Bouncing loader](legacy/webcomponents/loadinganimation/loadinganimation.html) | Three delayed animations share one set of keyframes. |
| [Collapsible text](legacy/webcomponents/collapsible-html/collapsible-html.html) | The browser manages the expanded state without scripting. |
| [Shadow button](legacy/webcomponents/shadowbutton/shadowbutton.html) | The button and shadow use opposite transforms to suggest depth. |

### Add or reuse a component

1. Create a folder and matching HTML and CSS filenames under [legacy/webcomponents](legacy/webcomponents/). Start from the closest example. [demo.css](legacy/webcomponents/demo.css) provides the stage, focus treatment, pause controls and reduced-motion rules. Include that file when copying a demo.
2. Add an article to [index.html](legacy/webcomponents/index.html) with a unique ID, category, descriptive iframe title, short interaction prompt, standalone link and both GitHub file links. Keep the links in the HTML so the gallery remains browsable without scripts.
3. For a repeating animation, include the pause checkbox and check reduced motion. For a new category, add a filter button whose label matches the article's category. [gallery.js](legacy/webcomponents/gallery.js) toggles visibility without discarding each demo's state.
4. Update the expected counts in [the export tests](tests/test_site.py) and [the browser checks](tools/check_browser.py). Rebuild and test both the embedded and standalone views.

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

To add a project, append an entry to [projects.py](app/projects.py) with a stable `id`, `title`, `description`, `category`, `tech_stack` list and optional `notes`. Choose exactly one destination type.

| Key | Destination |
| --- | --- |
| `repository` | A full GitHub repository URL. |
| `endpoint` | A Flask endpoint such as `infrastructure`. Include an `action` label. |
| `entry` | A file served by a registered blueprint named after the project ID. Include an `action` label. |
| `demos` | A collection with a `folder` under `app/static/` and tuples of subdirectory, display name and category. Supply an entry page and preview for each tuple. |

Filters populate from the catalog. Preserve capitalization to avoid duplicate options. Add permanent path assertions in [tests/test_site.py](tests/test_site.py) and update the expected catalog count in [check_browser.py](tools/check_browser.py).

## Publishing and assets

The [deployment workflow](.github/workflows/deploy.yml) publishes the frozen output to `gh-pages` on pushes to `main`. Review changes in a pull request before merging. After deployment, check a deep link, a demo return link and both downloads on the published domain.

The card uses Dave’s existing portrait and social icons, a generated illustration inspired by the Great Smoky Mountains and a local copy of Manrope from the home-services demo. Keep the [SIL Open Font License](app/static/fonts/OFL.txt) with the font.
