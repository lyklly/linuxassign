#ifndef MACROS_H
#define MACROS_H

#include "types.h"

/* Initialize list head */
#define INIT_LIST_HEAD(ptr) do { \
    (ptr)->next = (ptr); \
    (ptr)->prev = (ptr); \
} while (0)

/* Initialize work structure with function pointer assignment */
#define INIT_WORK(work, func_ptr) do { \
    INIT_LIST_HEAD(&((work)->entry)); \
    ((work)->func) = (func_ptr); \
    (work)->flags = 0; \
    (work)->pending = 0; \
} while (0)

/* Initialize delayed work with function pointer assignment */
#define INIT_DELAYED_WORK(dwork, func_ptr) do { \
    INIT_LIST_HEAD(&((&(dwork)->work)->entry)); \
    ((&(dwork)->work)->func) = (func_ptr); \
    ((&(dwork)->work)->flags) = 0x2000; \
    ((&(dwork)->work)->pending) = 0; \
    (&(dwork)->timer)->callback = NULL; \
    (&(dwork)->timer)->active = 0; \
} while (0)

/* Initialize event handler with callback assignment */
#define INIT_EVENT_HANDLER(handler, cb_func, ctx) do { \
    INIT_LIST_HEAD(&((handler)->list)); \
    ((handler)->handler) = (cb_func); \
    ((handler)->context) = (ctx); \
    ((handler)->priority) = 0; \
} while (0)

/* Setup device operations with multiple function pointer assignments */
#define SETUP_DEVICE_OPS(dev, init_fn, start_fn, stop_fn, release_fn) do { \
    ((dev)->ops.init) = (init_fn); \
    ((dev)->ops.start) = (start_fn); \
    ((dev)->ops.stop) = (stop_fn); \
    ((dev)->ops.release) = (release_fn); \
    (dev)->status = 0; \
} while (0)

/* Register callback with function pointer assignment */
#define REGISTER_CALLBACK(entry, cb_func, user_data) do { \
    INIT_LIST_HEAD(&((entry)->node)); \
    ((entry)->callback) = (cb_func); \
    ((entry)->data) = (user_data); \
} while (0)

#endif /* MACROS_H */

