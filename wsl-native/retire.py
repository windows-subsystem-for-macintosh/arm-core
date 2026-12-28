#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""MateBook only: retire the named WSM Docker guests, never the WSL distributions."""
import argparse
import json
import os
import re
import shutil
import socket
import subprocess as sp
import time
from pathlib import Path

VOLUMES = {'wsm-macos-data','wsm-macos-data-g3','wsm-macos-data-g3-v10','wsm-ios-data'}
SNAP = Path('/home/huawei/wsm/snapshots/wsm-macos-data-g3.20261225.tar.gz')
GUEST = r"""
from pathlib import Path
import os,hashlib,plistlib,json,sys
if os.environ.get('WSL_DISTRO_NAME')!='WSM':sys.exit('wrong WSL distro')
for f in ('/data/.wsm-v10-copy','/data/root/.system-volume','/data/root/private/var/.data-volume',
          '/usr/local/bin/wsm','/opt/wsm/base/ready'):
    p=Path(f)
    if not p.is_file() or p.resolve()!=p or p.stat().st_dev!=Path('/').stat().st_dev:sys.exit('not standalone: '+f)
sha=hashlib.sha256(Path('/opt/wsm/base/build/ikernel').read_bytes()).hexdigest()
if sha!='13a11ed951f2ad6bb9a66993ebf854848e7a92cb9bffea35ebdd3c23f2dc3e05':sys.exit('wrong kernel')
job=Path('/data/root/Library/LaunchDaemons/dev.wsm.network.plist')
if not job.is_file() or plistlib.loads(job.read_bytes())['Label']!='dev.wsm.network':sys.exit('check WSM network first')
for p in Path('/root/wsm/logs').glob('wsm-g3-v26-*/**/gate.json'):
    if json.loads(p.read_bytes()).get('phase')=='desktop':
        print('Verified WSM desktop:',p,'kernel',sha)
        break
else:sys.exit('no WSM desktop evidence')
"""

def require(ok,message):
    if not ok:raise RuntimeError(message)


def docker(*args):
    return sp.check_output(['docker','--host','unix:///var/run/docker.sock',*args],text=True).strip()


def inventory():
    volumes=VOLUMES.intersection(docker('volume','ls','-q').splitlines())
    for vol in volumes:
        entry=json.loads(docker('volume','inspect',vol))[0]
        require(entry['Driver']=='local' and not entry.get('Options') and
                entry['Mountpoint']=='/var/lib/docker/volumes/'+vol+'/_data','nonstandard volume: '+vol)
    names=[]
    ids=docker('ps','-aq','--no-trunc').splitlines()
    for i in range(0,len(ids),16):
        for rec in json.loads(docker('inspect','--type','container',*ids[i:i+16])):
            mounts={m.get('Name') for m in rec['Mounts'] if m['Type']=='volume'}
            name=rec['Name'].lstrip('/')
            builder=(name=='wsm-gpu-builder' and rec.get('Config',{}).get('Image')=='debian:bookworm-slim'
                     and any(m.get('Source')=='/home/huawei/wsm/iDroid' and m.get('Destination')=='/work'
                             for m in rec['Mounts']))
            if not builder and not mounts.intersection(volumes):continue
            require((builder or re.fullmatch(r'wsm-(?:mac|ios|g[0-9]+)(?:[-_.a-zA-Z0-9]*)',name))
                    and rec['State']['Status'] in ('exited','created','dead'),
                    'review active or unrecognized container first: '+name)
            names.append((name,rec['Id']))
    tags=sorted(t for t in docker('image','ls','--format','{{.Repository}}:{{.Tag}}').splitlines()
                if re.fullmatch(r'wsm-idroid:[a-zA-Z0-9_.-]+',t))
    if 'ghcr.io/tiann/idroid:latest' in docker('image','ls','--format','{{.Repository}}:{{.Tag}}').splitlines():
        if docker('image','inspect','-f','{{.Id}}','ghcr.io/tiann/idroid:latest')=='sha256:52f53e72af9a30fb9a395c7061ece3f38149b3169ceee6c448e807be3e8efdcd':
            tags.append('ghcr.io/tiann/idroid:latest')
    return names,sorted(volumes),tags


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    require(socket.gethostname().upper()=='DESKTOP-FS5IFNH' and
            os.environ.get('WSL_DISTRO_NAME')=='Ubuntu-24.04' and Path.home()==Path('/home/huawei'),
            'expected original Ubuntu on MateBook')
    sp.run(['wsl.exe','-d','WSM','-u','root','--exec','python3','-'],input=GUEST.encode(),check=True,timeout=60)
    if not Path('/var/run/docker.sock').is_socket() and args.apply:
        sp.run(['sudo','-n','service','docker','start'],check=True,timeout=90)
        for _ in range(30):
            if Path('/var/run/docker.sock').is_socket():break
            time.sleep(1)
    if SNAP.exists() or SNAP.is_symlink():
        require(SNAP.resolve()==SNAP and SNAP.is_file() and SNAP.stat().st_size==13989489849,
                'unexpected snapshot; review manually')
    before=shutil.disk_usage('/').free
    print('Free bytes before:',before,'Windows:',shutil.disk_usage('/mnt/c').free,flush=True)
    containers,volumes,tags=inventory()
    print('Old containers:',[n for n,_ in containers],'volumes:',volumes,'tags:',tags,
          'snapshot:',str(SNAP) if SNAP.exists() else None,flush=True)
    if not args.apply:return
    for name,cid in containers:
        print('Remove',name,docker('rm',cid),flush=True)
    for vol in volumes:
        print('Remove volume',docker('volume','rm',vol),flush=True)
    if SNAP.exists():
        SNAP.unlink()
        print('Removed snapshot',SNAP,flush=True)
    for tag in tags:
        if docker('ps','-aq','--filter','ancestor='+tag):
            print('Keep referenced image',tag)
        else:
            print(docker('image','rm','--no-prune',tag),flush=True)
    require(not inventory()[1] and not SNAP.exists(),'legacy guest data still present')
    print('Ubuntu released bytes:',shutil.disk_usage('/').free-before,flush=True)
    sp.run(['sudo','-n','fstrim','-v','/'],timeout=180)
    print('Windows free bytes after TRIM:',shutil.disk_usage('/mnt/c').free,flush=True)


if __name__=='__main__':main()
