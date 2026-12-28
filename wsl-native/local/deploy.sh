#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
umask 077
cd "$(dirname "$0")"
src=$PWD
export PATH=/mnt/c/Windows/System32:$PATH
work=$(python3 -B -c 'from baseline import WORK; print(WORK)')
test "$(uname -m)" = x86_64
# A failed input audit or link leaves both installed runtimes untouched.
python3 -B audit.py --baseline | tee "$work/architecture.txt"
python3 -B native.py
cp "$work"/{build.json,architecture.txt} "$src"/{inputs.sha256,desktop.sha256} "$work/native/"
cd "$work/native"
files=(echo hostname pwd uname true false printenv basename dirname yes what architecture.txt build.json inputs.sha256 desktop.sha256)
sha256sum "${files[@]}" > SHA256SUMS
release=25G83-$(sha256sum SHA256SUMS | cut -c1-16)
win(){ wsl.exe -d WSM-Local -u root --cd / --exec "$@"; }
dest="/opt/wsm/releases/$release"
win /bin/sh -ec 'test "$(uname -m)" = x86_64; test ! -e /home/wsm/pid; mkdir -p "$1"; chmod 755 "$1"' sh "$dest" </dev/null
tar --mode='u+rwX,go+rX,go-w' --owner=0 --group=0 -cf - "${files[@]}" SHA256SUMS | win /usr/bin/tar -C "$dest" -xpf -
# Bind the launcher to exactly the tested content-addressed directory.
sed "s@^root=/opt/wsm/tahoe-25G83@root=$dest@" "$src/wsm" | win /bin/dd of=/usr/local/bin/wsm.next
win /bin/chmod 755 /usr/local/bin/wsm.next </dev/null
wsl.exe -d WSM-Local --cd /home/wsm --exec /usr/local/bin/wsm.next --check </dev/null
win /bin/mv -f /usr/local/bin/wsm.next /usr/local/bin/wsm </dev/null
printf 'Active: %s\n' "$dest"
