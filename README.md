# Apratim Phadke — portfolio

Static portfolio site: plain HTML, CSS and a small vanilla JS file. No framework, no build dependencies beyond Python 3.

## Edit and rebuild

All content lives in `site/`:

| File | What it holds |
| --- | --- |
| `site/data.py` | Every word on the site: profile, projects, experience, skills |
| `site/art.py` | Hand-built SVG illustrations (hero board, project art, stack plates) |
| `site/diagrams.py` | Architecture diagrams on the project pages |
| `site/build.py` | Page templates; writes the HTML |

```sh
py site/build.py          # or: python3 site/build.py
```

This regenerates `index.html`, `projects/<slug>/index.html`, `404.html`, `sitemap.xml` and `robots.txt`.
Styles are in `assets/css/site.css`, behaviour in `assets/js/site.js`, images in `assets/img/`, resumes in `assets/docs/`.

## Preview locally

```sh
py -m http.server 8000    # then open http://localhost:8000/
```

Project links use folder URLs (`projects/ronan/`), so preview through a server rather than opening the file directly.

## Deploy

Push to the `<user>.github.io` repository (or any static host). Canonical URLs and the sitemap use `PERSON["site_url"]` in `site/data.py`.
