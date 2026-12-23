#!/usr/bin/env python3
"""Build the static site from src/data/*.yml and src/templates/*.html.

Usage (from the repository root):
    pip install -r src/requirements.txt
    python3 src/build.py          # writes index.html, the section pages, 404.html, sitemap.xml

The generated HTML files are committed to the repository: GitHub Pages serves them as they are
(.nojekyll turns off GitHub's own Jekyll build).
"""
import datetime
import hashlib
import json
import pathlib
import sys

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DATA = SRC / "data"
IMG = ROOT / "assets" / "img"

errors = []


def load(name):
    with open(DATA / f"{name}.yml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


# ---------- data ----------
site = load("site")
news = load("news")
research = load("research")
pubs = load("publications")
teaching = load("teaching")
projects = load("projects")
outreach = load("outreach")
book = load("book")
archive = load("archive")
metrics = load("metrics")

# Publications: check fields, sort by year (stable, so the order inside a year is kept).
for i, p in enumerate(pubs):
    for field in ("year", "title", "authors", "venue"):
        if not p.get(field):
            errors.append(f"publications.yml item {i + 1}: missing '{field}'")
    p.setdefault("type", "article")
    if p["type"] not in ("article", "chapter"):
        errors.append(f"publications.yml '{p.get('title')}': type must be article or chapter")
    if p.get("doi", "").startswith("http"):
        p["doi"] = p["doi"].split("doi.org/")[-1]
pubs.sort(key=lambda p: -int(p.get("year") or 0))
home_pubs = sorted([p for p in pubs if p.get("home")], key=lambda p: p["home"])
groups = [
    {"id": "articles", "label": "Journal articles", "entries": [p for p in pubs if p["type"] == "article"]},
    {"id": "chapters", "label": "Book chapters", "entries": [p for p in pubs if p["type"] == "chapter"]},
]
groups = [g for g in groups if g["entries"]]
years = []
for p in pubs:
    if not years or years[-1]["year"] != p["year"]:
        years.append({"year": p["year"], "entries": []})
    years[-1]["entries"].append(p)
for i, line in enumerate(research["lines"], start=1):
    line["n"] = i
    line["count"] = sum(1 for p in pubs if i in (p.get("lines") or []))
filters = [{"key": "all", "label": "All", "count": len(pubs)}]
filters += [{"key": str(l["n"]), "label": l.get("short") or l["title"], "count": l["count"]} for l in research["lines"]]
filters.append({"key": "chapter", "label": "Book chapters", "count": sum(1 for p in pubs if p["type"] == "chapter")})

news_cards = [n for n in news if n.get("image")][:4]
news_rows = [n for n in news if n not in news_cards][:4]

# Image sizes (for width/height attributes) and a check that every image exists.
img = {}
used = {site["portrait"], archive["image"], outreach["feature"]["image"]}
used |= {n["image"] for n in news_cards}
used |= {r["image"] for r in outreach["rows"] if r.get("image")}
for name in sorted(used):
    path = IMG / name
    if not path.exists():
        errors.append(f"image not found: assets/img/{name}")
        continue
    with Image.open(path) as im:
        img[name] = {"w": im.width, "h": im.height}

if errors:
    print("Build stopped:\n  " + "\n  ".join(errors))
    sys.exit(1)


# ---------- helpers ----------
def highlight(authors):
    """Bold the site owner's name in an author list."""
    safe = str(escape(authors))
    for form in ("A. Carrascal-Incera", "Carrascal-Incera"):
        if form in safe:
            return Markup(safe.replace(form, f"<strong>{form}</strong>", 1))
    return Markup(safe)


def codelink(value):
    value = str(value)
    if value.startswith("10."):
        return "https://doi.org/" + value
    return value


def matrix_svg():
    # Decorative input–output "matrix": strong diagonal, weaker off-diagonal links.
    ops = [
        [0.95, 0.25, 0.12, 0.4, 0.1, 0.2], [0.3, 0.85, 0.35, 0.1, 0.18, 0.08],
        [0.12, 0.45, 0.9, 0.3, 0.12, 0.22], [0.2, 0.1, 0.4, 0.8, 0.35, 0.1],
        [0.08, 0.22, 0.1, 0.45, 0.9, 0.3], [0.25, 0.1, 0.2, 0.12, 0.4, 0.85],
    ]
    rects = "".join(
        f'<rect x="{c * 54}" y="{r * 54}" width="48" height="48" rx="6" fill-opacity="{o}"/>'
        for r, row in enumerate(ops) for c, o in enumerate(row)
    )
    return f'<svg viewBox="0 0 318 318" width="380" height="380"><g fill="#8EC1EA">{rects}</g></svg>'


person = {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": site["name"],
    "url": site["url"] + "/",
    "image": f"{site['url']}/assets/img/{site['portrait']}",
    "email": "mailto:" + site["email"],
    "jobTitle": "Associate Professor of Economics",
    "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Oviedo"},
    "sameAs": [p["url"] for p in site["profiles"]],
    "knowsAbout": ["Regional economics", "Input–output analysis", "Interregional inequality",
                   "Income distribution", "Multisectoral analysis"],
}

