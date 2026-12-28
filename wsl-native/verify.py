from pathlib import Path
import tempfile,shutil,subprocess,hashlib,os,tarfile
base=Path(__file__).resolve().parent
root=base.parent
orig=base/'baseline-tahoe/MODIFIED_FILE.tar.gz'
with tarfile.open(orig) as tar:
 files=[Path(x) for x in tar.getnames()]
extra=sorted(p.relative_to(root) for p in (base/'local').iterdir()
             if p.is_file() and p.relative_to(root) not in files)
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
 with tarfile.open(orig) as tar:tar.extractall(a,filter='data')
 for f in files:(a/f).chmod(0o644)
 for f in files+extra:
    (b/f).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/f,b/f)
 sample=Path.home()/'wsm-x86'
 def linked_check(tree_dir):
    # Use only the Tahoe input tree. Never write to either.
    with tempfile.TemporaryDirectory() as t:
        work=Path(t)/'wsm-x86'
        for sub in ['tahoe-26/25G83/input']:
            (work/sub).parent.mkdir(parents=True,exist_ok=True)
            (work/sub).symlink_to(sample/sub,target_is_directory=True)
        run(['env','HOME='+t,'python3','-B','wsl-native/local/native.py'],tree_dir)
        binaries=list(work.glob('**/native/uname'))
        assert len(binaries)==1
        print('selected=',binaries[0].parent.relative_to(work),file=log)
        assert run([str(binaries[0]),'-m'],tree_dir)==b'x86_64\n'
        return binaries[0].parent.relative_to(work)
 print("BASELINE hashes:",tree(a),file=log)
 cmd=['python3',str(base/'route.py')]
 before=run(cmd,a)
 old=linked_check(a)
 assert old==Path("tahoe-26/25G83/native")
 print("MODIFIED hashes:",tree(b),file=log)
 after=run(cmd,b)
 assert linked_check(b)==Path("tahoe-26/25G83/native")
 assert b"legacy=enabled" in before and b"legacy=absent" in after
 assert all(b"x86-baseline=macOS Tahoe 26.6.2 (25G83)" in x for x in (before,after)) and b"en0=managed" in before and b"en0=managed" in after
 with tarfile.open(base/'MODIFIED_FILE.tar.gz','w:gz') as tar:
    for f in files+extra:tar.add(b/f,arcname=str(f))
 r=subprocess.run(['git','diff','--no-index','--binary','--no-prefix','a','b'],cwd=d,capture_output=True)
 assert r.returncode==1,r.stderr
 (base/'DIFF_FILE.patch').write_bytes(r.stdout)
 shutil.copytree(a,c)
 run(['git','-c','core.whitespace=cr-at-eol','apply',str(base/'DIFF_FILE.patch')],c)
 assert tree(c)==tree(b)
 rollback=base/'ROLLBACK.sh'
 rollback.write_text("""#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
target=${1:?provide a modified project copy}
test -d "$target"
cd "$target"
""" + ''.join(f'echo "{sha(b/f)}  {f}" | sha256sum -c -\n' for f in files+extra)
 + f'echo "{sha(orig)}  $here/baseline-tahoe/MODIFIED_FILE.tar.gz" | sha256sum -c -\ntar -xzf "$here/baseline-tahoe/MODIFIED_FILE.tar.gz"\n' 
 + ''.join(f'rm -- "{f}"\n' for f in extra))
 rollback.chmod(0o755)
 print("ROLLBACK",file=log)
 run([str(rollback),str(c)],d)
 assert run(cmd,c)==before and tree(c)==tree(a) and linked_check(c)==old
 print("RESTORED hashes:",tree(c),file=log)
 run(['git','-c','core.whitespace=cr-at-eol','apply',str(base/'DIFF_FILE.patch')],c)
 assert tree(c)==tree(b) and run(cmd,c)==after
 with tarfile.open(base/'MODIFIED_FILE.tar.gz') as tar:
    for f in files+extra:assert hashlib.sha256(tar.extractfile(str(f)).read()).hexdigest()==sha(root/f)
 run(['python3','-B','wsl-native/test_baseline.py','-v'],b)
 for item in (b/'wsl-native/local').glob('*.sh'):run(['bash','-n',str(item)],b)
 run(['sh','-n','wsl-native/local/wsm'],b)
 run(['gcc','-Wall','-Wextra','-Werror','-fsyntax-only','wsl-native/local/abi.c'],b)
 for script in (b/'wsl-native/local').glob('*.py'):compile(script.read_bytes(),str(script),'exec')
 run(['python3','-B','wsl-native/local/test_tahoe.py','-v'],b)
 run(['python3','-B','wsl-native/local/audit.py','--baseline'],b)
 print("verified: legacy route removed, source rollback and reapply; Tahoe 25G83 build and ARM route unchanged",file=log)
 for n in ['MODIFIED_FILE.tar.gz','DIFF_FILE.patch','ROLLBACK.sh']:print(n,sha(base/n),file=log)
log.close()
for n in ['MODIFIED_FILE.tar.gz','DIFF_FILE.patch','VERIFICATION.txt','ROLLBACK.sh']:print(base/n,sha(base/n))

