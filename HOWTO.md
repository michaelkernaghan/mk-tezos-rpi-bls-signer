# Draft: RPi BLSigner 101

This document aims to describe the setup used to enable signing BLS signatures, efficiently, thanks to a [Raspberry Pi Zero 2 W](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf).
An high level description of the project related to this can be found in [\[DDR\] Fast and Furious BLS signature hardware](https://docs.google.com/document/d/1CAqCqMJcjgYfEYOITmNLVUptIMbrimh3tIudLtQC2UE/edit?tab=t.0). All the scripts, code and resources can be found on the [BLSigner Unikey repository](https://gitlab.com/nomadic-labs/blsigner-unikey/-/tree/main?ref_type=heads).

## Hardware requirements

- Raspberry Pi Zero 2 W (with headers – not actually required for now)
- [E-ink 2.13inch Touch e-Paper HAT from wondershare](https://www.waveshare.com/wiki/2.13inch_Touch_e-Paper_HAT_Manual#python)
- Micro-SD card \> 8Gb
- Rpi power supply
- Micro usb to usb A/C cable (to be connected as a signer)

## BLSigner Unikey device setup

[!Note]
The following steps aims to be automatised thanks to a dedicated and ready to use image that can be easily deployed on the divce.

### Install operating system

Flash the micro-SD card with the default Desktop image for the RPi Zero 2.

*Default user/pwd for testing purpose: pi/blsigner*

### Automatically setting up network connection through USB port with g\_ether

Create the following `autostart_g_ether.sh` script somewhere (default is in the rpi home) and give the execution rights: `chmod +x autostart_g_ether.sh`.

See [BLSigner Unikey repository](https://gitlab.com/nomadic-labs/blsigner-unikey/-/tree/main/RPI_scripts?ref_type=heads) for the latest version of the script.

Enable the script to be launched at startup using `init.d`. Create `/etc/init.d/rpi_init.sh` with

See [BLSigner Unikey repository](https://gitlab.com/nomadic-labs/blsigner-unikey/-/tree/main/RPI_scripts?ref_type=heads) for the latest version of the script.

And give it the right rights `chmod +x rpi_init.sh`
Update the init.d daemon: `update-rc.d rpi_init.sh defaults`

### Install the touch screen utilities

The simplest way to get all the utilies is to clone the bls-signer repository on the home of the device. You can do it with `git clone https://gitlab.com/nomadic-labs/blsigner-unikey.git`

The scripts for the touch screen drivers are located in `/blsigner-unikey/Touch_e-Paper_HAT/python/`. Make sure python3 is installed and well configured. To check that, one can simply run the program with `sudo ~/blsigner-unikey/Touch_e-Paper_HAT/python/src/Signer_TP2in13_V4.py`

### Install the signer binaries

Download the lastet version of the `arm64-octez-signer` binary that can be found in the artifacts of the latest octez release.

For v21-release, you can run `wget -O arm64-octez-signer https://gitlab.com/tezos/tezos/-/package_files/171290856/download`

## Host setup

This setup must be done on the host machine on which the BLSigner Unikey will be installed.

### Udev rules

Download and execute the `add_udev_rules.sh` script, as root, to deploy some udev rules that will be mantatory to authentically indentify and configure the BLSigner Unikey device as soon as it is connected to the machine.

See [BLSigner Unikey repository](https://gitlab.com/nomadic-labs/blsigner-unikey/-/tree/main/RPI_scripts/host?ref_type=heads) for the latest version of the scritp.

Finally, run `udevadm control --reload-rules` and `udevadm trigger` after updating udev rules.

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
