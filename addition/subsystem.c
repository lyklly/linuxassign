#include "types.h"
#include "macros.h"
#include "handlers.h"
#include "device.h"

/* Subsystem structures with function pointers to be initialized */
struct delayed_work global_rescan_work;
struct delayed_work global_cleanup_work;
struct event_handler net_handler;
struct event_handler io_handler;
struct device usb_device;
struct device pci_device;
struct callback_entry data_callback;
struct callback_entry completion_cb;

/* Initialize subsystem components using macros */
void subsystem_init(void)
{
    /* Initialize delayed work with function pointer assignment
     * Similar to INIT_DELAYED_WORK(&host->detect, mmc_rescan) */
    INIT_DELAYED_WORK(&global_rescan_work, work_rescan_handler);
    INIT_DELAYED_WORK(&global_cleanup_work, work_cleanup_handler);
    
    /* Initialize event handlers with callback assignments */
    INIT_EVENT_HANDLER(&net_handler, network_event_handler, NULL);
    INIT_EVENT_HANDLER(&io_handler, io_event_handler, NULL);
    
    /* Setup device operations with multiple function pointer assignments */
    SETUP_DEVICE_OPS(&usb_device, 
                     usb_device_init,
                     usb_device_start,
                     usb_device_stop,
                     usb_device_release);
    
    SETUP_DEVICE_OPS(&pci_device,
                     device_init_handler,
                     device_start_handler,
                     device_stop_handler,
                     device_release_handler);
    
    /* Register callbacks */
    REGISTER_CALLBACK(&data_callback, data_ready_callback, NULL);
    REGISTER_CALLBACK(&completion_cb, completion_callback, NULL);
}

/* Example of using initialized function pointers */
void subsystem_run(void)
{
    /* Call the assigned function pointers */
    if (global_rescan_work.work.func) {
        global_rescan_work.work.func(&global_rescan_work.work);
    }
    
    if (net_handler.handler) {
        net_handler.handler(net_handler.context);
    }
    
    if (usb_device.ops.init) {
        usb_device.ops.init(usb_device.private_data);
    }
    
    if (data_callback.callback) {
        data_callback.callback(data_callback.data, 0);
    }
}

