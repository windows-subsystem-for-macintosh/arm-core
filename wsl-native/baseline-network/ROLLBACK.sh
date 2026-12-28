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
echo "a60a496c52908f6447b3c8fffeb88db2883b59b70f428f3bf07b067aa9064c7c  gpu-ops/g3/v26/launch_wsl.py" | sha256sum -c -
echo "7122302a67de017c541e151c851e72d3fb2965641f33fc0b5cfce3be7bbd05f2  gpu-ops/g3/v26/render.py" | sha256sum -c -
echo "5419ef4bfcc032d971ffc946c10381bca8bb979f5bf21eea2574a3be95422465  gpu-ops/g3/v26/runner.py" | sha256sum -c -
echo "28373af7b410a40e659bd42adc80e2aef5bba65c872747c5f31fdcb9eb4c481b  gpu-ops/g3/v26/shadow.py" | sha256sum -c -
echo "99701852c0f4825baf7ee19a7365c8ed2525ba0fac621eb6e43b3f4e919924ae  gpu-ops/g3/v26/stage.py" | sha256sum -c -
echo "e0b2fb59f7fcf683b3353ceb8bb4c94f436d1661ccc7b0e0ec3bb1eecaacdf5d  gpu-ops/g3/v26/live_worker.py" | sha256sum -c -
echo "87817c786e7b83abae2fa3345974a85576d71eca7a976ff13f7d3036bbd8b5c2  wsl-native/install.py" | sha256sum -c -
echo "96b4e3a2bb6beb31308ea3325e315a73b64aba39ed9c1f6c738a573e6ffd6b5f  wsl-native/migrate.sh" | sha256sum -c -
echo "0101fa3f9da5d64b0035eab9d354dc097554bf1bb3f40302aff3414e89c04f5d  wsl-native/README.md" | sha256sum -c -
echo "e63d56ac26b4c9f0ea9d34e6e4f63ca869ba9bbe11a161162ad9de86f6e67900  gpu-ops/g3/v26/wsm_network.py" | sha256sum -c -
echo "57895dabc3ae29c4e298a34aa38e57fd8d44161dac24624f38ffa89d443ee0cb  gpu-ops/g3/v26/dev.wsm.network.plist" | sha256sum -c -
echo "a7936c146730507169998a95f11baa05238f68db22de7524fbb7fa4262c5453f  wsl-native/retire.py" | sha256sum -c -
echo "0a8fe91e0e9577b01f218679c81378fbda52286d8a05d15ef0bd19ce51b7b41d  wsl-native/test_baseline.py" | sha256sum -c -
echo "0a9b38c78ec8392c9d333889f776d91c25b12caea308393a9b2cb0ffc9ab973c  $here/baseline-wsl/MODIFIED_FILE.tar.gz" | sha256sum -c -
tar -xzf "$here/baseline-wsl/MODIFIED_FILE.tar.gz"
rm -- "gpu-ops/g3/v26/wsm_network.py"
rm -- "gpu-ops/g3/v26/dev.wsm.network.plist"
rm -- "wsl-native/retire.py"
rm -- "wsl-native/test_baseline.py"
