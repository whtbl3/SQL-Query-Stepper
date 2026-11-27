#!/usr/bin/env bash
# The packages the pandas and PySpark engines of the interview problems import (2026-11-26),
# installed for CPython 3.12 into .local/df-sandbox/site, which the Python sandbox shows
# read-only. Safe to run again: it reinstalls only when the requirements change.
#   bash deploy/df-sandbox.sh        (push.sh runs it on the server)
set -euo pipefail
app="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
requirements="$app/deploy/df-sandbox-requirements.txt"
target="$app/.local/df-sandbox/site"
stamp="$app/.local/df-sandbox/requirements.sha256"
export PATH="$HOME/.local/bin:$PATH"
want="$(sha256sum "$requirements" | cut -d' ' -f1)"
if [[ -d "$target" && -f "$stamp" && "$(cat "$stamp")" == "$want" ]]; then
  echo "Dataframe sandbox: up to date"
  exit 0
fi
command -v uv >/dev/null || { echo "Install uv first" >&2; exit 1; }
python="$(command -v python3.12)"
rm -rf "$target.new"
mkdir -p "$(dirname "$target")"
uv pip install --quiet --python "$python" --target "$target.new" -r "$requirements"
rm -rf "$target"
mv "$target.new" "$target"
echo "$want" > "$stamp"
echo "Dataframe sandbox: installed ($(grep -v '^#' "$requirements" | tr '\n' ' '))"
