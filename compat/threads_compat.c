/*
 * Copyright (C) 2019 The Android Open Source Project
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 *  * Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 *  * Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in
 *    the documentation and/or other materials provided with the
 *    distribution.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
 * "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
 * LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
 * FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
 * COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
 * INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
 * BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS
 * OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED
 * AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
 * OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT
 * OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
 * SUCH DAMAGE.
 */

/* Bionic's LP64 types and pre-API-30 threads_inlines.h implementation. */
typedef int pthread_once_t;
typedef long pthread_t;
typedef long pthread_mutexattr_t;
typedef struct { int storage[10]; } pthread_mutex_t;
typedef struct { int storage[12]; } pthread_cond_t;
struct timespec { long tv_sec; long tv_nsec; };

extern int pthread_once(pthread_once_t *, void (*)(void));
extern int pthread_mutexattr_init(pthread_mutexattr_t *);
extern int pthread_mutexattr_settype(pthread_mutexattr_t *, int);
extern int pthread_mutexattr_destroy(pthread_mutexattr_t *);
extern int pthread_mutex_init(pthread_mutex_t *, const pthread_mutexattr_t *);
extern int pthread_mutex_destroy(pthread_mutex_t *);
extern int pthread_mutex_lock(pthread_mutex_t *);
extern int pthread_mutex_unlock(pthread_mutex_t *);
extern int pthread_cond_init(pthread_cond_t *, const void *);
extern int pthread_cond_destroy(pthread_cond_t *);
extern int pthread_cond_wait(pthread_cond_t *, pthread_mutex_t *);
extern int pthread_cond_timedwait(pthread_cond_t *, pthread_mutex_t *, const struct timespec *);
extern int pthread_cond_signal(pthread_cond_t *);
extern int pthread_cond_broadcast(pthread_cond_t *);
extern int pthread_create(pthread_t *, const void *, void *(*)(void *), void *);
extern int pthread_join(pthread_t, void **);
extern pthread_t pthread_self(void);
extern int sched_yield(void);
extern int nanosleep(const struct timespec *, struct timespec *);
extern int *__errno(void);
extern void *malloc(unsigned long);
extern void free(void *);

enum { success = 0, busy = 1, error = 2, nomem = 3, timedout = 4 };

static int result(int rc) {
    switch (rc) {
        case 0: return success;
        case 12: return nomem;
        case 110: return timedout;
        case 16: return busy;
        default: return error;
    }
}

void call_once(pthread_once_t *flag, void (*fn)(void)) { pthread_once(flag, fn); }
int mtx_init(pthread_mutex_t *mutex, int type) {
    int recursive = type & 2;
    type &= ~2;
    if (type != 1 && type != 4) return error;
    pthread_mutexattr_t attr;
    int rc = pthread_mutexattr_init(&attr);
    if (rc) return result(rc);
    rc = pthread_mutexattr_settype(&attr, recursive ? 1 : 0);
    if (!rc) rc = pthread_mutex_init(mutex, &attr);
    pthread_mutexattr_destroy(&attr);
    return result(rc);
}
void mtx_destroy(pthread_mutex_t *mutex) { pthread_mutex_destroy(mutex); }
int mtx_lock(pthread_mutex_t *mutex) { return result(pthread_mutex_lock(mutex)); }
int mtx_unlock(pthread_mutex_t *mutex) { return result(pthread_mutex_unlock(mutex)); }
int cnd_init(pthread_cond_t *cond) { return result(pthread_cond_init(cond, (void *)0)); }
void cnd_destroy(pthread_cond_t *cond) { pthread_cond_destroy(cond); }
int cnd_signal(pthread_cond_t *cond) { return result(pthread_cond_signal(cond)); }
int cnd_broadcast(pthread_cond_t *cond) { return result(pthread_cond_broadcast(cond)); }
int cnd_wait(pthread_cond_t *cond, pthread_mutex_t *mutex) { return result(pthread_cond_wait(cond, mutex)); }
int cnd_timedwait(pthread_cond_t *cond, pthread_mutex_t *mutex, const struct timespec *deadline) {
    return result(pthread_cond_timedwait(cond, mutex, deadline));
}

struct thread_data { int (*fn)(void *); void *arg; };
static void *thread_start(void *arg) {
    struct thread_data data = *(struct thread_data *)arg;
    free(arg);
    return (void *)(unsigned long)data.fn(data.arg);
}
int thrd_create(pthread_t *thread, int (*fn)(void *), void *arg) {
    struct thread_data *data = malloc(sizeof(*data));
    if (!data) return nomem;
    data->fn = fn;
    data->arg = arg;
    int rc = result(pthread_create(thread, (void *)0, thread_start, data));
    if (rc != success) free(data);
    return rc;
}
int thrd_join(pthread_t thread, int *value) {
    void *out;
    if (pthread_join(thread, &out)) return error;
    if (value) *value = (int)(long)out;
    return success;
}
pthread_t thrd_current(void) { return pthread_self(); }
void thrd_yield(void) { sched_yield(); }
int thrd_sleep(const struct timespec *duration, struct timespec *remaining) {
    if (!nanosleep(duration, remaining)) return 0;
    return *__errno() == 4 ? -1 : -2;
}
