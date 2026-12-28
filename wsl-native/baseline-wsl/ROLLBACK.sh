#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
target=${1:?provide a modified project copy}
test -d "$target"
cd "$target"
echo "988d93f49151213912b499a7c4202a3051a8a785cba7c2cf27d1be558753b7c5  WSM-Adreno.cmd" | sha256sum -c -
echo "d827f651de16308a21094fb1b1440b31b6c572ad0b98ba923342e09900f25194  WSM-Finder.cmd" | sha256sum -c -
echo "bfce892ffeb2a7503e40981a75382bfc6967df850ad05dceba6cef09b7ddde88  WSM-MateBook-120.cmd" | sha256sum -c -
echo "cf51ffad04bcb2cc5b3192bfbba0b0e5065fd21b338f7a11df8d72866a96d8e0  WSM-MetalD3D-Fast.cmd" | sha256sum -c -
echo "454d07ec9fa3d8757fdc7e47e44f9c70b6a019016c593b2b008592cf273a68dd  WSM-MetalD3D-Window.cmd" | sha256sum -c -
echo "c8ec6b0e770086d3ba2a0fe31036ef27b01fee53f43ac140bbbece8404842137  WSM-MetalD3D.cmd" | sha256sum -c -
echo "d6f4c1a7f977f5e1014608e92793a5b487c33882fd8c7e28feea4b3f16fbf726  gpu-ops/g3/v26/desktopctl.py" | sha256sum -c -
echo "2bd60a4e6b0be727ef1cfe578a89d5ba0b6124d9f4551afd03c119451bd0a6d0  gpu-ops/g3/v26/launch_wsl.py" | sha256sum -c -
echo "7122302a67de017c541e151c851e72d3fb2965641f33fc0b5cfce3be7bbd05f2  gpu-ops/g3/v26/render.py" | sha256sum -c -
echo "9728a88d8b4365e06c839d33657aaf0b91f8b06a5d4f83e909fa0906dd3c1e8d  gpu-ops/g3/v26/runner.py" | sha256sum -c -
echo "28373af7b410a40e659bd42adc80e2aef5bba65c872747c5f31fdcb9eb4c481b  gpu-ops/g3/v26/shadow.py" | sha256sum -c -
echo "99701852c0f4825baf7ee19a7365c8ed2525ba0fac621eb6e43b3f4e919924ae  gpu-ops/g3/v26/stage.py" | sha256sum -c -
echo "e0b2fb59f7fcf683b3353ceb8bb4c94f436d1661ccc7b0e0ec3bb1eecaacdf5d  gpu-ops/g3/v26/live_worker.py" | sha256sum -c -
echo "87817c786e7b83abae2fa3345974a85576d71eca7a976ff13f7d3036bbd8b5c2  wsl-native/install.py" | sha256sum -c -
echo "96b4e3a2bb6beb31308ea3325e315a73b64aba39ed9c1f6c738a573e6ffd6b5f  wsl-native/migrate.sh" | sha256sum -c -
echo "59e9f93d3b0306afbbeadbfd1bcbb17ed56686e110244e99b724eb3bfaa5a221  wsl-native/README.md" | sha256sum -c -
cp "$here/original/WSM-Adreno.cmd" "WSM-Adreno.cmd"
cp "$here/original/WSM-Finder.cmd" "WSM-Finder.cmd"
cp "$here/original/WSM-MateBook-120.cmd" "WSM-MateBook-120.cmd"
cp "$here/original/WSM-MetalD3D-Fast.cmd" "WSM-MetalD3D-Fast.cmd"
cp "$here/original/WSM-MetalD3D-Window.cmd" "WSM-MetalD3D-Window.cmd"
cp "$here/original/WSM-MetalD3D.cmd" "WSM-MetalD3D.cmd"
cp "$here/original/gpu-ops/g3/v26/desktopctl.py" "gpu-ops/g3/v26/desktopctl.py"
cp "$here/original/gpu-ops/g3/v26/launch_wsl.py" "gpu-ops/g3/v26/launch_wsl.py"
cp "$here/original/gpu-ops/g3/v26/render.py" "gpu-ops/g3/v26/render.py"
cp "$here/original/gpu-ops/g3/v26/runner.py" "gpu-ops/g3/v26/runner.py"
cp "$here/original/gpu-ops/g3/v26/shadow.py" "gpu-ops/g3/v26/shadow.py"
cp "$here/original/gpu-ops/g3/v26/stage.py" "gpu-ops/g3/v26/stage.py"
rm -- "gpu-ops/g3/v26/live_worker.py"
rm -- "wsl-native/install.py"
rm -- "wsl-native/migrate.sh"
rm -- "wsl-native/README.md"
