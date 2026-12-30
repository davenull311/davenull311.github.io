"""Import a trusted, locally built Local-Websites release. Run before committing.

Usage: python tools/update_local_websites.py ../Local-Websites
No template source or .git directories belong inside the public static tree.
"""
from pathlib import Path
import re
import shutil
import sys

TARGET = Path(__file__).resolve().parents[1] / "app/static/local-websites"
INDUSTRIES = ("automotive", "home-services", "contractors", "appointments", "storefront")


def prepare_page(html):
    """Drop standalone deployment metadata and make demo status visible immediately."""
    if 'content="noindex,nofollow"' not in html or 'Portfolio demo' not in html:
        raise ValueError("Expected a fictional demo build with indexing disabled")
    if re.search(r'<a [^>]*href="(?:https?:|tel:|sms:|mailto:)|data-analytics=', html):
        raise ValueError("Live integration found. Build with npm run build.")
    # Standalone URLs and LocalBusiness data would point at a different publication.
    html = re.sub(r'<link rel="canonical"[^>]*>', '', html)
    html = re.sub(r'<script type="application/ld\+json">.*?</script>', '', html, flags=re.S)
    return html.replace('<header>', (
        '<div class="demo-ribbon"><a href="/projects#local-websites">'
        '← Dave Null · Projects</a><span>Demo · Use sample data only</span></div><header>'
    ), 1)


def export_site(source, slug):
    site = source / ("template-" + slug)
    dist = site / "dist"
    if not (dist / "index.html").is_file():
        raise FileNotFoundError(f"Build the demo in {site} first")
    target = TARGET / slug
    target.mkdir(parents=True, exist_ok=True)
    for page in dist.glob("*.html"):
        (target / page.name).write_text(prepare_page(page.read_text(encoding="utf-8")), encoding="utf-8")
    shutil.copyfile(dist / "browser.js", target / "browser.js")
    for asset in (dist / "assets").iterdir():
        if asset.suffix in (".woff2", ".svg", ".webp") or asset.name == "OFL.txt":
            (target / "assets").mkdir(exist_ok=True)
            destination = target / "assets" / asset.name
            if asset.name == "OFL.txt":
                lines = asset.read_text(encoding="utf-8").splitlines()
                destination.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8")
            else:
                shutil.copyfile(asset, destination)
    ribbon = """
.demo-ribbon{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;
padding:0 6%;background:#222;color:#fff;font:600 13px/1.4 Arial,sans-serif}
.demo-ribbon a{display:inline-flex;align-items:center;min-height:44px;color:#ffdc72}
.demo-ribbon span{padding:6px 0}
@media(max-width:500px){.demo-ribbon{font-size:12px;padding:0 4%}}
"""
    css = (dist / "site.css").read_text(encoding="utf-8")
    (target / "site.css").write_text(css + ribbon, encoding="utf-8")
    shutil.copyfile(site / "docs/screens/1440.jpg", target / "preview.jpg")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass the extracted Local-Websites directory containing the five templates.")
    for name in INDUSTRIES:
        export_site(Path(sys.argv[1]).resolve(), name)
        print(f"Updated {name}")
    print("Review git status for obsolete files before publishing.")
