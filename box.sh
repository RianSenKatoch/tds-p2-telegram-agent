#!/bin/bash
# Runs Python (read from stdin) in a locked room: no Windows drives, no home folder, no Windows programs.
T="${1:-120}"; W="$HOME/p2sandbox"; mkdir -p "$W/work" "$W/pkgs"
CODE="$(mktemp "$W/work/.run_XXXXXX.py")"; cat > "$CODE"; N="$(basename "$CODE")"
DNS="$(cat /etc/resolv.conf)"
env -i PATH=/usr/bin:/bin W="$W" N="$N" T="$T" DNS="$DNS" unshare -Urm --pid --fork --kill-child bash -c '
set -e
mount --make-rprivate /
mount -t tmpfs none /tmp; mkdir -p /tmp/work /tmp/pkgs
mount --bind "$W/work" /tmp/work; mount --bind "$W/pkgs" /tmp/pkgs
for d in /mnt /home /root /run /media; do [ -d $d ] && mount -t tmpfs none $d; done
L="$(readlink -f /etc/resolv.conf || true)"; [ -n "$L" ] || L="$(readlink -m /etc/resolv.conf)"
mkdir -p "$(dirname "$L")" 2>/dev/null || true; [ -e "$L" ] || printf "%s\n" "$DNS" > "$L"
[ -e /init ] && mount --bind /dev/null /init
mount -t proc proc /proc
ulimit -v 2500000 -f 400000
cd /tmp/work
exec unshare -Urm env -i PATH=/usr/bin:/bin HOME=/tmp/work PYTHONPATH=/tmp/pkgs LANG=C.UTF-8 OPENBLAS_NUM_THREADS=2 timeout -k 5 "$T" python3 "$N"
'
R=$?; rm -f "$CODE"; exit $R
