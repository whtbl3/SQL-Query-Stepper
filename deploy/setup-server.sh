#!/usr/bin/env bash
# One-time setup of an Ubuntu 24.04 server (Oracle Cloud Always Free, ARM or x86):
#   bash ~/chalkline/deploy/setup-server.sh <domain> [more domains...]
# Run it as the normal user (ubuntu), after deploy/push.sh has uploaded the code. Safe to
# run again: each step skips what is already done.
#
# What it sets up
#   - PostgreSQL: the app's own cluster (datasets/sales_orders_v1/manage.sh), Unix socket
#     only, no TCP port; the app connects with the read-only chalkline_reader role.
#   - The app: uvicorn on 127.0.0.1:8000, ONE worker (sessions and Sandboxes live in
#     memory), as a systemd service that starts after Postgres and on boot.
#   - Caddy in front: HTTPS from Let's Encrypt for every <domain> given, on ports 80/443.
#     Give every name the site should answer to: the Caddyfile is rewritten with exactly
#     these (a name left out stops working).
#   - The firewall inside the VM (Oracle images block everything but SSH by default).
set -euo pipefail

[[ $# -ge 1 ]] || { echo "Usage: setup-server.sh <domain> [more domains...]   (e.g. 168-110-38-21.sslip.io)" >&2; exit 1; }
domains=("$@")
domain="${domains[0]}"
# Caddy's site address for all of them: "a.example, b.example".
sites="$(IFS=,; echo "${domains[*]}" | sed 's/,/, /g')"
app="$HOME/chalkline"
user="$(id -un)"
[[ "$user" != root ]] || { echo "Run as the normal user (ubuntu), not root." >&2; exit 1; }
[[ -f "$app/backend/pyproject.toml" ]] || { echo "No code in $app: run deploy/push.sh first." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive

step() { printf '\n==> %s\n' "$*"; }

step "System packages"
sudo apt-get update -qq
sudo apt-get install -y -qq postgresql rsync curl ca-certificates gnupg \
  debian-keyring debian-archive-keyring apt-transport-https iptables-persistent >/dev/null
# The distribution's own cluster is not used (the app runs its own): free its memory.
sudo systemctl disable --now postgresql >/dev/null 2>&1 || true
pg_bin="$(ls -d /usr/lib/postgresql/*/bin | sort -V | tail -1)"
echo "PostgreSQL tools: $pg_bin"

step "uv and Python packages"
if ! command -v uv >/dev/null && [[ ! -x "$HOME/.local/bin/uv" ]]; then
  curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
fi
export PATH="$HOME/.local/bin:$PATH"
(cd "$app/backend" && uv sync --frozen --no-dev)

step "Python grading sandbox (spec 061)"
bash "$app/deploy/python-sandbox.sh" || echo "Python grading stays unavailable until it works."

step "Secrets (.env)"
if [[ ! -f "$app/.env" ]]; then
  password="$(python3 -c 'import secrets; print(secrets.token_urlsafe(12))')"
  umask 077
  cat > "$app/.env" <<EOF
# Server settings (deploy/setup-server.sh). Never commit this file.
STEPWISE_USER=admin
STEPWISE_PASSWORD=$password
# The interview problems outside git (.local/interview-sources: the DataLemur copies and
# the sql-practice set, uploaded by push.sh) are shown; 0 shows only the catalogue's own.
CHALKLINE_LOCAL_INTERVIEWS=1
EOF
  echo "Created $app/.env  ->  sign in with  admin / $password"
else
  echo "$app/.env exists: kept."
fi

step "PostgreSQL cluster and read-only runner"
export CHALKLINE_PG_BIN="$pg_bin"
manage="$app/datasets/sales_orders_v1/manage.sh"
if [[ -f "$app/.local/sales-orders-postgres/runner.json" ]]; then
  # Run again on a set-up server: systemd already runs the cluster; leave it alone.
  echo "Runner already configured."
else
  "$manage" init
  "$manage" runner-init
  # From here on systemd runs the cluster.
  "$manage" down >/dev/null
fi
# The socket lives in /tmp/chalkline-*: keep systemd's tmp cleaner away from it.
echo 'x /tmp/chalkline-*' | sudo tee /etc/tmpfiles.d/chalkline.conf >/dev/null

step "Keep Postgres' shared memory when SSH sessions close"
# The cluster runs as this (non-system) user: by default systemd-logind removes a user's
# shared memory when their last session ends, and Postgres then fails every connection
# with "could not open shared memory segment" (PostgreSQL docs, "systemd RemoveIPC").
sudo mkdir -p /etc/systemd/logind.conf.d
printf '[Login]\nRemoveIPC=no\n' | sudo tee /etc/systemd/logind.conf.d/chalkline.conf >/dev/null
sudo systemctl restart systemd-logind

step "systemd services"
sudo tee /etc/systemd/system/chalkline-postgres.service >/dev/null <<EOF
[Unit]
Description=Chalkline PostgreSQL (own cluster, Unix socket only)
After=network.target

[Service]
Type=forking
User=$user
Environment=CHALKLINE_PG_BIN=$pg_bin
PIDFile=$app/.local/sales-orders-postgres/data/postmaster.pid
ExecStart=$manage up
ExecStop=$manage down
TimeoutSec=60
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF
sudo tee /etc/systemd/system/chalkline.service >/dev/null <<EOF
[Unit]
Description=Chalkline (FastAPI + DuckDB)
Requires=chalkline-postgres.service
After=chalkline-postgres.service

[Service]
User=$user
WorkingDirectory=$app/backend
EnvironmentFile=$app/.env
# One worker: sign-in sessions and each browser's Sandbox are kept in this process.
ExecStart=$app/backend/.venv/bin/uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000 --workers 1 --proxy-headers --forwarded-allow-ips 127.0.0.1
Restart=always
RestartSec=2
MemoryMax=6G
NoNewPrivileges=yes
ProtectSystem=full

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable --now chalkline-postgres.service chalkline.service
sudo systemctl restart chalkline.service

step "Caddy (HTTPS)"
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' \
    | sudo gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' \
    | sudo tee /etc/apt/sources.list.d/caddy-stable.list >/dev/null
  sudo apt-get update -qq
  sudo apt-get install -y -qq caddy >/dev/null
fi
sudo tee /etc/caddy/Caddyfile >/dev/null <<EOF
$sites {
	encode zstd gzip
	reverse_proxy 127.0.0.1:8000
	header {
		Strict-Transport-Security "max-age=31536000"
		X-Content-Type-Options nosniff
		Referrer-Policy strict-origin-when-cross-origin
	}
}
EOF
sudo systemctl enable caddy >/dev/null
sudo systemctl reload caddy || sudo systemctl restart caddy

step "Firewall inside the VM (ports 80, 443)"
for port in 80 443; do
  if ! sudo iptables -C INPUT -p tcp --dport "$port" -m state --state NEW -j ACCEPT 2>/dev/null; then
    reject="$(sudo iptables -L INPUT --line-numbers | awk '/REJECT/ {print $1; exit}')"
    sudo iptables -I INPUT "${reject:-1}" -p tcp --dport "$port" -m state --state NEW -j ACCEPT
  fi
done
sudo netfilter-persistent save >/dev/null

step "Check"
sleep 3
systemctl is-active chalkline-postgres.service chalkline.service caddy
curl -fsS -o /dev/null -w "App on 127.0.0.1:8000: HTTP %{http_code}\n" http://127.0.0.1:8000/
cat <<EOF

Done. Open https://$domain
If the page does not open from outside: in the Oracle console, add Ingress rules for
TCP 80 and 443 (source 0.0.0.0/0) to the VCN's security list (see deploy/README.md), and
check that ${domains[*]} point(s) to this server's public IP.
Logs:  journalctl -u chalkline -f      Restart:  sudo systemctl restart chalkline
EOF
