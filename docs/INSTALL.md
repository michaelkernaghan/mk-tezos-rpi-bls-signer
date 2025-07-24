# Installation

This page describe the steps needed to manually setup, without using the pre-built image, the Tezos RPI BLS signer.

> [!NOTE] For the hardware setup, assembly and pre-built image setup please see the [README](../README.md#installation).

## Device setup

### Install operating system

- Install [Raspberry Pi Imager](https://www.raspberrypi.com/software/)
- Flash the micro-SD card with the default Desktop image for the RPI Zero 2.
- You can change the default user/pwd and unable `ssh`
- If you don't have an Ethernet adaptor you will need to setup the WIFI with your local network

> [!WARNING] Do not put the micro-SD card in the RPI yet, some scripts needs to be copied on the card before the first run.

### Automatically setting up network connection through USB port with g\_ether

First we need to setup the RPI usb port as an ethernet port:

- Edit the `/bootfs/config.txt` file by adding the following:
```
    [all]
    dtoverlay=dwc2,dr_mode=peripheral
```

- Edit the `/bootfs/cmdline.txt` file by adding the following:
```
    modules-load=dwc2,g_ether g_ether.dev_addr=12:22:33:44:55:66 g_ether.host_addr=16:22:33:44:55:66
```
> [!WARNING] This line should be added to the file single line, you should not have line breaks in this file.

- Copy the `autostart_g_ether.sh` script from
  [here](scripts/device/autostart_g_ether.sh) to the default rpi home directory.
- Give the execution rights: `chmod +x autostart_g_ether.sh`.
- Enable the script to be launched at startup using `init.d` by copying
  `/etc/init.d/rpi_init.sh` script from [here](scripts/device/rpi_init.sh) to
  the default rpi home directory.
- Give it the right rights `chmod +x rpi_init.sh`

## Host setup

This setup must be done on the host machine on which the BLSigner Unikey will be installed.

### Udev rules

- Download and execute the `add_udev_rules.sh` script from [here](scripts/host/add_udev_rules.sh), as root, to deploy some udev rules that will be mantatory to authentically indentify and configure the BLSigner Unikey device as soon as it is connected to the machine.
  ```
  sudo ./scripts/host/add_udev_rules.sh
  ```

- Finally, run `sudo udevadm control --reload-rules` and `udevadm trigger` after updating udev rules.

## First boot

> [!NOTE] The SD card is now ready to be plugged in the RPI.

- Plug the SD card in the RPI and power it, be careful to plug the micro USB cable to the USB data port and not the power only port.
- Wait (can take 2-4 minutes) and then try to connect to the RPI. You cannot yet connect to it using the g_ether connection so you will need to connect through the network interface you have setup (Ethernet or Wifi).
- `ssh pi@raspberrypi.local` should allow you to connect to the RPI.
- Then update the `init.d` daemon: `sudo update-rc.d rpi_init.sh defaults`
- Unplug the RPI and power it again and wait 2 minutes
- Ensure that it is recognised by your host computer by using the `ip a` that should return something like:
```
13: usblsigner0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    link/ether 16:22:33:44:55:66 brd ff:ff:ff:ff:ff:ff
    inet 10.0.0.2/24 brd 10.0.0.255 scope global usblsigner0
       valid_lft forever preferred_lft forever
    inet6 fe80::1422:33ff:fe44:5566/64 scope link proto kernel_ll
       valid_lft forever preferred_lft forever
```
- `ssh pi@10.0.0.1` should allow you to connect to the RPI.
- The `g_ether` connection is setup, if you used the Wifi connection you can remove and deactivate it.

## Touch screen

### Install the touch screen utilities

The simplest way to get all the utility is to clone the Tezos RPI BLS signer repository on the home of the device. You can do it with `git clone https://gitlab.com/nomadic-labs/tezos-rpi-bls-signer.git`

The scripts for the touch screen drivers are located in `/tezos-rpi-bls-signer/Touch_e-Paper_HAT/python/`. Make sure python3 is installed and well configured. To check that, one can simply run the program with `sudo ~/tezos-rpi-bls-signer/Touch_e-Paper_HAT/python/src/Signer_TP2in13_V4.py`

### Install the signer binaries

Download the lastet version of the `arm64-octez-signer` binary that can be found
in the artifacts of the latest octez release.

- Download the binary to the rpi home directory `wget -O arm64-octez-signer
  https://gitlab.com/tezos/tezos/-/package_files/211362455/download`


## Running the signer

As soon as the setup is completed, you simply need to:

- Run the device through USB port, connected to the host
- Wait for the device to be ready
- Follow the [first start instructions](../README.md#first-start) on the RPI screen to created your keys.

## Mac support

On mac there are no `udev` rules nor `ip` command. You should use `ifconfing` instead of `ip'`

- When you do ip -a, you will not get the usblsigner0 name, as you did not run the udev script, so look for something like:
```
29: en23: <UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500 status UP
    link/ether 16:22:33:44:55:66 brd ff:ff:ff:ff:ff:ff
    inet6 fe80::18af:a3fe:a05a:82/64
    inet 169.254.56.75/16 brd 169.254.255.255
```
- Then, ping the IP address to make sure it is working right (in this case 169.254.56.75)
- Instead of running the add_udev_rules.sh, you need to manually run `sudo ifconfig en23 10.0.0.2 netmask 255.255.255.0 up`
- Then, you can run `ssh pi@10.0.0.1` , and with the blsigner password, it should work
