#ifndef DEVICE_H
#define DEVICE_H

/* Device operation functions */
int device_init_handler(void *priv);
int device_start_handler(void *priv);
void device_stop_handler(void *priv);
void device_release_handler(void *priv);

/* USB device operation functions */
int usb_device_init(void *priv);
int usb_device_start(void *priv);
void usb_device_stop(void *priv);
void usb_device_release(void *priv);

#endif /* DEVICE_H */

