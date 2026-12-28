#!/bin/bash
# What does this machine and its pkgsrc repository offer?
cd "$(dirname "$0")"; mkdir -p results
bash setup-vm.sh || exit 1
export PATH=/opt/local/sbin:/opt/local/bin:/usr/bin:/usr/sbin:/sbin
uname -a; head -1 /etc/release; psrinfo | wc -l; prtconf 2>/dev/null | grep Memory; df -h / /var/tmp
cat /opt/local/etc/pkgin/repositories.conf | grep -v '^#'
pkgin avail > results/pkgin-avail.txt; wc -l results/pkgin-avail.txt
egrep '^(gcc[0-9]*|gtk2\+|libglade|ORBit2|libbonobo|libbonoboui|gnome-vfs|gnome-panel|libgnome|libgnomeui|libgnomecanvas|libart|GConf|vte|gnome-desktop|metacity|nautilus|libwnck|gtksourceview2?|libunique|gtkmm|libsoup|ConsoleKit2?|polkit|upower|dbus|modular-xorg-[a-z]*|xvfb-run|xorg-server|coreutils|gnome-[a-z-]*|mate-[a-z-]*|firefox[0-9]*|lightdm|pulseaudio|libcanberra)-[0-9]' results/pkgin-avail.txt
