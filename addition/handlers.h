#ifndef HANDLERS_H
#define HANDLERS_H

#include "types.h"

/* Work queue handler functions */
void work_rescan_handler(struct work_struct *work);
void work_cleanup_handler(struct work_struct *work);

/* Event handler functions */
void network_event_handler(void *context);
void io_event_handler(void *context);

/* Callback functions */
void data_ready_callback(void *data, int status);
void completion_callback(void *data, int status);

#endif /* HANDLERS_H */

