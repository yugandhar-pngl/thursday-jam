# Thursday JAM

The Pangolin design team's weekly design jam: every Thursday's notes, the calendar, the request board and the team, as one site.

**Live site:** https://yugandhar-pngl.github.io/thursday-jam/

## How it is built

The site is designed and edited in Claude, where it runs as a Claude artifact with the team's shared request board. This repository is the public copy, built with [Astro](https://astro.build) and served by GitHub Pages.

| Path | What it is |
| --- | --- |
| `src/site/index.html` | The complete page, exactly as built in Claude |
| `src/pages/index.astro` | Renders that page and switches on web mode (`window.JAM_WEB = true`) |
| `public/images/` | Felt covers, characters, sky and calendar art |
| `source/` | The editable template (`src.html`) and its parts; `python3 source/build.py src/site/index.html` rebuilds the page |
| `scripts/sync.sh` | Copies the latest build from Claude's workspace, commits and pushes |
| `.github/workflows/deploy.yml` | Builds with Astro and publishes to GitHub Pages on every push to `main` |

## Web mode

The public site has no Claude account behind it, so two things work differently from the Claude version:

- **Weather in the top strip** comes from [Open-Meteo](https://open-meteo.com) (free, no key). Until a visitor picks a place, the sky follows their time zone, with Kerala for India. "Use my location" asks the browser for the device location. Picks are kept in the visitor's browser only.
- **Requests** are read in the Claude version, where the design team tracks them. The board here points people to it. That link opens only for people the Claude artifact is shared with.

## Updating

Every change is made in Claude first. After each update Claude runs:

```bash
bash scripts/sync.sh "What changed"
```

The push starts the GitHub Action, and the live site updates in about a minute.

To run it locally:

```bash
npm install
npm run dev      # http://localhost:4321/thursday-jam/
npm run build    # writes dist/
```

Needs Node 22.23.4 or later.
