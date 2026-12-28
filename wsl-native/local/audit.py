# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect a local macOS root; --baseline also verifies the pinned Intel inputs."""
import argparse
import plistlib
import struct
import sys
from pathlib import Path
from baseline import LABEL, WORK, CACHE, VERSION_FILE, check_version, verify

CPU={0x01000007:'x86_64',0x0100000c:'arm64',7:'i386',12:'arm'}
KEYS=['System/Library/Kernels/kernel','usr/lib/dyld','bin/ls','usr/bin/uname','sbin/launchd',
      'System/Library/CoreServices/loginwindow.app/Contents/MacOS/loginwindow',
      'System/Library/CoreServices/Finder.app/Contents/MacOS/Finder',
      'System/Library/PrivateFrameworks/SkyLight.framework/Versions/A/Resources/WindowServer']


def arch(cpu,sub):
    if cpu==0x0100000c and sub&0xffffff==2:return 'arm64e'
    return CPU.get(cpu,hex(cpu))


def slices(p):
    if not p.is_file():return []
    with p.open('rb') as fp:b=fp.read(4096)
    if len(b)<12:return []
    magic,n=struct.unpack_from('>II',b)
    if magic in (0xcafebabe,0xcafebabf):
        stride=20 if magic==0xcafebabe else 32
        if n>64 or 8+n*stride>len(b):return []
        return [arch(*struct.unpack_from('>II',b,8+i*stride)) for i in range(n)]
    if magic in (0xcffaedfe,0xcefaedfe):return [arch(*struct.unpack_from('<II',b,4))]
    return []


def intel_efi(p):
    if not p.is_file():return False
    with p.open('rb') as f:
        head=f.read(64)
        if len(head)!=64 or head[:2]!=b'MZ':return False
        f.seek(struct.unpack_from('<I',head,60)[0])
        return f.read(6)==b'PE\0\0\x64\x86'


def inspect(root,strict=False):
    v=plistlib.loads((root/VERSION_FILE).read_bytes())
    print('Source:',v['ProductName'],v['ProductVersion'],v['ProductBuildVersion'])
    if strict:
        check_version(root)
        check_version(root/'System/Volumes/Preboot/Cryptexes/OS')
        verify(root,'inputs.sha256')
        verify(root,'desktop.sha256')
        print('Pinned baseline:',LABEL)
    missing=[]
    for key in KEYS:
        names=slices(root/key)
        print('/'+key,', '.join(names) or 'missing')
        if 'x86_64' not in names:missing.append(Path(key).name)
    ok=intel_efi(root/'System/Library/CoreServices/boot.efi')
    print('boot.efi:', 'x86_64 PE' if ok else 'not found or wrong CPU')
    if not ok:missing.append('boot.efi')
    cache=root/CACHE
    magic=None
    if cache.is_file():
        with cache.open('rb') as fp:magic=fp.read(16)
    if magic==b'dyld_v1  x86_64\0':
        print('Intel dyld cache:',CACHE)
    else:missing.append('dyld_shared_cache_x86_64')
    if missing:
        print('Missing:',', '.join(missing))
        if strict:raise ValueError('incomplete Intel baseline')
    elif strict:
        images=set((root/(CACHE+'.map')).read_text().splitlines())
        needed={'/usr/lib/libSystem.B.dylib',
                '/System/Library/Frameworks/CoreFoundation.framework/Versions/A/CoreFoundation',
                '/System/Library/Frameworks/AppKit.framework/Versions/C/AppKit',
                '/System/Library/PrivateFrameworks/SkyLight.framework/Versions/A/SkyLight'}
        if not needed.issubset(images):
            raise ValueError('missing cache map entries: '+', '.join(sorted(needed-images)))
        print('Cache map: libSystem, CoreFoundation, AppKit, SkyLight')
        print('30 pinned input files verified. Desktop port not implemented.')
    else:print('Intel headers present; integrity and desktop boot not tested.')


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('root',nargs='?',type=Path,default=WORK/'input')
    ap.add_argument('--baseline',action='store_true')
    args=ap.parse_args()
    try:inspect(args.root.resolve(),args.baseline)
    except (KeyError,OSError,ValueError,plistlib.InvalidFileException) as e:
        print(f'Input rejected: {e}',file=sys.stderr)
        return 4
    return 0


if __name__=='__main__':sys.exit(main())
