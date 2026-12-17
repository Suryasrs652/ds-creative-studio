# DS Creative Studio — website

Static site, no build step: `index.html`, `css/style.css`, `js/` and `assets/`.

## Run locally
The 3D hero loads textures, so open it through a local server (not by double-clicking the file):

    python -m http.server 5520

then visit http://localhost:5520

## Host it
Upload the whole folder to any static host — Netlify (drag & drop), Vercel, GitHub Pages or Cloudflare Pages.

## Edit content (generated site)
All pages, schema, sitemap, robots.txt and llms.txt are generated from `data/site.json`:

    python tools/build.py

Don't edit `index.html`, `services/` or `work/` by hand — they're overwritten on every build.

## Add a new video
1. Add an entry to `films` in `data/site.json` (YouTube `id`, service `s`, `v: 1` for a Short, `slug`, title `t`, description `d`, `alt`, length `dur` in seconds, upload date `up`).
2. Save its thumbnail as `assets/thumbs/<id>.jpg` (e.g. from `https://i.ytimg.com/vi/<id>/maxresdefault.jpg`).
3. Bump `V` in `tools/build.py`, then run the build.

See `SEO-PLAN.md` for the SEO checklist (domain, address, Google Business Profile, backlinks).
