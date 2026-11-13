#!/usr/bin/env bash
# The sandbox the server grades Python programs in (spec 061): bubblewrap and CPython 3.12.
# Safe to run again; setup-server.sh and push.sh both run it on the server.
#   bash ~/chalkline/deploy/python-sandbox.sh
# Ubuntu 24.04 lets only programs with an AppArmor profile create user namespaces
# (kernel.apparmor_restrict_unprivileged_userns=1); bwrap gets one here if it lacks it.
# Without a working bwrap the app never runs a program unsandboxed: grading says it is
# unavailable, and Run in the browser still works.
set -euo pipefail

if ! command -v bwrap >/dev/null || ! command -v python3.12 >/dev/null; then
  echo "Installing bubblewrap and python3.12"
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq bubblewrap python3.12 >/dev/null
fi

probe() {
  bwrap --unshare-all --die-with-parent --ro-bind /usr /usr --symlink usr/lib /lib \
    --symlink usr/bin /bin --proc /proc --dev /dev --tmpfs /tmp -- \
    /usr/bin/python3.12 -I -c "print('sandbox ok')" 2>&1
}

if [[ "$(probe || true)" != "sandbox ok" ]]; then
  if [[ "$(cat /proc/sys/kernel/apparmor_restrict_unprivileged_userns 2>/dev/null)" == 1 ]]; then
    echo "Giving bwrap an AppArmor profile that allows user namespaces"
    sudo tee /etc/apparmor.d/chalkline-bwrap >/dev/null <<'PROFILE'
abi <abi/4.0>,
include <tunables/global>

profile chalkline-bwrap /usr/bin/bwrap flags=(unconfined) {
  userns,
  include if exists <local/chalkline-bwrap>
}
PROFILE
    sudo apparmor_parser -r /etc/apparmor.d/chalkline-bwrap
  fi
fi

result="$(probe || true)"
if [[ "$result" == "sandbox ok" ]]; then
  echo "Python sandbox: ok ($(bwrap --version), $(python3.12 --version))"
else
  echo "Python sandbox: NOT working; Python grading will be unavailable." >&2
  echo "$result" >&2
  exit 1
fi
