#!/bin/bash
# One-time migration on the MateBook, from the original Ubuntu-24.04.
set -euo pipefail
test "$(hostname | tr a-z A-Z)" = DESKTOP-FS5IFNH
test "$(uname -m)" = aarch64
image=sha256:63f4f6e9000d9ffa69f6741b43d7aff30c10cffd99948a4e19be59ab66bca34a
vol=wsm-macos-data-g3-v10
src=$(docker volume inspect -f '{{.Mountpoint}}' "$vol")
old=$HOME/wsm/logs/wsm-g3-v26-20261227-125309-5fe7e5
echo "13a11ed951f2ad6bb9a66993ebf854848e7a92cb9bffea35ebdd3c23f2dc3e05  $old/build/ikernel" | sha256sum -c -
test -z "$(docker ps -q --filter volume=$vol)"
sudo -n test -f "$src/.wsm-v10-copy"
base=/mnt/c/Users/HUAWEI/AppData/Local/WSM
cd "$base"
test ! -e Distro
test $(df -B1 . | awk 'END{print $4}') -gt 45000000000
tmp=$(mktemp -d "$base/import.XXXXXX")
cid=$(docker create --pull=never --network none "$image")
trap 'docker rm -v "$cid" >/dev/null; rm -f "$tmp/base.tar"; rmdir "$tmp"' EXIT
docker export -o "$tmp/base.tar" "$cid"
wsl.exe --import WSM "$(wslpath -w "$base/Distro")" "$(wslpath -w "$tmp/base.tar")" --version 2 </dev/null
native(){ wsl.exe -d WSM -u root --exec "$@"; }
native mkdir -p /data /opt/wsm/base /root/wsm/logs </dev/null
tar -C "$old" -cf - inputs.json build/ikernel | native tar -C /opt/wsm/base -xf -
rel=root/private/var/protected/trustd/private/FFFFEEEE-DDDD-CCCC-BBBB-AAAA0000011A
ref=$(docker volume inspect -f '{{.Mountpoint}}' wsm-macos-data)
native mkdir /ref </dev/null
sudo -n tar --xattrs -C "$ref" -cf - "$rel" | native tar --xattrs -C /ref -xf -
echo 'Copying private guest disk'
sudo -n tar --sparse --xattrs --acls --numeric-owner -C "$src" -cf - . | native tar --xattrs --acls --numeric-owner -C /data -xf -
test -z "$(docker ps -q --filter volume=$vol)"
native test -f /data/.wsm-v10-copy </dev/null
native test -f /data/root/.system-volume </dev/null
native test -f /data/root/private/var/.data-volume </dev/null
native touch /opt/wsm/base/ready </dev/null
echo 'WSM migration complete'
