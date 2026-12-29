#define _GNU_SOURCE
#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

/* Single threaded, one allocation, one child. No data from outside this process. */
enum policy { WIPE, DROP, CLEAR, OMIT, PLAIN, UNDO, INVALID };
static enum policy mode;
static unsigned char *arena;
static volatile unsigned char copy;
static size_t length, page, sample;
static int observation = -2;
static const int flags = MAP_PRIVATE | MAP_ANONYMOUS;
static const int access_bits = PROT_READ | PROT_WRITE;

static long long now(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) exit(21);
    return t.tv_sec * 1000000000LL + t.tv_nsec;
}

static int inspect(void) {
    unsigned char vec[1024];
    if (mincore(arena, sample, vec)) {
        if (errno == ENOMEM) return -1;
        _exit(22);
    }
    int count = 0;
    for (size_t i = 0; i < sample; i++)
        count += ((volatile unsigned char *)arena)[i] != 0;
    return count;
}

static void observe(void) { observation = inspect(); }

static void reset(void) {
    if (mode == DROP && madvise(arena, length, MADV_DONTNEED)) _exit(23);
    if (mode == CLEAR) explicit_bzero(arena, length);
    if (mode == OMIT && mmap(arena, length, access_bits,
                            flags | MAP_FIXED_NOREPLACE, -1, 0) != arena) _exit(24);
}

int main(int argc, char **argv) {
    if (argc != 5) return 2;
    const char *names[] = {"wipe","drop","clear","omit","plain","undo","invalid"};
    for (mode = WIPE; mode <= INVALID && strcmp(names[mode], argv[1]); mode++) {}
    int early = !strcmp(argv[2], "early");
    int dense = !strcmp(argv[4], "dense");
    int full = !strcmp(argv[4], "full");
    if (mode > INVALID || (!early && strcmp(argv[2], "late")) ||
        (strcmp(argv[3],"1") && strcmp(argv[3],"1024")) ||
        (!dense && !full && strcmp(argv[4],"sparse"))) return 2;
    page = sysconf(_SC_PAGESIZE);
    if (page != 4096) return 3;
    length = page * atoi(argv[3]);
    sample = full ? length : 1;
    arena = mmap(NULL, length, access_bits, flags, -1, 0);
    if (arena == MAP_FAILED) return 4;
    if (mode == INVALID) {
        if (madvise(arena + 1, length - 1, MADV_WIPEONFORK) == -1 && errno == EINVAL)
            return 42; /* setup refused before filling or launching */
        return 5;
    }
    if ((mode == WIPE || mode == UNDO) && madvise(arena,length,MADV_WIPEONFORK)) return 6;
    if (mode == UNDO && madvise(arena,length,MADV_KEEPONFORK)) return 7;
    if (mode == OMIT && madvise(arena,length,MADV_DONTFORK)) return 8;
    memset(arena, 0xa5, length);
    copy = arena[0];
    if (pthread_atfork(NULL,NULL,early ? observe : reset) ||
        pthread_atfork(NULL,NULL,early ? reset : observe)) return 9;
    int pipefd[2];
    if (pipe(pipefd)) return 10;
    int result[4];
    long long start = now();
    pid_t pid = fork();
    if (pid < 0) return 11;
    if (!pid) {
        result[0] = observation;
        result[1] = inspect();
        result[2] = copy == 0xa5;
        result[3] = 0;
        if (result[1] >= 0) {
            volatile unsigned char *p = arena;
            for (size_t i = 0; i < (dense ? length : 1); i += page) {
                p[i] = 7;
                result[3] += p[i] == 7;
            }
        }
        _exit(write(pipefd[1],result,sizeof result) == sizeof result ? 0 : 25);
    }
    close(pipefd[1]);
    int status;
    struct rusage usage;
    if (wait4(pid,&status,0,&usage) != pid) return 12;
    long long elapsed = now() - start;
    if (!WIFEXITED(status) || WEXITSTATUS(status) ||
        read(pipefd[0],result,sizeof result) != sizeof result) return 13;
    int changed = 0;
    for (size_t i = 0; i < length; i++) changed += arena[i] != 0xa5;
    printf("%d,%d,%d,%d,%d,%lld,%ld\n",result[0],result[1],result[2],
           result[3],changed,elapsed,usage.ru_minflt);
    return 0;
}
