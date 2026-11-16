#include "threads_compat.c"

extern int puts(const char *);
extern void abort(void);
extern int clock_gettime(int, struct timespec *);

static void check(int ok) {
    if (!ok) { puts("DROIDDECK_C11_SELFTEST_FAILED"); abort(); }
}

static pthread_once_t once;
static int once_count;
static pthread_mutex_t mutex;
static pthread_cond_t cond;
static int wake;

static void increment(void) { ++once_count; }
static int worker(void *arg) {
    check(arg == &wake);
    check(thrd_current() != 0);
    call_once(&once, increment);
    check(mtx_lock(&mutex) == success);
    struct timespec deadline;
    check(clock_gettime(0, &deadline) == 0);
    deadline.tv_sec += 5;
    while (!wake) check(cnd_timedwait(&cond, &mutex, &deadline) == success);
    check(mtx_unlock(&mutex) == success);
    return -7;
}

__attribute__((constructor)) static void test(void) {
    call_once(&once, increment);
    call_once(&once, increment);
    check(once_count == 1);
    check(mtx_init(&mutex, 0) == error);
    check(mtx_init(&mutex, 3) == success);
    check(mtx_lock(&mutex) == success);
    check(mtx_lock(&mutex) == success);
    check(mtx_unlock(&mutex) == success);
    check(mtx_unlock(&mutex) == success);
    mtx_destroy(&mutex);
    check(mtx_init(&mutex, 1) == success);
    check(cnd_init(&cond) == success);
    check(mtx_lock(&mutex) == success);
    struct timespec expired = {0, 0};
    check(cnd_timedwait(&cond, &mutex, &expired) == timedout);
    check(mtx_unlock(&mutex) == success);
    pthread_t thread;
    check(thrd_create(&thread, worker, &wake) == success);
    check(mtx_lock(&mutex) == success);
    wake = 1;
    check(cnd_signal(&cond) == success);
    check(cnd_broadcast(&cond) == success);
    check(mtx_unlock(&mutex) == success);
    int value = 0;
    check(thrd_join(thread, &value) == success && value == -7);
    check(once_count == 1);
    struct timespec pause = {0, 1000000};
    check(thrd_sleep(&pause, (void *)0) == 0);
    thrd_yield();
    cnd_destroy(&cond);
    mtx_destroy(&mutex);
    puts("DROIDDECK_C11_SELFTEST_OK");
}
