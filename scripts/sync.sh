#!/usr/bin/env bash
# Copies the latest Thursday JAM build from Claude's workspace into this repo and pushes it.
# GitHub Actions then rebuilds the Astro site and republishes GitHub Pages.
#   bash scripts/sync.sh ["commit message"]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SITE="${JAM_SITE:-/home/claude/jam-site}"   # built page + images (what the Claude artifact serves)
SRC="${JAM_SRC:-/home/claude/jam-src}"      # editable template and its parts
MSG="${1:-Update Thursday JAM from Claude}"

test -f "$SITE/index.html" || { echo "No build at $SITE/index.html"; exit 1; }
cp "$SITE/index.html" "$REPO/src/site/index.html"
rm -rf "$REPO/public/images" && cp -R "$SITE/images" "$REPO/public/images"
if [ -d "$SRC" ]; then
  cp "$SRC/src.html" "$SRC/build.py" "$REPO/source/"
  cp "$SRC"/part-{gsface,defs,loader,notescss,notesphone,pw,hl,guidedoc}.txt "$REPO/source/"
fi

cd "$REPO"
npm run build --silent >/dev/null
git add -A
if git diff --cached --quiet; then echo "Nothing changed."; exit 0; fi
git commit -q -m "$MSG"
git -c push.negotiate=true push -q origin HEAD:main
echo "Pushed $(git rev-parse --short HEAD). GitHub Pages updates in about a minute."
