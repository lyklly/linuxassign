#include "types.h"
#include "macros.h"
#include "handlers.h"

/* Module-level structures */
static struct work_struct module_work;
static struct event_handler module_event;
static struct callback_entry module_callback;

/* Module initialization function */
void module_setup(void)
{
    /* Use macro to assign function pointer
     * The macro expands to do { ... ((module_work.func) = (work_cleanup_handler)); ... } while (0) */
    INIT_WORK(&module_work, work_cleanup_handler);
    
    /* Another example with event handler */
    INIT_EVENT_HANDLER(&module_event, io_event_handler, &module_work);
    
    /* Register module callback */
    REGISTER_CALLBACK(&module_callback, completion_callback, &module_event);
}

/* Module execution function */
void module_execute(void)
{
    /* Execute the registered function pointer */
    if (module_work.func) {
        module_work.func(&module_work);
    }
    
    if (module_event.handler) {
        module_event.handler(module_event.context);
    }
}

/* Module cleanup function */
void module_teardown(void)
{
    /* Clear function pointers */
    module_work.func = NULL;
    module_event.handler = NULL;
    module_callback.callback = NULL;
}

