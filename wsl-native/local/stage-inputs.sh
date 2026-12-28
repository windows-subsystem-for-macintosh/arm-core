#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Verify an existing dataset, or copy only the 30 pinned files from a trusted mounted root.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
if (( $# == 0 )); then exec python3 -B audit.py --baseline; fi
if (( $# != 1 )); then echo 'usage: stage-inputs.sh [absolute-macOS-root]' >&2; exit 2; fi
python3 -B - "$1" <<'PY'
import os, shutil, sys, tempfile
from pathlib import Path
from audit import inspect
from baseline import WORK, listed, check_version
root = Path(sys.argv[1])
if not root.is_absolute():sys.exit('provide an absolute path')
root = root.resolve()
try:
    check_version(root)
except (OSError, ValueError) as e:
    sys.exit(str(e))
dest = WORK / 'input'
if dest.exists():
    if root == dest.resolve():inspect(root,True)
    else:sys.exit(f'{dest} already exists; refusing to overwrite a baseline')
else:
    WORK.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        stage=Path(tmp)/'input'
        for manifest in ('inputs.sha256','desktop.sha256'):
            for _,rel in listed(manifest):
                source=root/rel
                if not source.resolve().is_relative_to(root) or not source.is_file():sys.exit(f'bad source: {rel}')
                dst=stage/rel
                dst.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(source,dst)
        inspect(stage,True)
        stage.rename(dest)
PY
