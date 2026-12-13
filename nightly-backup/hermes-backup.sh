#!/usr/bin/env bash
# Nightly backup: PostgreSQL (hindsight DB) + ~/.hermes (config/state) + unit files.
# Local only; for off-box copies, rsync /var/backups/hermes off the host.
set -uo pipefail

umask 077
BACKUPS=/var/backups/hermes
RETENTION_DAYS=14
STAMP="$(date +%Y%m%d-%H%M%S)"
WORK="$(mktemp -d)"
OUT="$BACKUPS/hermes-$STAMP.tar.gz"

cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

mkdir -p "$BACKUPS"
chmod 0700 "$BACKUPS"

logger -t hermes-backup "backup started ($STAMP)"

# --- 1. PostgreSQL dump (custom format, compressed) ---
if su - postgres -c "pg_dump -Fc -d hindsight" > "$WORK/hindsight.pgdump"; then
  echo "pg_dump: ok ($(stat -c%s "$WORK/hindsight.pgdump") bytes)"
else
  echo "pg_dump: FAILED"
  exit 1
fi

# --- 2. Config/state snapshot (excludes caches & binaries) ---
mkdir -p "$WORK/root-home"
rsync -a \
  --exclude 'cache/' \
  --exclude 'hermes-agent/' \
  --exclude 'tools/' \
  --exclude 'installs/' \
  --exclude '.cache/' \
  --exclude 'backups/' \
  /root/.hermes/ "$WORK/root-home/.hermes/" 2>&1 | grep -vE '^sending incremental|^$' | head -5

# Guard: the .hermes tree MUST be present. A silent empty rsync (e.g. SELinux
# blocking the system manager) must fail the backup loudly, never ship a stub.
if [ ! -f "$WORK/root-home/.hermes/config.yaml" ]; then
  echo "BACKUP ABORT: ~/.hermes/config.yaml missing from staging (rsync failed?)"
  exit 1
fi

rsync -a /root/.hindsight/ "$WORK/root-home/.hindsight/" 2>/dev/null || true
mkdir -p "$WORK/root-home/.config/systemd/user"
cp -a /root/.config/systemd/user/*.service /root/.config/systemd/user/*.timer \
      "$WORK/root-home/.config/systemd/user/" 2>/dev/null || true
cp -a /etc/ssh/sshd_config.d/01-hardening.conf /etc/fail2ban/jail.d/sshd.local \
      /etc/sysctl.d/99-hardening.conf /etc/dnf/automatic.conf \
      "$WORK/" 2>/dev/null || true

# --- 3. Integrity manifest + archive ---
(cd "$WORK" && find . -type f -exec sha256sum {} + > manifest.sha256)
tar -C "$WORK" -czf "$OUT" . 2>/dev/null

# --- 4. Retention ---
find "$BACKUPS" -name 'hermes-*.tar.gz' -mtime +"$RETENTION_DAYS" -delete

logger -t hermes-backup "backup complete: $OUT ($(stat -c%s "$OUT") bytes)"
echo "BACKUP_OK $OUT $(stat -c%s "$OUT")"
