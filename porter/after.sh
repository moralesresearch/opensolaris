#!/bin/bash
# Show the ported desktop: run it on a virtual screen and take a picture.
P=/opt/opensun
pkgin -y install ImageMagick dbus dejavu-ttf gnome-icon-theme >/dev/null 2>&1
export DISPLAY=:98 HOME=/var/tmp/demo XDG_DATA_DIRS=$P/share:/opt/local/share PATH=$P/bin:$PATH NO_AT_BRIDGE=1
mkdir -p $HOME; Xvfb :98 -screen 0 1280x800x24 >/dev/null 2>&1 & sleep 2
# GConf defaults of the packages that were built
if [ -x $P/bin/gconftool-2 ]; then
    GCONF_CONFIG_SOURCE=$(gconftool-2 --get-default-source) gconftool-2 --makefile-install-rule $P/share/gconf/schemas/*.schemas >/dev/null 2>&1
fi
eval $(dbus-launch --sh-syntax)
run() { command -v "$1" >/dev/null || { echo "demo: no $1"; return; }; "$@" >results/logs/demo-$1.log 2>&1 & sleep ${W:-4}
        kill -0 $! 2>/dev/null && echo "demo: $1 runs" || { echo "demo: $1 exited"; tail -5 results/logs/demo-$1.log; }; }
run metacity; run gnome-panel; run nautilus --no-default-window; run gnome-terminal; run gedit; run gcalctool; run gtk-demo
sleep 4; { magick import -window root results/demo.png || import -window root results/demo.png; } 2>&1 | tail -3; ls -l results/demo.png
ldd $P/bin/gtk-demo 2>/dev/null | grep -i 'gtk-x11\|gdk-x11'
kill $DBUS_SESSION_BUS_PID; pkill -x Xvfb
