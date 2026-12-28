# SPDX-License-Identifier: GPL-3.0-or-later
"""Pin the Intel development inputs independently of WSM's ARM64 target."""
import hashlib
import plistlib
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
VERSION = '26.6.2'
BUILD = '25G83'
LABEL = f'macOS Tahoe {VERSION} ({BUILD}) / x86_64'
WORK = Path.home() / 'wsm-x86' / 'tahoe-26' / BUILD
VERSION_FILE = 'System/Library/CoreServices/SystemVersion.plist'
CACHE = 'System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld/dyld_shared_cache_x86_64'


def check_version(root):
    v = plistlib.loads((root / VERSION_FILE).read_bytes())
    actual = (v.get('ProductName'), v.get('ProductVersion'), v.get('ProductBuildVersion'))
    if actual != ('macOS', VERSION, BUILD):
        raise ValueError(f'{LABEL} required; found {actual}')


def listed(manifest):
    for row in (SOURCE / manifest).read_text().splitlines():
        digest, path = row.split()
        if not path.startswith('input/') or '..' in Path(path).parts:
            raise ValueError('invalid input path')
        yield digest, path[6:]


def verify(root, manifest):
    for expected, rel in listed(manifest):
        p = root / rel
        if not p.resolve().is_relative_to(root.resolve()) or not p.is_file():
            raise ValueError(f'missing local input: {rel}')
        with p.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
                raise ValueError(f'{BUILD} hash mismatch: {rel}')
