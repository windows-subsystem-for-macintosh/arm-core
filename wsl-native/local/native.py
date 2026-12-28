# SPDX-License-Identifier: GPL-3.0-or-later
"""Link the pinned Tahoe Intel command slices as ELF; no CPU translator."""
import hashlib, json, os, platform, struct, subprocess, tempfile
from pathlib import Path
SRC = Path(__file__).resolve().parent
from baseline import LABEL, WORK, check_version, listed
SYMS = {('_'+s):s for s in """
err errx exit ferror fflush fwrite getenv getopt optind optarg printf
putchar putwchar mbtowc strlen strcmp strchr strrchr mbrlen puts dirname
getcwd gethostname memcmp memcpy write environ fprintf fopen fclose getc warn
__stack_chk_fail
""".split()}
SYMS.update({'___error':'__errno_location','____chkstk_darwin':'wsm_stack_probe','_putwchar':'wsm_putwchar','___stack_chk_guard':'wsm_guard','___stdoutp':'stdout','___stderrp':'stderr',
             '___stdinp':'stdin','_sysctl':'wsm_sysctl','_compat_mode':'wsm_compat_mode',
             '_stat$INODE64':'wsm_identity','___mb_cur_max':'wsm_mb_cur_max',
             '_sethostname':'wsm_no_sethostname','_setlocale':'wsm_locale','_basename':'__xpg_basename'})

def require(ok,name):
    if not ok:raise ValueError(name)

def intel(raw):
    magic,count=struct.unpack_from('>II',raw)
    require(magic==0xcafebabe and 0<count<=16,'not a universal Mach-O')
    for i in range(count):
        cpu,sub,off,size,_=struct.unpack_from('>IIIII',raw,8+i*20)
        if cpu==0x1000007:
            require(off+size<=len(raw),'truncated slice')
            return raw[off:off+size]
    raise ValueError('x86_64 slice absent')

def parse(blob):
    magic,cpu,sub,typ,n,cmdbytes,flags,_=struct.unpack_from('<8I',blob)
    require((magic,cpu,typ)==(0xfeedfacf,0x1000007,2),'not x86_64 MH_EXECUTE')
    off=32; segs=[]; fix=entry=None
    for _ in range(n):
        cmd,size=struct.unpack_from('<II',blob,off)
        require(size>=8 and off+size<=32+cmdbytes<=len(blob),'bad load command')
        if cmd==0x19:
            name,addr,vm,at,length,_,prot=struct.unpack_from('<16s4Q2I',blob,off+8)
            name=name.rstrip(b'\0').decode()
            require(at+length<=len(blob) and length<=vm,'bad segment')
            segs.append((name,addr,vm,at,length,prot))
        if cmd==0x80000028:entry=struct.unpack_from('<Q',blob,off+8)[0]
        if cmd==0x80000034:
            at,length=struct.unpack_from('<II',blob,off+8)
            fix=blob[at:at+length]
        off+=size
    return segs,entry,fix

def relocations(fix,segs,base,data):
    if not fix:return {}
    ver,starts,imports,symbols,count,fmt,sfmt=struct.unpack_from('<7I',fix)
    require(ver==sfmt==0 and fmt==1 and count<256,'unsupported imports')
    names=[]
    for i in range(count):
        meta=struct.unpack_from('<I',fix,imports+4*i)[0]
        require(meta&0xff==1,'only libSystem bindings supported')
        key=fix[symbols+(meta>>9):].split(b'\0',1)[0].decode()
        require(not meta&0x100 or key=='____chkstk_darwin','unknown weak binding: '+key)
        require(key in SYMS,'unmapped import: '+key)
        names.append(SYMS[key])
    links={}
    n=struct.unpack_from('<I',fix,starts)[0]
    require(n==len(segs),'segment table mismatch')
    for i in range(n):
        skip=struct.unpack_from('<I',fix,starts+4+4*i)[0]
        if not skip:continue
        pos=starts+skip
        _,page,form,rel,_,pages=struct.unpack_from('<IHHQIH',fix,pos)
        require(form==6 and rel==segs[i][1]-base and segs[i][0] in ('__DATA','__DATA_CONST'),'unsupported pointer table')
        for j in range(pages):
            start=struct.unpack_from('<H',fix,pos+22+j*2)[0]
            if start==0xffff:continue
            require(start<page,'multi-start chain')
            ptr=rel+j*page+start
            while True:
                require(ptr+8<=rel+segs[i][2] and ptr not in links and ptr%8==0,'bad chain')
                word=struct.unpack_from('<Q',data,ptr)[0]
                if word>>63:
                    require((word>>24)&255==0,'unsupported addend')
                    value=names[word&0xffffff]
                else:
                    target=word&((1<<36)-1)
                    require(target<len(data) and not ((word>>36)&255),'bad rebase')
                    value=f'mac_base+{target}'
                links[ptr]=value
                step=(word>>51)&4095
                if not step:break
                ptr+=step*4
    return links

