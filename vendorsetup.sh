# Never patch the installed ROM. OrangeFox's own patcher rewrites the vendor fstab,
# boot, dtbo and vbmeta flags, after which Android no longer boots on this device.
export FOX_VANILLA_BUILD=1

# POX Recovery: name and interface, put into OrangeFox's own theme before it is compiled.
pox_theme=bootable/recovery/gui/theme/portrait_hdpi
if [ -d "$pox_theme" ] && [ ! -e "$pox_theme/images/Default/Other/pox_glow.png" ]; then
    python3 -B device/xiaomi/begonia/theme/recovery/build.py "$pox_theme" && echo "POX theme added"
fi
unset pox_theme
