#ifndef TYPES_H
#define TYPES_H

/* Basic list structure */
struct list_node {
    struct list_node *next;
    struct list_node *prev;
};

/* Work queue structure */
struct work_struct {
    struct list_node entry;
    void (*func)(struct work_struct *);
    unsigned long flags;
    int pending;
};

/* Timer structure */
struct timer {
    unsigned long expires;
    void (*callback)(unsigned long);
    unsigned long data;
    int active;
};

/* Delayed work structure */
struct delayed_work {
    struct work_struct work;
    struct timer timer;
};

/* Event handler structure */
struct event_handler {
    struct list_node list;
    void (*handler)(void *);
    void *context;
    int priority;
};

/* Device operations structure */
struct device_ops {
    int (*init)(void *);
    int (*start)(void *);
    void (*stop)(void *);
    void (*release)(void *);
};

/* Device structure */
struct device {
    char name[64];
    struct device_ops ops;
    void *private_data;
    int status;
};

/* Callback registry */
struct callback_entry {
    struct list_node node;
    void (*callback)(void *, int);
    void *data;
};

#endif /* TYPES_H */

