## Frequently asked question

### What is a signer?
A signer is a piece of software that aims to sign data, such as blocks and operations (attestations, transfers, …), to authorize, identify and securise transactions.

### What is a consensus key?
A consensus key is a dedicated cryptographic key used, by bakers, to sign and validate blocks and consensus operations (preattestations and attestations). It enhances bakers’ operational security by allowing them to rotate keys, without exposing their main account, protecting funds and improving flexibility.

### Why is it necessary to switch to a dedicated signing device?
It is not necessary to switch to the Tezos RPI BLS signer in particular. Indeed, one can use a custom device or use a signer on its own machine. However, it is necessary to efficiently use BLS signing curves to participate in consensus, as we intend to enable in future protocol upgrades. The Tezos RPI BLS signer is a secure and easy way to do so.

### Who should use the Tezos RPI BLS signer device?
The Tezos RPI BLS signer device is expected to be used by small/mid-size baker, baking with a custom setup and physical access to the hardware.

### What is the Tezos RPI BLS signer hardware?
The Tezos RPI BLS signer is a Raspberry Pi Zero 2 computer, enclosed in a case with an e-ink touch screen.

### Is the Tezos RPI BLS signer secured?
The Tezos RPI BLS signer is quite secured. Indeed, it can only be accessed through the usb port (no ethernet nor wifi) and blocks all communication schemes but the signer one. In addition to that, only the consensus key is stored on the device. Furthermore, the signer is protected from replay attacks and will filter transactions to allow signing only blocks, attestations, pre-attestation and update consensus key – draining the delegate won’t be allowed.

### Are my keys safe when stored on the Tezos RPI BLS signer?
The consensus key is securely stored on the device in a protected vault and is decrypted upon entering the device's password.

### Why can’t I use my Ledger device for BLS signing?
Unfortunately, even the latest Ledger devices are too slow to sign using the BLS curves. Using such a slow device is not compatible with the next protocol to come, enabling a faster finality with a higher block pace.

### Can I buy an HSM instead?
Unfortunately, there is no HSM implementing the BLS curves for now. If BLS compatible HSM is released one day, yes, you will be able to switch to it.

### Are there alternative devices to sign with BLS?
Apart from the Ledger, yes, there are some but they are usually slow.
We are considering adding hardware encryption to the SD card (persistent storage) using additional devices to our current system to increase security.
Furthermore, it is possible to build alternatives to the Tezos RPI BLS signer based on any computer of your choice. Beside being able to run an octez-signer (amd64 or arm64 device), to enable as much security as possible an alternate solution needs to allow to control how it connects to the host baker (Tezos RPI BLS signer relies on ethernet over usb) and to provide a firewall to forbid any intrusion. Linux based Raspberry Pi "clones" could probably offer the same kind of performance and safety.

### What if my BLSigner got stolen?
If your device falls in malicious hands, only the consensus key is compromised. Considering a consensus key associated with a baking key that stakes most of its funds the safety of our solutions seems sufficient. However, if the key is compromised, you must rapidly disable the consensus key and setup a new one. By acting rapidly, you should not lose too many baking rights.
Additional hardware solutions could increase the safety, like intrusion detection cases that burn the SD card (persistent storage). We will not implement such mechanisms but as software, scripts and designs are open source you should be able to implement them if you consider it necessary for your use.

### How do I backup my Tezos RPI BLS signer?
You don’t. If you lose it or if it does not work anymore, you need to revoke the consensus key associated with it and set up a new one on a new device.

### Can I export the keys from my Tezos RPI BLS signer?
No. You can simply show the public key hash of the Tezos RPI BLS signer when the device is unlocked.

### Can I drain the account from the consensus key?
In the scenario that the host computer has been breached, a malicious person could try to send a drain delegate operation to the Tezos RPI BLS signer. We have added some safeguard to avoid this by allowing only signature for blocks, consensus operations (attestation, preattestation) and update consensus key specific signature. For the BLS consensus key, we need to provide a proof of possession at the update consensus key time, the proof will be the signature of the public key by the secret key.

### Can I store other keys in the Tezos RPI BLS signer?
Technically, yes, as it used the octez-signer that is capable of generating and dealing with all the keys supported on Tezos. However, we are not considering adding the ability to generate or import non BLS keys for now.

### Does it support other curves?
Technically, yes, as it is a standard ARM machine based on a UNIX operating system that can support any curves that can be implemented on such a generic device. However, we are not considering adding the support of other curves for now.
