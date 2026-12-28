#include <stdarg.h>
static long sc(long a,long b,long c){long r;__asm__ volatile("int $0x80":"=a"(r):"a"(54L),"b"(a),"c"(b),"d"(c):"memory");return r;}
extern int *__errno_location(void);
int ioctl(int fd,unsigned long r,...){va_list a;va_start(a,r);void*p=va_arg(a,void*);va_end(a);r&=0xffffffff;long x=sc(fd,r,(long)p); if(x>=0)return x;
 if(x==-25){ if(r==0x5415){*(int*)p=0x120;return 0;} if(r>=0x5416&&r<=0x5418)return 0; if(r==0x545D){for(int i=0;i<20;i++)((int volatile*)p)[i]=0;return 0;} if(r==0x5459){*(int*)p=1;return 0;} }
 *__errno_location()=-x; return -1;}
int __ioctl_time64(int,unsigned long,...) __attribute__((alias("ioctl")));
