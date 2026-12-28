from pathlib import Path
import tempfile,shutil,subprocess,hashlib,os,tarfile
base=Path(__file__).resolve().parent
root=base.parent
orig=base/'original'
files=[p.relative_to(orig) for p in sorted(orig.rglob('*')) if p.is_file()]
extra=list(map(Path,['gpu-ops/g3/v26/live_worker.py','wsl-native/install.py','wsl-native/migrate.sh','wsl-native/README.md']))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(folder):return {str(p.relative_to(folder)):sha(p) for p in folder.rglob('*') if p.is_file()}
log=(base/'VERIFICATION.txt').open('w')
def run(cmd,cwd):
 r=subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 print('cwd:',cwd,'command:',cmd,'exit:',r.returncode,'stdout:',r.stdout.decode(),'stderr:',r.stderr.decode(),file=log)
 r.check_returncode()
 return r.stdout
with tempfile.TemporaryDirectory() as d:
 d=Path(d)
 a,b,c=d/'a',d/'b',d/'c'
 shutil.copytree(orig,a)
 for f in files:(a/f).chmod(0o644)
 for f in files+extra:
    (b/f).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/f,b/f)
 print("BASELINE hashes:",tree(a),file=log)
 cmd=['python3',str(base/'route.py')]
 before=run(cmd,a)
 print("MODIFIED hashes:",tree(b),file=log)
 after=run(cmd,b)
 assert b"'docker', 'start'" in before and b"'WSM'" in after and b"'tini'" in after
 with tarfile.open(base/'MODIFIED_FILE.tar.gz','w:gz') as tar:
    for f in files+extra:tar.add(b/f,arcname=str(f))
 r=subprocess.run(['git','diff','--no-index','--binary','--no-prefix','a','b'],cwd=d,capture_output=True)
 assert r.returncode==1,r.stderr
 (base/'DIFF_FILE.patch').write_bytes(r.stdout)
 shutil.copytree(a,c)
 run(['git','apply',str(base/'DIFF_FILE.patch')],c)
 assert tree(c)==tree(b)
 rollback=base/'ROLLBACK.sh'
 rollback.write_text("""#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
target=${1:?provide a modified project copy}
test -d "$target"
cd "$target"
""" + ''.join(f'echo "{sha(b/f)}  {f}" | sha256sum -c -\n' for f in files+extra)
 + ''.join(f'cp "$here/original/{f}" "{f}"\n' for f in files)
 + ''.join(f'rm -- "{f}"\n' for f in extra))
 rollback.chmod(0o755)
 print("ROLLBACK",file=log)
 run([str(rollback),str(c)],d)
 assert run(cmd,c)==before and tree(c)==tree(a)
 print("RESTORED hashes:",tree(c),file=log)
 run(['git','apply',str(base/'DIFF_FILE.patch')],c)
 assert tree(c)==tree(b)
 with tarfile.open(base/'MODIFIED_FILE.tar.gz') as tar:
    for f in files+extra:assert hashlib.sha256(tar.extractfile(str(f)).read()).hexdigest()==sha(root/f)
 print("verified: CMD versions, launch_wsl.py distro, runner.boot isolated tini, rollback and reapply",file=log)
 for n in ['MODIFIED_FILE.tar.gz','DIFF_FILE.patch','ROLLBACK.sh']:print(n,sha(base/n),file=log)
log.close()
for n in ['MODIFIED_FILE.tar.gz','DIFF_FILE.patch','VERIFICATION.txt','ROLLBACK.sh']:print(base/n,sha(base/n))

