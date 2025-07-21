# RPi BLSigner 101

This document aims to describe the setup used to enable signing BLS signatures,
efficiently, thanks to a [Raspberry Pi Zero 2
W](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf).
An high level description of the project related to this can be found in
[\[DDR\] Fast and Furious BLS signature
hardware](https://docs.google.com/document/d/1CAqCqMJcjgYfEYOITmNLVUptIMbrimh3tIudLtQC2UE/edit?tab=t.0).
All the scripts, code and resources can be found on the [BLSigner Unikey
repository](https://gitlab.com/nomadic-labs/blsigner-unikey/-/tree/main?ref_type=heads).

## Hardware requirements

- Raspberry Pi Zero 2 WH (with headers)
- [E-ink 2.13inch Touch e-Paper HAT from
  wondershare](https://www.waveshare.com/wiki/2.13inch_Touch_e-Paper_HAT_Manual#python)
- Micro-SD card \> 8Gb
- Micro usb to usb A/C cable (to be connected as a signer)

## BLSigner Unikey device setup

[!Note] The following steps aims to be automatised thanks to a dedicated and
ready to use image that can be easily deployed on the device.

### Install operating system

- install [Raspberry Pi Imager](https://www.raspberrypi.com/software/)
- Flash the micro-SD card with the default Desktop image for the RPi Zero 2.
- You can change the default user/pwd and unable `ssh`
*Default user/pwd for testing purpose: pi/blsigner*

[!WARNING] Do not put the micro-SD card in the RPI yet, some scripts needs to be
copied on the card before the first run.

### Automatically setting up network connection through USB port with g\_ether

- Copy the `autostart_g_ether.sh` script from
  [here](scripts/device/autostart_g_ether.sh) to the default rpi home directory.
- Give the execution rights: `chmod +x autostart_g_ether.sh`.
- Enable the script to be launched at startup using `init.d` by copying
  `/etc/init.d/rpi_init.sh` script from [here](scripts/device/rpi_init.sh) to
  the default rpi home directory.
- Give it the right rights `chmod +x rpi_init.sh`
- Update the `init.d` daemon: `update-rc.d rpi_init.sh defaults`

### Install the touch screen utilities

The simplest way to get all the utility is to clone the bls-signer repository on the home of the device. You can do it with `git clone https://gitlab.com/nomadic-labs/blsigner-unikey.git`

The scripts for the touch screen drivers are located in `/blsigner-unikey/Touch_e-Paper_HAT/python/`. Make sure python3 is installed and well configured. To check that, one can simply run the program with `sudo ~/blsigner-unikey/Touch_e-Paper_HAT/python/src/Signer_TP2in13_V4.py`

### Install the signer binaries

Download the lastet version of the `arm64-octez-signer` binary that can be found
in the artifacts of the latest octez release.

- Download the binary to the rpi home directory `wget -O arm64-octez-signer
  https://gitlab.com/tezos/tezos/-/package_files/211362455/download`

## Host setup

This setup must be done on the host machine on which the BLSigner Unikey will be installed.

### Udev rules

- Download and execute the `add_udev_rules.sh` script from [here](scripts/host/add_udev_rules.sh), as root, to deploy some udev rules that will be mantatory to authentically indentify and configure the BLSigner Unikey device as soon as it is connected to the machine.
  ```
  sudo ./scripts/host/add_udev_rules.sh
  ```

- Finally, run `sudo udevadm control --reload-rules` and `udevadm trigger` after updating udev rules.

## Running the signer

As soon as the setup is completed, you simply need to:

- Run the device through USB port, connected to the host
- Wait for the device to be ready
- Plug an additional power source – external battery
- Unplung the USB cable from the host
- You can connect to the device
- Re-plug the USB cable to the host and remove the other power source
- You can still connect to the device
- However, the automatic g\_ether thing is not up and ready as it is started at boot

Conclusion, you can bring the rpi back to your lab while the key is un-encrypted on disk/memory and access to it. Even if it is not trivial, it is possible.

This can be tempered by:

- Tearing off the second usb port
- Block the port’s access physically – complicates “snatch theft”
