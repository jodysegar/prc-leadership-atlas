# PRC Leadership Atlas (中国领导层图谱)

An interactive, auto-updating map of China's party, state, military, provincial and state-firm leadership, for academic use.

Compiled by Jody Segar. © 2026 Jody Segar. Text and data licensed under CC BY-NC 4.0.

## Files

- `index.html`: the site (static; loads the two data files below).
- `data/atlas.json`: all people, posts, sources and the change log.
- `data/china-map.json`: province map shapes.

Live site: https://jodysegar.github.io/prc-leadership-atlas/

## How it updates

A daily scheduled Claude task researches personnel changes, edits `data/atlas.json`, commits it to `main`, and publishes the same data to a private Claude page. Every push to `main` runs `.github/workflows/pages.yml`, which rebuilds the GitHub Pages site.

Reported removals, investigations and disappearances are not published until confirmed and reviewed; they are kept outside this repository. See `CLAUDE.md` and `scripts/queue.py`.
