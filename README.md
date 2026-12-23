# andrecarrascal.github.io

Personal academic website of **André Carrascal-Incera**, Associate Professor of Economics at the
University of Oviedo: research, publications, teaching materials, projects and outreach.

**Live site:** https://andrecarrascal.github.io

## How it is built

A small static site with no external services. Content lives in YAML files in `src/data/`;
`src/build.py` turns them into plain HTML with Jinja templates (`src/templates/`). The generated
pages are committed, and GitHub Pages serves them as they are.

```
pip install -r src/requirements.txt
python3 src/build.py
python3 -m http.server     # then open http://localhost:8000
```

See `CLAUDE.md` for the editing workflow and content rules.

## Licence

Site code under the MIT licence; texts and photos © André Carrascal-Incera; teaching materials
under CC BY-NC 4.0. Details in [`LICENSE.md`](LICENSE.md).
