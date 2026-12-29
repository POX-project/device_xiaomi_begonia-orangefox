# Never patch the installed ROM. OrangeFox's own patcher rewrites the vendor fstab,
# boot, dtbo and vbmeta flags, after which Android no longer boots on this device.
export FOX_VANILLA_BUILD=1
