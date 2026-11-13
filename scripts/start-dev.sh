#!/usr/bin/env bash
set -eu

app_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$app_dir"

# Fail before starting either service if an existing process owns a required port.
python3 - <<'PY'
import socket
import sys

for port in (8000, 5173):
    try:
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", port))
    except OSError as error:
        print(f"Không thể mở cổng {port}: {error}. Kiểm tra bằng: lsof -iTCP:{port} -sTCP:LISTEN", file=sys.stderr)
        sys.exit(1)
PY

backend_pid=""
frontend_pid=""
cleanup() {
  trap - EXIT INT TERM
  for pid in "$backend_pid" "$frontend_pid"; do
    if [ -n "$pid" ]; then kill -- "-$pid" 2>/dev/null || true; fi
  done
  wait 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM

(
  cd "$app_dir/backend"
  set -a
  if [ -f ../.env ]; then . ../.env; fi
  set +a
  export CHALKLINE_ENABLE_DRAFT_GRADING=1
  exec setsid uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8000 --reload
) &
backend_pid=$!

(
  cd "$app_dir/frontend"
  exec setsid npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
) &
frontend_pid=$!

printf '%s\n' \
  'Chalkline: http://127.0.0.1:5173' \
  'Bài 01: http://127.0.0.1:5173/#/lesson/basic-01/learn' \
  'Bài 02: http://127.0.0.1:5173/#/lesson/basic-02/learn' \
  'Backend: http://127.0.0.1:8000' \
  'Nhấn Ctrl+C để dừng cả hai.'
wait -n "$backend_pid" "$frontend_pid"
