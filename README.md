# Mareish Media website

Fine art equine photographs by Susan McClafferty. Hosted with GitHub Pages.

## What's here
- `index.html`, `series/`, `works/`, `pairings/`, `about/`: the site's pages (generated, don't edit by hand)
- `images/`: artwork, room views and portrait, one folder per series, plus 800px copies for fast loading
- `assets/`: shared styles and the inquiry form script
- `sitemap.xml`, `robots.txt`, `404.html`: search engine and missing-page files
- `_build/`: the tools that generate the pages

## Updating the site
1. Add the full-size JPEG to `images/<series>/`, named by title (for example `tequila-sunrise.jpg`).
2. Add the work to `_build/data.json`, or change text in `_build/generate.py`.
3. Run `python3 _build/generate.py` (needs Python 3 with Pillow), then commit everything.

## Before going live
- Set `FORM_ENDPOINT` in `_build/site.js` to the form service address so inquiries reach info@mareishmedia.com, then rebuild.
- Confirm the live address in `_build/generate.py` (`BASE`, currently https://www.mareishmedia.com), then rebuild.
- Add a `CNAME` file containing the domain when connecting it in GitHub Pages settings.
