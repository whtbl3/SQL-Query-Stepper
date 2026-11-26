#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

# Native PostgreSQL only. An explicit PGHOST selects an existing server.
# Otherwise manage our own cluster and a private Unix socket, with no TCP listener.
action="${1:-help}"
case "$action" in
  init|test|psql|up|status|down|runner-init|runner-test|interviews-init) ;;
  *) echo 'Usage: ./manage.sh {init|test [--report PATH]|psql [ARGS]|up|status|down|runner-init|runner-test|interviews-init}'; exit 2 ;;
esac
native=true
[[ -z "${PGHOST:-}" ]] || native=false
if "$native"; then
  if [[ -n "${CHALKLINE_PG_BIN:-}" ]]; then
    export PATH="${CHALKLINE_PG_BIN}:$PATH"
  fi
  for tool in pg_ctl initdb psql pg_isready createdb; do
    command -v "$tool" >/dev/null || {
      echo "Missing PostgreSQL tool: $tool. Set CHALKLINE_PG_BIN to your PostgreSQL 16+ bin directory." >&2
      exit 1
    }
  done
  chalkline_state="$(cd ../.. && pwd)/.local/sales-orders-postgres"
  chalkline_data="$chalkline_state/data"
  chalkline_marker="$chalkline_state/chalkline-owned"
  chalkline_socket_id="$(python3 -c 'import hashlib,sys; print(hashlib.sha256(sys.argv[1].encode()).hexdigest()[:12])' "$chalkline_state")"
  export PGHOST="/tmp/chalkline-${UID}-${chalkline_socket_id}-socket"
  export PGPORT=5432 PGUSER="$(id -un)" PGDATABASE=chalkline_sales_orders
  # Explicit connection flags: unrelated PG service/hostaddr/password configuration
  # must not redirect a managed local connection to another server.
  unset PGSERVICE PGHOSTADDR PGPASSWORD PGSERVICEFILE
  if [[ "$action" == down || "$action" == status ]]; then
    [[ -f "$chalkline_marker" ]] || { echo 'No managed Chalkline cluster.'; exit 0; }
    if [[ "$action" == down ]]; then
      if pg_ctl -D "$chalkline_data" status >/dev/null 2>&1; then
        pg_ctl -D "$chalkline_data" -m fast -w stop
      fi
    else
      pg_ctl -D "$chalkline_data" status
    fi
    exit
  fi
  if [[ -L "$chalkline_state" || -L "$PGHOST" ]]; then
    echo 'Refusing a symlink as the managed state/socket directory.' >&2; exit 1
  fi
  if [[ -e "$chalkline_data" && ! -f "$chalkline_marker" ]]; then
    echo 'Refusing to adopt an existing unrecognized PostgreSQL data directory.' >&2; exit 1
  fi
  mkdir -p -- "$chalkline_state" "$PGHOST"
  chmod 700 "$chalkline_state" "$PGHOST"
  if [[ ! -f "$chalkline_marker" ]]; then
    initdb -D "$chalkline_data" --encoding=UTF8 --locale=C --auth-local=peer --auth-host=reject -U "$PGUSER"
    printf 'Chalkline native PostgreSQL cluster v1\n' > "$chalkline_marker"
  fi
  if ! pg_ctl -D "$chalkline_data" status >/dev/null 2>&1; then
    chalkline_log_start=1
    if [[ -f "$chalkline_state/server.log" ]]; then
      chalkline_log_start=$(( $(wc -l < "$chalkline_state/server.log") + 1 ))
    fi
    if ! pg_ctl -D "$chalkline_data" -l "$chalkline_state/server.log" \
        -o "-c listen_addresses='' -c unix_socket_directories=$PGHOST -c unix_socket_permissions=0700 -c timezone=UTC" -w start; then
      chalkline_start_error="$(tail -n +"$chalkline_log_start" "$chalkline_state/server.log")"
      printf '%s\n' "$chalkline_start_error" | tail -n 12 >&2
      if grep -Eq 'could not bind.*(Operation not permitted|Permission denied)' <<< "$chalkline_start_error"; then
        echo 'The host/sandbox denied socket bind. Directory permissions are already 0700; changing SQL or chmod cannot remove this restriction. Run this command on the host or connect to an existing server with PGHOST/PGDATABASE.' >&2
      fi
      exit 1
    fi
  fi
  pg_isready -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d postgres >/dev/null
  if [[ "$(psql -X -v ON_ERROR_STOP=1 -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname='chalkline_sales_orders'")" != 1 ]]; then
    createdb --encoding=UTF8 "$PGDATABASE"
  fi
else
  : "${PGDATABASE:?Set PGDATABASE explicitly when connecting to an existing server}"
  if [[ -n "${CHALKLINE_PG_BIN:-}" ]]; then export PATH="${CHALKLINE_PG_BIN}:$PATH"; fi
  if [[ "$action" == up || "$action" == down ]]; then
    echo 'An external PostgreSQL server is selected; its lifecycle is not managed here.' >&2; exit 2
  fi
  if [[ "$action" == status ]]; then pg_isready; exit; fi
fi
psql_command=(psql -X -v ON_ERROR_STOP=1)
case "$action" in
  up) echo "Native PostgreSQL ready on $PGHOST (database: $PGDATABASE)." ;;
  init)
    "${psql_command[@]}" -f schema.sql
    "${psql_command[@]}" -f seed.sql
    ;;
  runner-test) (cd ../../backend && .venv/bin/python -m sqlstepper.pg_host_checks) ;;
  runner-init) (cd ../../backend && .venv/bin/python -m sqlstepper.pg_setup) ;;
  # The interview problems' own database, reader and data sets (interview_pg.py).
  interviews-init) (cd ../../backend && .venv/bin/python -m sqlstepper.interview_pg) ;;
  test) python3 run_tests.py --psql "${@:2}" ;;
  psql) "${psql_command[@]}" "${@:2}" ;;
esac
