#!/bin/bash

SIGNER_BIN_BASENAME="arm64-octez-signer"
SIGNER_BIN="/home/pi/$SIGNER_BIN_BASENAME"

SIGNER_ID="$(/bin/pidof $SIGNER_BIN_BASENAME)"

if [ -n "$SIGNER_ID" ]; then
  echo -n "Signer already running. Restarting it ... "
  kill -9 "$SIGNER_ID"
  echo "Done"
fi

echo -n "Launching signer ... "
"$SIGNER_BIN" -d /home/pi/.tezos-signer-encrypted launch socket signer -a 10.0.0.1 -W --allow-list-known-keys --allow-to-prove-possession --check-high-watermark --magic-bytes 0x11,0x12,0x13 &
echo "Done"
