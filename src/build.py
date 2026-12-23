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

css = (ROOT / "assets" / "css" / "site.css").read_bytes()
i18n = load("i18n")
common = {"img": img, "year": datetime.date.today().year, "version": hashlib.sha1(css).hexdigest()[:8]}


def localize(value, lang):
    """Spanish version of a data structure: a key ending in _es replaces the key without it."""
    if lang == "en":
        return value
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if k.endswith("_es"):
                continue
            out[k] = localize(value.get(k + "_es", v), lang)
        return out
    if isinstance(value, list):
        return [localize(v, lang) for v in value]
    return value


def make_nav(lang, pre, t):
    items = [{"key": k, "text": t["nav"][k], "href": f"{pre}/{k}/"}
             for k in ("research", "publications", "projects", "teaching", "outreach")]
    if site.get("cv"):
        items.append({"key": "cv", "text": t["nav"]["cv"], "href": site["cv"]})
    items.append({"key": "contact", "text": t["nav"]["contact"], "href": "#contact"})
    return items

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


PAGES = [  # (template, folder, nav key)
    ("index.html", "", "home"), ("research.html", "research", "research"),
    ("publications.html", "publications", "publications"), ("projects.html", "projects", "projects"),
    ("teaching.html", "teaching", "teaching"), ("outreach.html", "outreach", "outreach"),
]

print("Building site …")
for lang, pre in (("en", ""), ("es", "/es")):
    t = i18n[lang]
    L = lambda value: localize(value, lang)  # noqa: E731
    lsite = L(site)
    lresearch = L(research)
    lfilters = [{"key": "all", "label": t["filter_all"], "count": len(pubs)}]
    lfilters += [{"key": str(l["n"]), "label": l.get("short") or l["title"], "count": l["count"]}
                 for l in lresearch["lines"]]
    lfilters.append({"key": "chapter", "label": t["filter_chapters"],
                     "count": sum(1 for p in pubs if p["type"] == "chapter")})
    def lpub(p):
        """Spanish pages: titles and journals stay in English; only the joining words change."""
        p = L(p)
        if lang == "es":
            p = dict(p)
            p["authors"] = p["authors"].replace(" and ", " y ")
            if p.get("home_authors"):
                p["home_authors"] = p["home_authors"].replace("with ", "con ", 1).replace(" and ", " y ")
            if p["venue"].startswith("In "):
                p["venue"] = "En " + p["venue"][3:]
        return p
    lyears = [{"year": y["year"], "entries": [lpub(p) for p in y["entries"]]} for y in years]
    data = {
        "home": dict(news_cards=L(news_cards), news_rows=L(news_rows),
                     person_json=json.dumps(person, ensure_ascii=False)),
        "research": dict(research=lresearch, home_pubs=[lpub(p) for p in home_pubs], pub_count=len(pubs)),
        "publications": dict(years=lyears, filters=lfilters, metrics=L(metrics), pub_count=len(pubs)),
        "projects": dict(projects=L(projects)),
        "teaching": dict(teaching=L(teaching)),
        "outreach": dict(outreach=L(outreach), archive=L(archive)),
    }
    other_pre = "/es" if lang == "en" else ""
    for template, folder, key in PAGES:
        path = f"{pre}/{folder + '/' if folder else ''}"
        alt_path = f"{other_pre}/{folder + '/' if folder else ''}"
        out = (f"{pre[1:]}/" if pre else "") + (f"{folder}/" if folder else "") + "index.html"
        render(template, out, path, current=key, lang=lang, pre=pre, t=t, site=lsite,
               nav=make_nav(lang, pre, t), alt_path=alt_path, **data[key])
# The online book is not published for now: it will be its own repository, linked from Teaching.
# (src/templates/book.html and src/data/book.yml are kept as drafts.)
render("404.html", "404.html", "/404.html", lang="en", pre="", t=i18n["en"], site=site,
       nav=make_nav("en", "", i18n["en"]), alt_path=None)

today = datetime.date.today().isoformat()
urls = [f"{pre}/{folder + '/' if folder else ''}" for pre in ("", "/es") for _, folder, _ in PAGES]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sitemap += [f"  <url><loc>{site['url']}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
sitemap.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site['url']}/sitemap.xml\n",
                                 encoding="utf-8")
print("  wrote sitemap.xml, robots.txt")
print(f"Done: {len(pubs)} publications, {len(news)} news items.")
