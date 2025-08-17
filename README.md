# Tezos RPI BLS Remote Signer

*Secure, Raspberry Pi-based remote signer for Tezos tz4 (BLS) consensus operations*

---

> [!CAUTION] Disclaimer – Experimental Prototype
> This software is an experimental prototype provided by Nomadic Labs, as-is, under the MIT license.
> It is not a production-ready or turnkey solution.
> Use at your own risk.
  See the full disclaimer in [DISCLAIMER.md](./docs/DISCLAIMER.md).

---

## Table of Contents
1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Usage](#usage)
4. [Configuration](#configuration)
5. [Real-world Setup Examples](#real-world-setup-examples)
6. [Frequently asked question](#frequently-asked-question)
7. [Contributing](#contributing)
8. [License](#license)

---

## Introduction
**Tezos RPI BLS Signer** turns a Raspberry Pi into a hardened, headless remote signer dedicated to Tezos tz4 (BLS) key management.
Key goals:

* **Air-gap-friendly**: signer runs on a separate device from your node.
* **Consensus-ready**: optimized for block and (pre)attestation signing flow.
* **Minimal attack surface**: Bash + Python codebase, small dependency set, optional secure-element support.

---

## Installation

### Hardware Setup

You will need:
- Raspberry Pi Zero 2 WH (with headers)
- MicroSD card (at least 8GB, recommended 16GB+)
- Micro usb to usb A/C cable (to be connected as a signer)
- [E-ink 2.13inch Touch e-Paper HAT with case from wondershare](https://www.waveshare.com/2.13inch-touch-e-paper-hat-with-case.htm)
- Optional: Ethernet or Wi-Fi access (needed if you build from scratch)

#### Hardware assembly

- Follow the steps from Waveshare [how to install](https://www.waveshare.com/2.13inch-touch-e-paper-hat-with-case.htm) section

### Quick Setup (from pre-built image)

#### Prepare the micro-SD card

1. Download the latest pre-flashed image (`tezos-rpi-bls-signer-<date>.img.gz`)
  from the [releases page](https://gitlab.com/nomadic-labs/tezos-rpi-bls-signer/-/releases).
2. Decompress the image `tezos-rpi-bls-signer-<date>.img.gz`
3. Flash to micro-SD with **Raspberry Pi Imager** or `dd`:
   1. **Raspberry Pi Imager**
      1. Download the software from [here](https://www.raspberrypi.com/software/) and follow the instructions.
   2. Using dd:
      1. Plug the SD card on your machine
      2. Run `fdisk -l` and look for the `/dev/sdX` identifier of you SD card
      3. Copy the pre-built image to the SD card
         ```bash
         sudo dd if=image.img of=/dev/<sdX> bs=8M status=progress conv=fsync
         ```

#### Host setup

This setup must be done on the host machine on which the Tezos RPI BLS signer will be plugged.

1. Download and execute the `add_udev_rules.sh` script from [here](scripts/host/add_udev_rules.sh), as root, to deploy some udev rules that will be mantatory to authentically indentify and configure the Tezos rpi bls signer device as soon as it is connected to the machine.
  ```
    sudo ./scripts/host/add_udev_rules.sh
  ```
2. Finally, run `sudo udevadm control --reload-rules` and `udevadm trigger` after updating udev rules.

The host machine should be ready to connect with the RPI once connected

### Setup from Scratch

See the [INSTALL.md](docs/INSTALL.md) file

## Usage

### Device

To finalize the RPI setup you need to:
- Insert the card in the RPI
- Plug the USB cable in the usb data port (not the power one) of the RPI
- Wait for the screen to flash (can take few minutes -- in particular for the first run as the Operating System requiers some initialisation steps)
- Device is ready for next steps

#### First start

Once the RPI is setup either from scratch or from the pre-built image and plugged, after few minutes you should see

<img src="docs/pics/create_password.jpg" alt="Password creation screen" width="400"/>

1. From that point you can use the `-` and `+` button to select the digit you want to input
2. Touch the check button to input this digit, a `*` should appear right to the password field.

<img src="docs/pics/digit_input.jpg" alt="Digit input" width="400"/>

3. Touch the cross button on the left if you want to clear all digits.

<img src="docs/pics/validate_password.jpg" alt="Validate password" width="400"/>

4. Once you have entered at least four digits you can select `ok`

<img src="docs/pics/confirm_password.jpg" alt="Confirm password screen" width="400"/>

5. Reenter your password and select again `ok`

<img src="docs/pics/creating_folder.jpg" alt="Creating encrypted folder" width="400"/>

6. An encrypted folder to securly store the keys is created

<img src="docs/pics/generating_first_key.jpg" alt="Generating first key" width="400"/>
<img src="docs/pics/generating_second_key.jpg" alt="Generating second key" width="400"/>

7. BLS tz4 are being created and stored encrypted on the SD card.

<img src="docs/pics/show_keys.jpg" alt="Run signer screen" width="400"/>

8. The generated key public key hash is output, Select `run signer`

<img src="docs/pics/running_screen.jpg" alt="Running screen" width="400"/>

9. The Tezos RPI BLS signer is now running and ready to sign

<img src="docs/pics/running_with_hwm.jpg" alt="Running screen with highwatermark values" width="400"/>

10. You can click on the refresh button to refresh the latest block and attestation signed values

#### Next start

One the next start of the Tezos RPI BLS signer, the password you have setup at the first start will be asked

<img src="docs/pics/input_password.jpg" alt="Input password" width="400"/>

1. Input your password to unlock the key folder

<img src="docs/pics/unlocking.jpg" alt="Unlocking encrypted folder" width="400"/>

2. The key folder is being decrypted

<img src="docs/pics/running_with_hwm.jpg" alt="Running screen with highwatermark values" width="400"/>

3. The Tezos RPI BLS signer is now running and ready to sign

### Host

The Tezos RPI BLS signer is connected on the address `10.0.0.1` with port `7732` by default.
To sign with the keys stored on the device, we first need to add their location in your client base dir (wallet).

1. To recover the addresses run the following command:
  ```
  octez-client list known remote keys tcp://10.0.0.1:7732
  ```
  The command should return two tz4 addresses like:
  ```
  Tezos remote known keys:
    tz4FnjJK7ps1xRVAFGqNdni1thd3zGxeCqQC
    tz4Jch5SGWSot9uiSUh9zVtWmDJ7VAPPc4gB
  ```
2. Import the consensus key URI with:
  ```
  octez-client import secret key baker_consensus_key tcp://10.0.0.1:7732/tz4FnjJK7ps1xRVAFGqNdni1thd3zGxeCqQC

  Tezos address added: tz4FnjJK7ps1xRVAFGqNdni1thd3zGxeCqQC
  ```
3. Import the companion key URI with:
  ```
  octez-client import secret key baker_companion_key tcp://10.0.0.1:7732/tz4Jch5SGWSot9uiSUh9zVtWmDJ7VAPPc4gB

  Tezos address added: tz4Jch5SGWSot9uiSUh9zVtWmDJ7VAPPc4gB
  ```
3. Ensure that the key is known in the wallet with:
  ```
  octez-signer list known addresses

  baker_consensus_key: tz4FnjJK7ps1xRVAFGqNdni1thd3zGxeCqQC (tcp sk known)
  baker_companion_key: tz4Jch5SGWSot9uiSUh9zVtWmDJ7VAPPc4gB (tcp sk known)
  ```
4. Set `baker_consensus_key` as your consensus key with:
  ```
  octez-client --wait none set consensus key for <manager_key> to baker_consensus_key
  ```
5. Set `baker_companion_key` as your companion key with
  ```
  octez-client --wait none set companion key for <manager_key> to baker_companion_key
  ```
6. The Tezos RPI BLS signer is ready to sign for `baker_consensus_key` and `baker_companion_key`.

## Real-world Setup Examples

For detailed real-world implementation examples and troubleshooting, see:
- **[Seoul Testnet Setup](SEOUL_TESTNET_SETUP.md)** - Complete walkthrough of BLS hardware signing setup with specific testnet configuration, including troubleshooting common issues and verification steps.

## Configuration

### SSH

> [!CAUTION] The ssh connection is enabled by default on the pre-built image.
> It uses the login `pi` and the password `blsigner`.
> You should either disable the ssh connection or restrict access to only the authorised key.

### Signer

- The signer writes some `HighWatermarks` each time a block or consensus operation is
  signed.
  This behaviour helps prevent double baking or double consensus misbehavior, but if you want to disable it, you can remove the `--check-high-watermark` argument from the `launch_signer.sh` script on the Raspberry Pi.
- The signer allows only blocks and consensus operation signing.
  We strongly recommend that you use the signer for only these purposes, but if you want to sign other types of operations such as a transfer or `drain_delegate` with the stored keys, you can update the `launch_signer.sh` script to allow them.
  To allow other types of signing, remove the `--magic-bytes 0x11,0x12,0x13` argument.
  You can also add `0x03` to allow transfers.
  To learn more about this parameter, see the [Octez signer
  documentation](https://octez.tezos.com/docs/user/key-management.html#signer-requests).

## Frequently asked questions

See [FAQ](docs/FAQ.md)

## Contributing

This project is fully community-driven.
Issues, feature requests, docs, and pull requests are all welcome!
Please read [CONTRIBUTING.md](CONTRIBUTING.md) before you start.

## License

MIT License © 2025 Nomadic-labs.
See [LICENSE](LICENSE) for details.
