#!/usr/bin/env bash
# Upload the app from this machine to the server, then restart it.
#   deploy/push.sh ubuntu@<server-ip>
# Builds the frontend here (the server needs no Node), then copies the code with rsync.
# Never copies: secrets (.env), .local (the local Postgres cluster, the raw crawl), except
# the two interview problem files below, virtualenvs, node_modules, git and test output.
# On the server, .env, .local and backend/.venv stay as they are.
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
  --exclude '/deploy/.vercel-site/' \
  "$app_dir/" "$target:$remote_dir/"
# .env.example is left out by the .env.* pattern; it carries no secret.
rsync -az "$app_dir/.env.example" "$target:$remote_dir/.env.example"

# The interview problems kept outside git (2026-11-13: published by the owner's choice):
# the DataLemur copies and the sql-practice set. Only these two files go; the raw crawl
# (datalemur.json) and the rest of .local, such as the Postgres cluster, never do.
interviews=()
for name in cases.json practice.json; do
  [[ -f "$app_dir/.local/interview-sources/$name" ]] && interviews+=("$app_dir/.local/interview-sources/$name")
done
if [[ ${#interviews[@]} -gt 0 ]]; then
  ssh "$target" "mkdir -p ~/$remote_dir/.local/interview-sources"
  rsync -az "${interviews[@]}" "$target:$remote_dir/.local/interview-sources/"
fi

echo "==> Updating Python packages and restarting"
ssh "$target" bash -s <<'REMOTE'
set -e
export PATH="$HOME/.local/bin:$PATH"
cd ~/chalkline/backend
if command -v uv >/dev/null; then uv sync --frozen --no-dev >/dev/null; fi
# The interview problems on PostgreSQL (2026-11-26): their database, read-only role, every
# data set's schema and the reference answers' expected outputs. Idempotent.
pg_bin="$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)"
CHALKLINE_PG_BIN="$pg_bin" bash ~/chalkline/datasets/sales_orders_v1/manage.sh interviews-init
# The accounts database's continuous backup to Object Storage (2026-11-26).
bash ~/chalkline/deploy/backup.sh
# The pandas and PySpark engines' packages, for the same sandbox (2026-11-26).
bash ~/chalkline/deploy/df-sandbox.sh
# The Python course's grading sandbox (spec 061); installs it the first time.
bash ~/chalkline/deploy/python-sandbox.sh || true
if systemctl is-enabled chalkline.service >/dev/null 2>&1; then
  sudo systemctl restart chalkline.service
  sleep 2
  echo "chalkline: $(systemctl is-active chalkline.service)"
else
  echo "Not set up yet: on the server run  bash ~/chalkline/deploy/setup-server.sh <domain>"
fi
REMOTE
# A copy of the accounts database on this machine as well, outside Oracle (2026-11-26):
# SQLite's backup API gives a consistent snapshot while the app runs. The newest 30 stay.
backups="${CHALKLINE_BACKUP_DIR:-$HOME/chalkline-backups}"
mkdir -p "$backups" && chmod 700 "$backups"
snapshot="$backups/accounts-$(date +%Y%m%d-%H%M%S).sqlite3"
if ssh "$target" 'python3 - <<"PY"
import os, sqlite3, sys, tempfile
source = sqlite3.connect(os.path.expanduser("~/chalkline/.local/accounts.sqlite3"))
with tempfile.NamedTemporaryFile(suffix=".sqlite3") as copy:
    target = sqlite3.connect(copy.name)
    source.backup(target)
    target.close()
    sys.stdout.buffer.write(open(copy.name, "rb").read())
PY' > "$snapshot" && [[ -s "$snapshot" ]]; then
  chmod 600 "$snapshot"
  ls -1t "$backups"/accounts-*.sqlite3 | tail -n +31 | xargs -r rm -f
  echo "==> Accounts database copied to $snapshot"
else
  rm -f "$snapshot"
  echo "Could not copy the accounts database to this machine" >&2
fi
# The Vercel front (chalklinedata.vercel.app) serves the same build; once this machine
# has deployed it (deploy/push-vercel.sh), every push updates it too.
if [[ -f "$app_dir/deploy/.vercel-site/chalklinedata/.vercel/project.json" ]]; then
  echo "==> Updating the Vercel front"
  log="$(mktemp)"
  if "$app_dir/deploy/push-vercel.sh" >"$log" 2>&1; then
    echo "vercel: https://chalklinedata.vercel.app updated"
    rm -f "$log"
  else
    echo "Vercel deploy FAILED (the Oracle server was updated):" >&2
    tail -30 "$log" >&2
    rm -f "$log"
    exit 1
  fi
fi
echo "==> Done"
