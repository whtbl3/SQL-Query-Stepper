#!/usr/bin/env bash
# Publish the built frontend to Vercel as https://chalklinedata.vercel.app (2026-11-13).
#   deploy/push-vercel.sh            # after deploy/push.sh built frontend/dist
# Vercel serves the static files only; every /api request is passed on to the Oracle
# server (deploy/vercel/vercel.json), which keeps sign-in sessions, each browser's
# Sandbox and the PostgreSQL grader. The browser sees one origin, so cookies just work.
# Needs the Vercel CLI signed in once: npx vercel login
set -euo pipefail

app_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# The folder's name is the Vercel project's name, hence its default domain.
site="$app_dir/deploy/.vercel-site/chalklinedata"

nvm_bin="$(ls -d "$HOME"/.nvm/versions/node/v20*/bin 2>/dev/null | tail -1 || true)"
[[ -z "$nvm_bin" ]] || export PATH="$nvm_bin:$PATH"

[[ -f "$app_dir/frontend/dist/index.html" ]] || {
  echo "No frontend/dist: run deploy/push.sh (or npm run build in frontend) first." >&2
  exit 1
}

echo "==> Staging frontend/dist for Vercel"
mkdir -p "$site"
# Keep .vercel (the link to the project) between runs; replace everything else.
find "$site" -mindepth 1 -maxdepth 1 ! -name .vercel -exec rm -rf {} +
cp -R "$app_dir/frontend/dist/." "$site/"
cp "$app_dir/deploy/vercel/vercel.json" "$site/vercel.json"

echo "==> Deploying to Vercel (production)"
cd "$site"
npx --yes vercel@65 deploy --prod --yes
