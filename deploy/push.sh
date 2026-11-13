#!/usr/bin/env bash
# Upload the app from this machine to the server, then restart it.
#   deploy/push.sh ubuntu@<server-ip>
# Builds the frontend here (the server needs no Node), then copies the code with rsync.
# Never copies: secrets (.env), .local (the local Postgres cluster and the crawled interview
# questions), virtualenvs, node_modules, git and test output. On the server, .env, .local
# and backend/.venv stay as they are.
set -euo pipefail

target="${1:?Usage: deploy/push.sh user@host}"
app_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
remote_dir="chalkline"

command -v rsync >/dev/null || { echo "Install rsync first: sudo apt install rsync" >&2; exit 1; }

# Node via nvm, as the Makefile does.
nvm_bin="$(ls -d "$HOME"/.nvm/versions/node/v20*/bin 2>/dev/null | tail -1 || true)"
[[ -z "$nvm_bin" ]] || export PATH="$nvm_bin:$PATH"

echo "==> Building the frontend"
(cd "$app_dir/frontend" && npm run build >/dev/null)

echo "==> Uploading to $target:~/$remote_dir"
ssh "$target" "mkdir -p ~/$remote_dir"
rsync -az --delete \
  --exclude '/.git/' \
  --exclude '/.env' --exclude '/.env.*' \
  --exclude '/.local/' \
  --exclude '/_imports/' \
  --exclude '/.claude/' --exclude '/.codex/' --exclude '/.agents/' \
  --exclude 'node_modules/' \
  --exclude '.venv/' \
  --exclude '__pycache__/' --exclude '.pytest_cache/' --exclude '.ruff_cache/' \
  --exclude '/frontend/dist-e2e/' \
  --exclude '/frontend/test-results/' --exclude '/frontend/playwright-report/' \
  --exclude '/frontend/e2e/.auth.json' \
  --exclude '/docs/media/video/' \
  "$app_dir/" "$target:$remote_dir/"
# .env.example is left out by the .env.* pattern; it carries no secret.
rsync -az "$app_dir/.env.example" "$target:$remote_dir/.env.example"

echo "==> Updating Python packages and restarting"
ssh "$target" bash -s <<'REMOTE'
set -e
export PATH="$HOME/.local/bin:$PATH"
cd ~/chalkline/backend
if command -v uv >/dev/null; then uv sync --frozen --no-dev >/dev/null; fi
if systemctl is-enabled chalkline.service >/dev/null 2>&1; then
  sudo systemctl restart chalkline.service
  sleep 2
  echo "chalkline: $(systemctl is-active chalkline.service)"
else
  echo "Not set up yet: on the server run  bash ~/chalkline/deploy/setup-server.sh <domain>"
fi
REMOTE
echo "==> Done"
