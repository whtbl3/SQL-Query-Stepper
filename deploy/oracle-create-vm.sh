#!/usr/bin/env bash
# Keep trying to create the Always Free ARM VM until Oracle has capacity.
#   deploy/oracle-create-vm.sh                 # in the foreground, Ctrl+C to stop
#   nohup deploy/oracle-create-vm.sh > ~/oracle-vm.log 2>&1 &   # in the background
#
# Needs the OCI CLI with ~/.oci/config (deploy/README.md, "Tạo máy bằng script").
# Each round tries every availability domain and every size in SHAPES; a size that is
# free-eligible but out of capacity is tried again after INTERVAL seconds.
# On the first run it also makes the network the app needs: a VCN, an internet gateway,
# a public subnet and ingress for SSH (22), HTTP (80) and HTTPS (443).
# It never makes a second VM: if one named $VM_NAME exists, it stops.
#
# Settings (environment variables):
#   SHAPES="2:12 1:6"   OCPUs:GB to try, in order (1:6 can be resized to 2:12 later)
#   INTERVAL=90         seconds between rounds (Oracle throttles faster retries)
#   VM_NAME=chalkline   the VM's name (not NAME: WSL sets that to the PC's name)
#   SSH_KEY=~/.ssh/oracle_chalkline   key pair to log in with (made if missing)
#   OCI_PROFILE=DEFAULT ~/.oci/config profile
set -uo pipefail

SHAPES="${SHAPES:-2:12 1:6}"
INTERVAL="${INTERVAL:-90}"
VM_NAME="${VM_NAME:-chalkline}"
SSH_KEY="${SSH_KEY:-$HOME/.ssh/oracle_chalkline}"
PROFILE="${OCI_PROFILE:-DEFAULT}"
SHAPE=VM.Standard.A1.Flex

log() { printf '%s  %s\n' "$(date '+%H:%M:%S')" "$*"; }
die() { log "ERROR: $*"; exit 1; }
oci_() { oci --profile "$PROFILE" "$@"; }

command -v oci >/dev/null || die "OCI CLI not found. Install it: uv tool install --python 3.12 oci-cli"
[[ -f "$HOME/.oci/config" ]] || die "No ~/.oci/config. See deploy/README.md (Tạo máy bằng script)."

# The tenancy (root compartment) from the config, unless COMPARTMENT is set.
tenancy="$(awk -v p="[$PROFILE]" '$0==p{f=1;next} /^\[/{f=0} f && /^tenancy *=/{sub(/^tenancy *= */,"");print;exit}' "$HOME/.oci/config")"
compartment="${COMPARTMENT:-$tenancy}"
[[ -n "$compartment" ]] || die "No tenancy in ~/.oci/config [$PROFILE]."

log "Checking the OCI login"
oci_ iam region-subscription list --query 'data[0]."region-name"' --raw-output >/dev/null \
  || die "The OCI CLI cannot sign in. Check ~/.oci/config and the API key in the console."

existing="$(oci_ compute instance list -c "$compartment" --display-name "$VM_NAME" \
  --query 'data[?"lifecycle-state"!=`TERMINATED`] | [0].id' --raw-output 2>/dev/null)"
if [[ -n "$existing" && "$existing" != null ]]; then
  log "A VM named $VM_NAME already exists: $existing"
  instance="$existing"
else
  instance=""
fi

# ---------- SSH key ----------
if [[ ! -f "$SSH_KEY" ]]; then
  log "Making an SSH key: $SSH_KEY"
  mkdir -p "$(dirname "$SSH_KEY")"
  ssh-keygen -q -t rsa -b 4096 -N '' -C "$VM_NAME" -f "$SSH_KEY"
fi
chmod 600 "$SSH_KEY"

# ---------- Network (once) ----------
subnet="$(oci_ network subnet list -c "$compartment" --display-name "$VM_NAME-subnet" \
  --lifecycle-state AVAILABLE --query 'data[0].id' --raw-output 2>/dev/null)"
