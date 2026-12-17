#!/usr/bin/env bash
# Print the base URL of a GNU mirror that can actually deliver a tarball.
#
# Why this exists: on 2026-12-17 mirrors.kernel.org stopped answering for /gnu, and
# ftp.gnu.org answered a one-byte range probe and then timed out on the full file
# minutes later. A HEAD or range probe is not evidence that a mirror can deliver, and
# both failures killed a build twenty minutes in. So every mirror is asked for a real
# file, in parallel, and the fastest one that finishes wins.
#
# Usage: scripts/pick_gnu_mirror.sh
#   stdout: chosen mirror base, e.g. https://ftp.nluug.nl/pub/gnu
#   stderr: one line per mirror that worked, and the reason when none did
#   exit:   0 with a mirror on stdout, 1 when no mirror delivered the file
set -uo pipefail

CANARY="mpfr/mpfr-4.2.2.tar.xz"
MIN_BYTES=1000000
TIMEOUT=45

MIRRORS=(
  "https://ftpmirror.gnu.org/gnu"
  "https://mirrors.dotsrc.org/gnu"
  "https://mirror.dogado.de/gnu"
  "https://ftp.nluug.nl/pub/gnu"
  "https://mirrors.ocf.berkeley.edu/gnu"
  "https://mirror.us.leaseweb.net/gnu"
  "https://mirrors.kernel.org/gnu"
  "https://ftp.gnu.org/gnu"
)

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

i=0
for m in "${MIRRORS[@]}"; do
  i=$((i + 1))
  (
    out=$(curl -sS -m "$TIMEOUT" -o "$tmp/body.$i" \
            -w '%{size_download} %{speed_download}' "$m/$CANARY" 2>"$tmp/err.$i" || true)
    size=${out%% *}
    speed=${out##* }
    case "${size:-0}" in ''|*[!0-9]*) size=0 ;; esac
    case "${speed:-0}" in ''|*[!0-9.]*) speed=0 ;; esac
    if [ "$size" -ge "$MIN_BYTES" ]; then
      printf '%s %s\n' "$speed" "$m" > "$tmp/ok.$i"
    else
      printf '%s failed\n' "$m" >&2
    fi
  ) &
done
wait

# Hosts that have already failed a full download from a runner are ranked last:
# ftp.gnu.org passed a one-byte range probe on 2026-12-17 and then timed out on
# gmp-6.3.0 and mpfr-4.2.2 minutes later, which cost two builds. They are still
# used when nothing else answers.
PENALIZED="https://ftp.gnu.org/gnu https://mirrors.kernel.org/gnu"

best=""
best_speed=0
fallback=""
fallback_speed=0
for f in "$tmp"/ok.*; do
  [ -e "$f" ] || continue
  read -r speed m < "$f"
  printf 'mirror ok: %s (%s B/s)\n' "$m" "$speed" >&2
  penalized=0
  for p in $PENALIZED; do
    [ "$m" = "$p" ] && penalized=1
  done
  if [ "$penalized" = 0 ]; then
    if [ -z "$best" ] || awk -v a="$speed" -v b="$best_speed" 'BEGIN{exit !(a>b)}'; then
      best="$m"
      best_speed="$speed"
    fi
  elif [ -z "$fallback" ] || awk -v a="$speed" -v b="$fallback_speed" 'BEGIN{exit !(a>b)}'; then
    fallback="$m"
    fallback_speed="$speed"
  fi
done
if [ -z "$best" ] && [ -n "$fallback" ]; then
  echo "only previously failing mirrors answered; using $fallback anyway" >&2
  best="$fallback"
fi

if [ -z "$best" ]; then
  echo "no GNU mirror delivered $CANARY within ${TIMEOUT}s" >&2
  exit 1
fi
echo "$best"
