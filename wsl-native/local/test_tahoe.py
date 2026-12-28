# SPDX-License-Identifier: GPL-3.0-or-later
import plistlib
import struct
import tempfile
import unittest
from pathlib import Path
from audit import slices
from baseline import BUILD, LABEL, VERSION, VERSION_FILE, WORK, CACHE, check_version, listed, verify
from native import intel, parse


class Tahoe(unittest.TestCase):
    def test_release(self):
        self.assertEqual((VERSION,BUILD),('26.6.2','25G83'))
        self.assertIn('x86_64',LABEL)
        check_version(WORK/'input')

    def test_reject_old_or_mixed(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            p=root/VERSION_FILE
            p.parent.mkdir(parents=True)
            for v,b in [('27.2.1','26B131'),('26.6.2','26B131'),('26.6','25G72')]:
                p.write_bytes(plistlib.dumps(dict(ProductName='macOS',ProductVersion=v,ProductBuildVersion=b)))
                with self.assertRaises(ValueError):check_version(root)

    def test_pinned_commands(self):
        verify(WORK/'input','inputs.sha256')
        items=list(listed('inputs.sha256'))
        self.assertEqual(len(items),11)
        for _,rel in items:
            p=WORK/'input'/rel
            self.assertIn('x86_64',slices(p))
            _,entry,_=parse(intel(p.read_bytes()))
            self.assertGreater(entry,0)

    def test_mismatch(self):
        first=next(listed('inputs.sha256'))[1]
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/first
            p.parent.mkdir(parents=True)
            p.write_bytes(b'not a valid input')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):verify(Path(td),'inputs.sha256')

    def test_arm_only(self):
        data=struct.pack('>7I',0xcafebabe,1,0x100000c,2,28,0,0)
        with self.assertRaisesRegex(ValueError,'x86_64 slice absent'):intel(data)

    def test_cache_inventory(self):
        names={path for _,path in listed('desktop.sha256')}
        self.assertEqual(len(names),19)
        for suffix in ('','.01','.02','.03','.04','.05','.06','.map','.atlas'):
            self.assertIn(CACHE+suffix,names)


if __name__=='__main__':unittest.main()