if [[ -z "$instance" && ( -z "$subnet" || "$subnet" == null ) ]]; then
  log "Making the network ($VM_NAME-vcn, public subnet, ports 22/80/443)"
  vcn="$(oci_ network vcn create -c "$compartment" --display-name "$VM_NAME-vcn" \
    --cidr-blocks '["10.0.0.0/16"]' --dns-label "${VM_NAME//[^a-z0-9]/}" \
    --wait-for-state AVAILABLE --query 'data.id' --raw-output)" || die "Could not make the VCN."
  igw="$(oci_ network internet-gateway create -c "$compartment" --vcn-id "$vcn" \
    --display-name "$VM_NAME-igw" --is-enabled true \
    --wait-for-state AVAILABLE --query 'data.id' --raw-output)" || die "Could not make the gateway."
  route="$(oci_ network vcn get --vcn-id "$vcn" --query 'data."default-route-table-id"' --raw-output)"
  oci_ network route-table update --rt-id "$route" --force \
    --route-rules "[{\"destination\":\"0.0.0.0/0\",\"destinationType\":\"CIDR_BLOCK\",\"networkEntityId\":\"$igw\"}]" \
    >/dev/null || die "Could not set the route."
  security="$(oci_ network vcn get --vcn-id "$vcn" --query 'data."default-security-list-id"' --raw-output)"
  tcp() { printf '{"source":"0.0.0.0/0","protocol":"6","isStateless":false,"tcpOptions":{"destinationPortRange":{"min":%s,"max":%s}}}' "$1" "$1"; }
  ingress="[$(tcp 22),$(tcp 80),$(tcp 443),{\"source\":\"0.0.0.0/0\",\"protocol\":\"1\",\"isStateless\":false,\"icmpOptions\":{\"type\":3,\"code\":4}}]"
  oci_ network security-list update --security-list-id "$security" --force \
    --ingress-security-rules "$ingress" \
    --egress-security-rules '[{"destination":"0.0.0.0/0","protocol":"all","isStateless":false}]' \
    >/dev/null || die "Could not open the ports."
  subnet="$(oci_ network subnet create -c "$compartment" --vcn-id "$vcn" \
    --display-name "$VM_NAME-subnet" --cidr-block 10.0.0.0/24 --dns-label sub \
    --wait-for-state AVAILABLE --query 'data.id' --raw-output)" || die "Could not make the subnet."
  log "Network ready"
fi

# ---------- Image and availability domains ----------
if [[ -z "$instance" ]]; then
  image="$(oci_ compute image list -c "$compartment" --operating-system "Canonical Ubuntu" \
    --operating-system-version "24.04" --shape "$SHAPE" --sort-by TIMECREATED --sort-order DESC \
    --limit 1 --query 'data[0].id' --raw-output 2>/dev/null)"
  [[ -n "$image" && "$image" != null ]] || die "No Ubuntu 24.04 image for $SHAPE."
  mapfile -t domains < <(oci_ iam availability-domain list -c "$compartment" \
    --query 'data[].name' --raw-output | tr -d '[]", ' | grep -v '^$')
  [[ ${#domains[@]} -gt 0 ]] || die "No availability domains found."
  log "Image: $image"
  log "Availability domains: ${domains[*]}"
  log "Sizes to try: $SHAPES (OCPUs:GB), every ${INTERVAL}s"
fi

# ---------- Retry until created ----------
round=0
while [[ -z "$instance" ]]; do
  round=$((round + 1))
  for size in $SHAPES; do
    ocpus="${size%%:*}"; memory="${size##*:}"
    for domain in "${domains[@]}"; do
      output="$(oci_ compute instance launch --no-retry -c "$compartment" \
        --availability-domain "$domain" --display-name "$VM_NAME" \
        --shape "$SHAPE" --shape-config "{\"ocpus\":$ocpus,\"memoryInGBs\":$memory}" \
        --image-id "$image" --subnet-id "$subnet" --assign-public-ip true \
        --boot-volume-size-in-gbs 50 \
        --ssh-authorized-keys-file "$SSH_KEY.pub" \
        --query 'data.id' --raw-output 2>&1)"
      if [[ "$output" =~ ^ocid1\.instance\. ]]; then
        instance="$output"
        log "Created ($ocpus OCPU / $memory GB in ${domain##*:}): $instance"
        break 2
      fi
      if grep -qi 'capacity' <<<"$output"; then
        log "Round $round: no capacity for $ocpus/$memory in ${domain##*:}"
        # Back-to-back launches get "TooManyRequests": space the attempts out.
        sleep "${GAP:-30}"
      elif grep -qi 'TooManyRequests\|"status": 429' <<<"$output"; then
        log "Round $round: Oracle asks to slow down; waiting longer"
        sleep $((INTERVAL * 2))
      elif grep -qi 'LimitExceeded\|QuotaExceeded' <<<"$output"; then
        die "Free limit reached (another A1 VM uses it?). Oracle says: $(tr '\n' ' ' <<<"$output" | head -c 400)"
      else
        die "Unexpected answer from Oracle: $(tr '\n' ' ' <<<"$output" | head -c 600)"
      fi
    done
  done
  [[ -n "$instance" ]] || sleep $((INTERVAL + RANDOM % 30))
done

# ---------- Wait for it and print how to connect ----------
log "Waiting for the VM to start"
for _ in $(seq 60); do
  state="$(oci_ compute instance get --instance-id "$instance" --query 'data."lifecycle-state"' --raw-output)"
  [[ "$state" == RUNNING ]] && break
  sleep 10
done
ip="$(oci_ compute instance list-vnics --instance-id "$instance" --query 'data[0]."public-ip"' --raw-output)"
log "VM $state, public IP: $ip"
cat <<EOF

Add this to ~/.ssh/config:

Host $VM_NAME
  HostName $ip
  User ubuntu
  IdentityFile $SSH_KEY

Then:  ssh $VM_NAME   (wait a minute after RUNNING; type "yes" the first time)
Point your DuckDNS name to $ip, and continue with step 3 of deploy/README.md.
EOF
