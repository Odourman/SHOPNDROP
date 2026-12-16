#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdarg.h>
#include <fcntl.h>
#include <unistd.h>
static int match(const char *p){ const char *q=getenv("SHOP_DUMP_PREFIX");return p&&q&&strncmp(p,q,strlen(q))==0&&strlen(p)>=5&&strcmp(p+strlen(p)-5,".dump")==0; }
#define FOPEN(name) FILE *name(const char *path,const char *mode){ FILE *(*real)(const char*,const char*)=dlsym(RTLD_NEXT,#name); if(match(path)&&mode&&mode[0]=='w')return real(path,strchr(mode,'b')?"ab":"a");return real(path,mode); }
FOPEN(fopen) FOPEN(fopen64)
#define OPEN(name) int name(const char *path,int flags,...){ int(*real)(const char*,int,...)=dlsym(RTLD_NEXT,#name); mode_t mode=0; if(flags&O_CREAT){ va_list ap;va_start(ap,flags);mode=va_arg(ap,int);va_end(ap);} if(match(path)&&(flags&O_TRUNC))flags=(flags&~O_TRUNC)|O_APPEND;return real(path,flags,mode);}
OPEN(open) OPEN(open64)