nav = [
    {"key": "research", "text": "Research", "href": "/research/"},
    {"key": "publications", "text": "Publications", "href": "/publications/"},
    {"key": "projects", "text": "Projects", "href": "/projects/"},
    {"key": "teaching", "text": "Teaching", "href": "/teaching/"},
    {"key": "outreach", "text": "Outreach", "href": "/outreach/"},
]
if site.get("cv"):
    nav.append({"key": "cv", "text": "CV", "href": site["cv"]})
nav.append({"key": "contact", "text": "Contact", "href": "#contact"})

css = (ROOT / "assets" / "css" / "site.css").read_bytes()
common = {
    "site": site, "nav": nav, "img": img, "year": datetime.date.today().year,
    "version": hashlib.sha1(css).hexdigest()[:8],
}

env = Environment(loader=FileSystemLoader(SRC / "templates"), autoescape=True,
                  undefined=StrictUndefined, trim_blocks=False, lstrip_blocks=False)
env.filters["highlight"] = highlight
env.filters["codelink"] = codelink


class Loose(dict):
    """Lets templates ask for optional fields (p.doi, n.focus …) that are not in the YAML."""
    def __getattr__(self, key):
        value = self.get(key)
        return wrap(value)


def wrap(value):
    if isinstance(value, dict):
        return Loose({k: wrap(v) for k, v in value.items()})
    if isinstance(value, list):
        return [wrap(v) for v in value]
    return value


def render(template, out, path, current=None, **ctx):
    html = env.get_template(template).render(path=path, current=current, **wrap(common), **wrap(ctx))
    target = ROOT / out
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print(f"  wrote {out}")


print("Building site …")
render("index.html", "index.html", "/", current="home",
       news_cards=news_cards, news_rows=news_rows,
       person_json=json.dumps(person, ensure_ascii=False))
render("research.html", "research/index.html", "/research/", current="research",
       research=research, home_pubs=home_pubs, pub_count=len(pubs))
render("publications.html", "publications/index.html", "/publications/", current="publications",
       groups=groups, years=years, filters=filters, metrics=metrics, pub_count=len(pubs))
render("teaching.html", "teaching/index.html", "/teaching/", current="teaching", teaching=teaching)
# The online book is not published for now: it will be its own repository, linked from Teaching.
# (src/templates/book.html and src/data/book.yml are kept as drafts.)
render("projects.html", "projects/index.html", "/projects/", current="projects", projects=projects)
render("outreach.html", "outreach/index.html", "/outreach/", current="outreach", outreach=outreach,
       archive=archive)
render("404.html", "404.html", "/404.html")

today = datetime.date.today().isoformat()
urls = ["/", "/research/", "/publications/", "/projects/", "/teaching/", "/outreach/"]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sitemap += [f"  <url><loc>{site['url']}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
sitemap.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site['url']}/sitemap.xml\n",
                                 encoding="utf-8")
print("  wrote sitemap.xml, robots.txt")
print(f"Done: {len(pubs)} publications, {len(news)} news items.")
