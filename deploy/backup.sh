#!/usr/bin/env bash
# Continuous backup of the accounts database (2026-11-26): users, sessions, progress and,
# later, payments live in ~/chalkline/.local/accounts.sqlite3 on the server. Litestream
# copies every change to an Oracle Object Storage bucket within seconds and keeps 30 days,
# so the file can be restored to any moment. Safe to run again; push.sh runs it.
#   bash ~/chalkline/deploy/backup.sh            install / refresh (on the server)
#   bash ~/chalkline/deploy/backup.sh restore    restore the latest copy to /tmp and compare
# The S3-compatible key lives only on the server, in ~/chalkline/.local/backup/s3.env (0600):
#   CHALKLINE_BACKUP_BUCKET=chalkline-backups
#   CHALKLINE_BACKUP_ENDPOINT=https://<namespace>.compat.objectstorage.<region>.oraclecloud.com
#   CHALKLINE_BACKUP_REGION=ap-tokyo-1
#   LITESTREAM_ACCESS_KEY_ID=...
#   LITESTREAM_SECRET_ACCESS_KEY=...
# Without that file Litestream is installed but not started.
set -euo pipefail

version="0.5.18"
deb="litestream-${version}-linux-arm64.deb"
sha256="4a19d2f19e65e1e9b99d47708d2e6135c10ab64fce973d35745a87c72656720e"
app="$HOME/chalkline"
database="$app/.local/accounts.sqlite3"
secrets="$app/.local/backup/s3.env"

if [[ "$(uname -m)" != "aarch64" ]]; then
  echo "backup.sh expects the arm64 server (got $(uname -m))" >&2
  exit 1
fi

if [[ "$(litestream version 2>/dev/null || true)" != *"$version"* ]]; then
  echo "Installing Litestream $version"
  folder="$(mktemp -d)"
  curl -fsSL -o "$folder/$deb" \
    "https://github.com/benbjohnson/litestream/releases/download/v${version}/${deb}"
  echo "$sha256  $folder/$deb" | sha256sum -c --quiet
  sudo dpkg -i "$folder/$deb" >/dev/null
  rm -rf "$folder"
fi

if [[ ! -f "$secrets" ]]; then
  echo "Backup: Litestream installed; no key in $secrets yet, so not replicating"
  exit 0
fi
chmod 600 "$secrets"
# shellcheck disable=SC1090
set -a; source "$secrets"; set +a
# Litestream 0.5's check for 0.3-style backups signs without the config's region; Oracle
# then answers 403 SignatureDoesNotMatch ("the region must be specified"), so set it here.
export AWS_REGION="$CHALKLINE_BACKUP_REGION"

# The config holds no key: the service reads it from the env file.
sudo tee /etc/litestream.yml >/dev/null <<EOF
dbs:
  - path: $database
    replica:
      type: s3
      bucket: $CHALKLINE_BACKUP_BUCKET
      path: accounts
      endpoint: $CHALKLINE_BACKUP_ENDPOINT
      region: $CHALKLINE_BACKUP_REGION
      force-path-style: true
      retention: 720h
EOF

sudo tee /etc/systemd/system/chalkline-backup.service >/dev/null <<EOF
[Unit]
Description=Chalkline accounts database backup (Litestream)
After=network-online.target chalkline.service
Wants=network-online.target

[Service]
User=$(id -un)
EnvironmentFile=$secrets
Environment=AWS_REGION=$CHALKLINE_BACKUP_REGION
ExecStart=/usr/bin/litestream replicate -config /etc/litestream.yml
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable chalkline-backup.service >/dev/null 2>&1
sudo systemctl restart chalkline-backup.service

if [[ "${1:-}" == "restore" ]]; then
  sleep 5
  target="/tmp/accounts-restored-$(date +%s).sqlite3"
  litestream restore -config /etc/litestream.yml -o "$target" "$database"
  python3 - "$database" "$target" <<'PY'
import sqlite3, sys
def counts(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    tables = [t for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    return {t: db.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables}
live, restored = counts(sys.argv[1]), counts(sys.argv[2])
print("live    ", live)
print("restored", restored)
sys.exit(0 if live == restored else 1)
PY
  rm -f "$target"
  echo "Backup: restore check passed"
fi
echo "Backup: $(systemctl is-active chalkline-backup.service) (Litestream $version → $CHALKLINE_BACKUP_BUCKET)"
