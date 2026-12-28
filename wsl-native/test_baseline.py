# SPDX-License-Identifier: GPL-3.0-or-later
import sys,os,unittest,tempfile,plistlib,json,subprocess,hashlib
from pathlib import Path
from unittest.mock import patch
import retire
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'gpu-ops/g3/v26'))
import wsm_network as net


class Link(unittest.TestCase):
    def test_live_plist(self):
        raw=net.render(['10.255.255.254'])
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'57895dabc3ae29c4e298a34aa38e57fd8d44161dac24624f38ffa89d443ee0cb')
        job=plistlib.loads(raw)
        self.assertTrue(job['RunAtLoad'])
        self.assertEqual(job['Label'],'dev.wsm.network')
        subprocess.run(['sh','-n'],input=job['ProgramArguments'][2].encode(),check=True)
    def test_resolvers(self):
        self.assertEqual(net.resolvers("""# local
nameserver 127.0.0.53
nameserver ::1
nameserver 10.255.255.254
nameserver invalid
nameserver 10.255.255.254
nameserver 10.0.0.1 # host
"""),['10.255.255.254','10.0.0.1'])
    def test_sync(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            jobs=root/'Library/LaunchDaemons'
            jobs.mkdir(parents=True)
            p=jobs/net.TEMPLATE.name
            self.assertIn('offline',net.sync(root,[]))
            self.assertFalse(p.exists())
            self.assertEqual(net.sync(root,['10.255.255.254']),'installed')
            self.assertEqual(net.sync(root,['10.255.255.254']),'current')
            self.assertEqual(os.getxattr(p,net.OWNER),bytes(8))
            self.assertEqual(net.sync(root,['10.0.0.1']),'installed')
            self.assertIn('10.0.0.1',p.read_text())
            self.assertNotIn('10.255.255.254',p.read_text())
            p.write_bytes(plistlib.dumps({'Label':'other'}))
            with self.assertRaises(RuntimeError):net.sync(root,['10.0.0.1'])
            self.assertEqual(plistlib.loads(p.read_bytes())['Label'],'other')
    def test_invalid(self):
        with self.assertRaises(ValueError):net.render(['1.1.1.1; bad'])


class Retire(unittest.TestCase):
    def inventory(self,state='exited',name='wsm-mac-g3'):
        def docker(*args):
            if args[0:2]==('volume','ls'):return 'wsm-macos-data\nwsm-ios-data\nother'
            if args[0:2]==('volume','inspect'):
                return json.dumps([{'Driver':'local','Mountpoint':'/var/lib/docker/volumes/'+args[2]+'/_data'}])
            if args[0]=='ps':return '1\n2'
            if args[0]=='inspect':
                return json.dumps([{'Id':'1','Name':'/'+name,'Mounts':[{'Type':'volume','Name':'wsm-macos-data'}],
                                    'State':{'Status':state}},
                                   {'Id':'2','Name':'/other','Mounts':[{'Type':'volume','Name':'other'}]}])
            if args[0]=='image':return 'wsm-idroid:gpu-dev\nother:test\nubuntu:24.04'
            raise AssertionError(args)
        with patch.object(retire,'docker',side_effect=docker):return retire.inventory()
    def test_named_only(self):
        self.assertEqual(self.inventory(),([('wsm-mac-g3','1')],['wsm-ios-data','wsm-macos-data'],['wsm-idroid:gpu-dev']))
    def test_running(self):
        with self.assertRaises(RuntimeError):self.inventory('running')
    def test_other(self):
        with self.assertRaises(RuntimeError):self.inventory(name='not-WSM')
    def test_guard(self):
        compile(retire.GUEST,'guest-check','exec')
        with patch.object(retire.socket,'gethostname',return_value='other'),patch.object(retire.sp,'run') as run:
            with patch.object(sys,'argv',['retire.py','--apply']):
                with self.assertRaises(RuntimeError):retire.main()
            run.assert_not_called()


if __name__=='__main__':unittest.main()
