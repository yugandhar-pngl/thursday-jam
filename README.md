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
| `apps-script/Code.gs` | The web app inside the requests Google Sheet |
| `.github/workflows/deploy.yml` | Builds with Astro and publishes to GitHub Pages on every push to `main` |

## Web mode

The public site has no Claude account behind it, so two things work differently from the Claude version:

- **Weather in the top strip** comes from [Open-Meteo](https://open-meteo.com) (free, no key). Until a visitor picks a place, the sky follows their time zone, with Kerala for India. "Use my location" asks the browser for the device location. Picks are kept in the visitor's browser only.
- **Heatmaps**: [Microsoft Clarity](https://clarity.microsoft.com) (project "Thursday JAM", id `zvoc8ag847`) records this public site only; its code is added in `src/pages/index.astro`. The request form is masked, so what people type there is never recorded.
- **Requests** live in one Google Sheet, "Thursday JAM requests". This site reads and adds rows through the web app in `apps-script/Code.gs` (deployed from the sheet's Extensions > Apps Script, as Me, for Anyone). The Claude version reads and writes the same sheet through the Google Sheets connector, so both show one board. The public board shows first names only. The design team moves a request along by changing its Status cell in the sheet, or in the Claude version.

If `apps-script/Code.gs` changes, paste it into the sheet's Apps Script editor and use Deploy > Manage deployments > Edit > New version, so the web app keeps its address.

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
