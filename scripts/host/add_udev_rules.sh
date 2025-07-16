#!/bin/bash

cat << EOF > /usr/lib/udev/rules.d/20-blsigner.rules
ACTION=="add|remove", SUBSYSTEMS=="usb", ATTRS{idVendor}=="0525", ATTRS{idProduct}=="a4a2", RUN+="/bin/sh -c 'echo \$(/bin/date) ACTION=%E{ACTION} - %k : %p >> /var/log/blsigner'"
EOF

cat << EOF > /usr/lib/udev/rules.d/50-blsigner-interface.rules
SUBSYSTEM=="net", ACTION=="add", ATTR{address}=="16:22:33:44:55:66", NAME="usblsigner0"
EOF

cat << EOF > /usr/lib/udev/rules.d/99-blsigner-network.rules
ACTION=="add", SUBSYSTEM=="net", ATTR{address}=="16:22:33:44:55:66", RUN+="/bin/sh -c 'ifconfig usblsigner0 10.0.0.2 netmask 255.255.255.0 up"
EOF

udevadm control --reload-rules
udevadm trigger
