#!/usr/bin/env python3
"""Build the site and the CV as a PDF (assets/docs/...pdf) from the same data.

Usage (from the repository root):
    python3 src/make_cv.py

Needs Playwright with a Chrome/Chromium browser (pip install playwright; the script looks for
/usr/bin/google-chrome first, then Playwright's own Chromium).
"""
import asyncio
import pathlib
import runpy
import shutil
import tempfile

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
ns = runpy.run_path(str(ROOT / "src" / "build.py"))  # builds the site and gives us its data

cv = yaml.safe_load((ROOT / "src" / "data" / "cv.yml").read_text(encoding="utf-8"))
html = ns["env"].get_template("cv.html").render(**ns["wrap"]({
    "site": ns["site"], "cv": cv, "groups": ns["groups"], "projects": ns["projects"],
    "teaching": ns["teaching"], "outreach": ns["outreach"],
    "fonts": (ROOT / "assets" / "fonts").as_uri(),
}))

out = ROOT / cv["file"]
out.parent.mkdir(parents=True, exist_ok=True)


async def main():
    from playwright.async_api import async_playwright
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome \
            else await p.chromium.launch()
        page = await browser.new_page()
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
            fh.write(html)
        await page.goto(pathlib.Path(fh.name).as_uri(), wait_until="networkidle")
        await page.evaluate("document.fonts.ready")
        await page.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True,
                       display_header_footer=True, header_template="<span></span>",
                       footer_template='<div style="width:100%;font-size:7pt;color:#5A6573;'
                       'font-family:sans-serif;text-align:center">André Carrascal-Incera · CV · '
                       '<span class="pageNumber"></span>/<span class="totalPages"></span></div>',
                       margin={"top": "18mm", "bottom": "18mm", "left": "18mm", "right": "18mm"})
        await browser.close()

asyncio.run(main())
print(f"  wrote {out.relative_to(ROOT)}")
