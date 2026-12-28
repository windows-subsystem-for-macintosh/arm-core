from pathlib import Path
import ast
base=Path('gpu-ops/g3/v26')
for p in sorted(Path('.').glob('WSM-*.cmd')):
 print(p.name, next(x for x in p.read_text().splitlines() if x.startswith('wsl.exe')))
for name in ('launch_wsl','runner','render','desktopctl','stage','live_worker','shadow'):
 p=base/(name+'.py')
 if not p.exists():continue
 src=p.read_text()
 ast.parse(src)
 if name=='launch_wsl':print(next(x.strip() for x in src.splitlines() if 'wsl.exe' in x))
 if name=='runner':
    call=next(x for x in ast.walk(ast.parse(src)) if isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id=='attached' for y in x.targets) and isinstance(x.value,ast.Call))
    print(ast.unparse(call))

print('en0=managed' if 'wsm_network.sync(' in (base/'runner.py').read_text() and
      (base/'dev.wsm.network.plist').exists() else 'en0=missing')

entry=Path('WSM-Local.cmd')
if entry.exists():
 assert 'wsl.exe -d WSM-Local' in entry.read_text() and 'ssh' not in entry.read_text()
 launcher=Path('wsl-native/local/wsm').read_text()
 assert 'root=/opt/wsm/tahoe-25G83' in launcher and 'qemu' not in launcher
 print('legacy=' + ('enabled' if '--legacy' in launcher and '/opt/wsm/native' in launcher else 'absent'))
 assert 'mac_entry' in Path('wsl-native/local/abi.c').read_text()
 print('local=WSM-Local native-x86_64')
 cfg=Path('wsl-native/local/baseline.py')
 if cfg.exists():
    import runpy
    baseline=runpy.run_path(str(cfg))
    assert baseline['BUILD']=='25G83' and baseline['VERSION']=='26.6.2'
    print('x86-baseline='+baseline['LABEL'])
 else:
    assert '26B131' in Path('wsl-native/local/native.py').read_text()
    print('x86-baseline=macOS 27.2.1 (26B131)')
else: print('local=absent')
