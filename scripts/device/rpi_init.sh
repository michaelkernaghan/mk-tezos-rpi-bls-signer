#!/bin/bash

### BEGIN INIT INFO
# Provides:      	rpi_init.sh
# Required-Start:	$remote_fs $syslog
# Required-Stop: 	$remote_fs $syslog
# Default-Start: 	2 3 4 5
# Default-Stop:  	0 1 6
# Short-Description: Start daemon at boot time
# Description:   	Enable service provided by daemon.
### END INIT INFO

sudo sh -x /home/pi/autostart_g_ether.sh
