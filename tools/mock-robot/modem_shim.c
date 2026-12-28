/* Answers Wine's requests for modem signals, which the mock robot's port doesn't have.  See README.md.

   Build as a 32-bit library and load it with LD_PRELOAD.  It replaces ioctl(). */

#define _GNU_SOURCE
#include <errno.h>
#include <stdarg.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <termios.h>
#include <unistd.h>
#include <linux/serial.h>

int ioctl(int fd, unsigned long request, ...)
{
    va_list args;
    va_start(args, request);
    void *data = va_arg(args, void *);
    va_end(args);

    int result = syscall(SYS_ioctl, fd, request, data);

    if (result >= 0 || errno != ENOTTY)
    {
        return result;
    }

    switch (request)
    {
    case TIOCMGET:      /* Read the signals: report that the robot is ready */
        *(int *)data = TIOCM_CTS | TIOCM_DSR;
        return 0;

    case TIOCMBIS:      /* Set signals, such as DTR: accept and ignore */
    case TIOCMBIC:
    case TIOCMSET:
        return 0;

    case TIOCGICOUNT:   /* Count signal changes: none */
        memset(data, 0, sizeof(struct serial_icounter_struct));
        return 0;

    case TIOCSERGETLSR: /* Is everything sent? Yes */
        *(int *)data = TIOCSER_TEMT;
        return 0;
    }

    return result;
}

/* The name that newer versions of the C library use on 32-bit systems */
int __ioctl_time64(int fd, unsigned long request, ...) __attribute__((alias("ioctl")));
