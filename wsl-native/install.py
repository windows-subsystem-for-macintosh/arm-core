#!/usr/bin/env python3
"""Install a standalone desktop launcher in the migrated MateBook WSM distro."""
import base64,hashlib,os,subprocess,sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'gpu-ops/g3/v26'))
import launch_wsl as lab

LOCAL = r'''
import argparse,os,time,signal
ap=argparse.ArgumentParser(description='WSM desktop | http://127.0.0.1:8081/ | manual sign-in')
ap.add_argument('--check',action='store_true',help='verify the package and Adreno without booting')
ap.add_argument('--hz',type=int,default=60,choices=(24,30,45,60,90,120))
args=ap.parse_args()
run_id=time.strftime('wsm-g3-v26-%Y%m%d-%H%M%S-')+os.urandom(3).hex()
action='audit' if args.check else 'run'
fixture=b''
options=dict(WSM_HZ=str(args.hz),WSM_SCANOUT='adreno',WSM_XFER='ring',WSM_RENDERER='adaptive',
             WSM_RENDERBOX='compat',LP_NUM_THREADS='6',WSM_DEMO='0')
'''
INSTALL = r'''
import os,base64,hashlib
from pathlib import Path
if os.environ.get('WSL_DISTRO_NAME')!='WSM' or not Path('/opt/wsm/base/ready').is_file():
    raise RuntimeError('WSM has not been migrated')
os.umask(0o077)
data=base64.b64decode(payload,validate=True)
if hashlib.sha256(data).hexdigest()!=digest:raise RuntimeError('package digest mismatch')
for path,content,mode in [(Path('/opt/wsm')/(digest+'.zip'),data,0o600),
                          (Path('/usr/local/bin/wsm'),launcher.encode(),0o700)]:
    tmp=path.with_name(path.name+'.new')
    tmp.write_bytes(content)
    tmp.chmod(mode)
    tmp.replace(path)
print('Installed /usr/local/bin/wsm',digest)
'''
def main():
    cmd=['ssh','-T','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=10',lab.REMOTE]
    if subprocess.check_output(cmd+['hostname']).decode().strip().upper()!=lab.EXPECTED:
        raise RuntimeError('Unexpected MateBook')
    os.environ.update(WSM_RENDERER='adaptive',WSM_PRESET='compact',WSM_SCHEDULE='hybrid',WSM_SCANOUT='adreno',
                      WSM_XFER='ring',WSM_NATIVE_WINDOW='0',WSM_DEMO='0')
    data=lab.bundle()
    digest=hashlib.sha256(data).hexdigest()
    launcher=('#!/usr/bin/python3 -I\n'+LOCAL+lab.HEADER+f'digest={digest!r}\n'
              +"blob=(Path('/opt/wsm')/(digest+'.zip')).read_bytes()\n"+lab.STAGE+
              "\nprint((folder/'status.json').read_text(),flush=True)\nsys.exit(rc)\n")
    compile(launcher,'wsm','exec')
    program=f'payload={base64.b64encode(data)!r}\ndigest={digest!r}\nlauncher={launcher!r}\n'+INSTALL
    subprocess.run(cmd+['wsl.exe','-d','WSM','-u','root','--exec','python3','-'],input=program.encode(),check=True)

if __name__=='__main__':main()
