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
echo "90e7ed9ff3683a40e7fcff209f2d7a5592f89b1807dcb394d63dac20b4fc2257  wsl-native/README.md" | sha256sum -c -
echo "e63d56ac26b4c9f0ea9d34e6e4f63ca869ba9bbe11a161162ad9de86f6e67900  gpu-ops/g3/v26/wsm_network.py" | sha256sum -c -
echo "57895dabc3ae29c4e298a34aa38e57fd8d44161dac24624f38ffa89d443ee0cb  gpu-ops/g3/v26/dev.wsm.network.plist" | sha256sum -c -
echo "a7936c146730507169998a95f11baa05238f68db22de7524fbb7fa4262c5453f  wsl-native/retire.py" | sha256sum -c -
echo "0a8fe91e0e9577b01f218679c81378fbda52286d8a05d15ef0bd19ce51b7b41d  wsl-native/test_baseline.py" | sha256sum -c -
echo "86beeb26c19bb8ccb595d0c3fa6a0b49a9a78189fca266d589896f82da2f600d  WSM-Local.cmd" | sha256sum -c -
echo "75699a4cedaa98dc34a111b0b711e3c2d956a7f4f3b3ad922f06effa678d8e38  wsl-native/local/README.md" | sha256sum -c -
echo "2614982d1ae02ad9459f3758f7a19444e099cf82f11960b3b9ce464979a898e6  wsl-native/local/abi.c" | sha256sum -c -
echo "08a9e8174925b5e7a0a988520b491785baff240e7fd14e6b0efcf2761728b936  wsl-native/local/audit.py" | sha256sum -c -
echo "5fca4bc404c71d75c13aaff8994652c382bdc386b2b66ff20446287c6542403f  wsl-native/local/deploy.sh" | sha256sum -c -
echo "2c1aed478f500230487a400015ab19dc319a0fa27ea790aedd2e713eeeeaea02  wsl-native/local/inputs.sha256" | sha256sum -c -
echo "0b636cfc2926bb37ea3fd2f95b98e6bf9f33539199f65c6193b1a9ebd68630a2  wsl-native/local/layout.ld" | sha256sum -c -
echo "aba279a7c44568e055a899aed971e7c74f02adebcb213dbcd8eac66c77c11238  wsl-native/local/native.py" | sha256sum -c -
echo "c42b670855731f1a9dec26be28f399a3997df6096b0bbae44ae43a59f8dac3c0  wsl-native/local/stage-inputs.sh" | sha256sum -c -
echo "995ec0dded765812bae8b6643c7fd57d8d0a24575cde30e6499c0bf1873e2c27  wsl-native/local/wsm" | sha256sum -c -
echo "4bd1af798fba22c41aa35e9a8c4d9f568b17cdeefbe1ae476e4ebfc1a2bd492f  wsl-native/local/baseline.py" | sha256sum -c -
echo "fc8a2f782e071ffe266141e16f26cf0c8eded80f91dcf7d535e2be853815b2c5  wsl-native/local/desktop.sha256" | sha256sum -c -
echo "9b96fbbe61bdf790516901adb3144b01a9edf487d120dca3f4f10dce9b9ce35b  wsl-native/local/stack.S" | sha256sum -c -
echo "262246e31678d853ae82736bd3f75ac58fa8f69cc7252cfbd71623bb7bcbf464  wsl-native/local/test_tahoe.py" | sha256sum -c -
echo "9d888c209272781a17b7f2bd638da93193374db29d678242bc2d6c9fa243cb78  $here/baseline-tahoe/MODIFIED_FILE.tar.gz" | sha256sum -c -
tar -xzf "$here/baseline-tahoe/MODIFIED_FILE.tar.gz"
