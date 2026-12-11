# PokeVIO project page

Static project page for **PokeVIO: 1-bit Deep Patch-based Fully Differentiable Visual-Inertial Odometry**
([arXiv:2612.12970](https://arxiv.org/abs/2612.12970)).

Plain HTML, CSS, and JavaScript with no build step. Layout follows the
[Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template).

## Preview locally

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Publish with GitHub Pages

Push this folder to a GitHub repository, then enable **Settings → Pages → Deploy from a branch** (branch `main`, folder `/`).
The empty `.nojekyll` file makes Pages serve the files as they are.

## Before publishing

All of these are in `index.html`:

- **Code button**: currently a gray, inactive placeholder. The comment above it shows how to turn it into a link.
- **Video button**: a commented-out block in the title section. Uncomment it and set the URL.
- **Social preview**: once the site URL is known, make the `og:image` / `twitter:image` paths absolute and add `og:url`.

## Layout

```text
index.html                 page content
static/css/index.css       page styles (classes prefixed pv-)
static/css/bulma.min.css   Bulma 0.9.1
static/js/index.js         tabs, figure lightbox, looping video, BibTeX copy, chart tooltips
static/images/             figures (WebP), video poster, favicon, social banner
static/videos/             real-world experiment video (MP4)
tools/                     scripts that regenerate figures and tables from the arXiv source
```

## Updating after a paper revision

The table rows between `<!-- gen:NAME -->` markers in `index.html` are generated from the paper's LaTeX source,
and the figures are rendered from its PDF figures. With the arXiv source unpacked in `SRC/`:

```bash
python3 tools/gen_tables.py SRC/draft.tex index.html          # rewrite all table rows in place
mkdir -p /tmp/figs && tools/render_figs.sh SRC/img /tmp/figs  # needs poppler-utils and ghostscript
python3 tools/optimize_figs.py /tmp/figs static/images        # needs Pillow
```

Numbers in the prose, the stat tiles, and the Jetson bar chart are written by hand; update them alongside.

The real-world video is the supplementary video re-encoded for the web (1280 px wide, H.264, no audio track).
It plays muted in a loop while it is on screen; `realworld_poster.webp` is the still frame shown before it loads:

```bash
ffmpeg -i PokeVIO_realworld.mp4 -an -vf "scale=1280:-2:flags=lanczos" -c:v libx264 -preset slow -crf 28 \
  -profile:v high -pix_fmt yuv420p -movflags +faststart static/videos/realworld.mp4
```
