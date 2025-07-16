#!/bin/sh

TIMESTAMP="[G_ETHER_AUTOSTART]$(date "+%Y-%m-%d %H:%M:%S")"

echo "$TIMESTAMP - Sleeping for g_ether"

# Waiting for the system to be started ...
sleep 60

if
  res=$(nmcli con show | grep g_ether)
  [ -n "$res" ]
then
  echo "$TIMESTAMP - g_ether connection exists"
else
  echo "$TIMESTAMP - adding g_ether connection"
  nmcli con add con-name g_ether type ethernet ifname usb0 ipv4.method manual ipv4.address 10.0.0.1/24
fi

sleep 5

echo "$TIMESTAMP - activating g_ether connection"
nmcli con up g_ether ifname usb0

echo "$TIMESTAMP - g_ether is up and ready"
nmcli d | grep g_ether