def link(raw,name,folder):
    # No instruction rewriting: only symbol slots in data segments are relocated.
    blob=intel(raw)
    segs,entry,fix=parse(blob)
    parts=[s for s in segs if s[0] not in ('__PAGEZERO','__LINKEDIT')]
    base=parts[0][1]
    require(parts[0][0]=='__TEXT' and 0<entry<parts[0][4],'missing LC_MAIN')
    buf=bytearray()
    for key,addr,vm,at,length,prot in parts:
        require(addr-base==len(buf) and vm<=4<<20 and vm%4096==0,'layout')
        buf+=blob[at:at+length]+bytes(vm-length)
    relocs=relocations(fix,segs,base,buf)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        d=Path(temp)
        (d/'image').write_bytes(buf)
        lines=['.global mac_entry,mac_base',f'.set mac_entry,mac_base+{entry}']
        for key,addr,vm,at,length,prot in parts:
            region,attr={'__TEXT':('text','ax'),'__DATA_CONST':('const','a'),'__DATA':('data','aw')}[key]
            lines.append(f'.section .mac_{region},"{attr}",@progbits')
            if key=='__TEXT':lines.append('mac_base:')
            cursor=addr-base;end=cursor+vm
            for off,sym in sorted(relocs.items()):
                if not cursor<=off<end:continue
                if off>cursor:lines.append(f'.incbin "image",{cursor},{off-cursor}')
                lines.append('.quad '+sym)
                cursor=off+8
            if end>cursor:lines.append(f'.incbin "image",{cursor},{end-cursor}')
        lines.append('.section .note.GNU-stack,"",@progbits')
        (d/'mac.S').write_text('\n'.join(lines)+'\n')
        exe=folder/name
        subprocess.run(['gcc','-static','-O2','-fno-pie','-no-pie','-Wl,-z,noexecstack','-Wl,-T,'+str(SRC/'layout.ld'),str(SRC/'abi.c'),str(SRC/'stack.S'),'mac.S','-o',str(exe)],cwd=d,check=True)
        subprocess.run(['objcopy','--dump-section','.mac_text=text.verify',str(exe),'check.elf'],cwd=d,check=True)
        actual=(d/'text.verify').read_bytes()
        require(actual==buf[:parts[0][2]],'code not byte-identical')
        return {'entry':entry,'text_bytes':len(actual),'text_sha256':hashlib.sha256(actual).hexdigest(),
                'bindings':len(relocs),'elf_sha256':hashlib.sha256(exe.read_bytes()).hexdigest()}

def main():
    require(platform.machine()=='x86_64','build on x86-64')
    os.umask(0o077)
    check_version(WORK/'input')
    print('Target:',LABEL)
    out=WORK/'native'
    out.mkdir(exist_ok=True)
    report={}
    for digest,rel in listed('inputs.sha256'):
        raw=(WORK/'input'/rel).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==digest,'unexpected source: '+rel)
        name=Path(rel).name
        report[name]=dict(link(raw,name,out),source=rel,input_sha256=digest)
        print(name,report[name]['text_bytes'],'bytes of identical Intel __TEXT')
    (WORK/'build.json').write_text(json.dumps(dict(baseline=LABEL,commands=report),indent=2)+'\n')

if __name__=='__main__':main()
