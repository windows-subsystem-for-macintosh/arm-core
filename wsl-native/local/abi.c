// SPDX-License-Identifier: GPL-3.0-or-later
// Narrow libSystem ABI bridge. The Linux kernel provides the actual host values.
#if !defined(__linux__) || !defined(__x86_64__) || __SIZEOF_POINTER__ != 8
#error Native x86-64 Linux only
#endif
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <locale.h>
#include <wchar.h>
#include <limits.h>
#include <sys/auxv.h>
#include <sys/utsname.h>
#include <sys/stat.h>
#include <unistd.h>

extern int mac_entry(int,char **,char **,char **);
uintptr_t wsm_guard;
int wsm_mb_cur_max;
int wsm_compat_mode(const char *tool, const char *mode) {
    const char *pref = getenv("COMMAND_MODE");
    (void)tool; (void)mode;
    return !pref || strcmp(pref, "legacy");
}
char *wsm_locale(int c,const char *locale) {
    static const int map[]={LC_ALL, LC_COLLATE, LC_CTYPE, LC_MONETARY, LC_NUMERIC, LC_TIME, LC_MESSAGES};
    if (c<0 || c>=7) return NULL;
    return setlocale(map[c],locale);
}
int wsm_sysctl(const int *mib,unsigned n,void *out,size_t *size,const void *write,size_t len) {
    struct utsname host;
    if (write || len) {errno=EPERM;return -1;}
    if (!mib || n!=2 || !size) {errno=EINVAL;return -1;}
    if (uname(&host)) return -1;
    const char *s=NULL;
    if (mib[0]==1) {
        switch(mib[1]){
            case 1:s=host.sysname;break;
            case 2:s=host.release;break;
            case 4:s=host.version;break;
            case 10:s=host.nodename;break;
        }
    } else if(mib[0]==6 && (mib[1]==1 || mib[1]==2)) s=host.machine;
    if (!s) {errno=ENOENT;return -1;}
    size_t need=strlen(s)+1, cap=*size;
    *size=need;
    if (!out) return 0;
    if (cap<need) {errno=ENOMEM;return -1;}
    memcpy(out,s,need);
    return 0;
}
// pwd compares the device and inode fields only (Darwin stat$INODE64).
struct mac_identity { int32_t dev; uint16_t mode,nlink; uint64_t ino; };
int wsm_identity(const char *name,struct mac_identity *dst) {
    struct stat st;
    if(stat(name,&st))return -1;
    *dst=(struct mac_identity){st.st_dev,st.st_mode,st.st_nlink,st.st_ino};
    return 0;
}
int wsm_no_sethostname(const char *s,size_t n){(void)s;(void)n;errno=EPERM;return -1;}
int main(int argc,char **argv,char **envp) {
    const void *rnd=(void *)getauxval(AT_RANDOM);
    if (!rnd) return 126;
    memcpy(&wsm_guard,rnd,sizeof(wsm_guard));
    setlocale(LC_CTYPE,"");
    wsm_mb_cur_max=MB_CUR_MAX;
    char *apple[]={argv[0],NULL};
    return mac_entry(argc,argv,envp,apple);
}

// Darwin echo uses byte and wide output on the same FILE. Keep stdout byte-oriented.
wint_t wsm_putwchar(wchar_t c) {
    char bytes[MB_LEN_MAX];
    mbstate_t state={0};
    size_t n=wcrtomb(bytes,c,&state);
    if(n==(size_t)-1 || fwrite(bytes,1,n,stdout)!=n)return WEOF;
    return c;
}
