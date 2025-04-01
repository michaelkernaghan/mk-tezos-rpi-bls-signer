#!/bin/bash

SIGNER_BIN_BASENAME="arm64-octez-signer"
SIGNER_BIN="/home/pi/$SIGNER_BIN_BASENAME"

SIGNER_ID="$(/bin/pidof $SIGNER_BIN_BASENAME)"

SIGNER_LOG_FILE="/home/pi/octez-signer.log"

if [ ! -z "$SIGNER_ID" ]; then
  echo -n "Signer already running. Restarting it ... "
  kill -9 $SIGNER_ID
  echo "Done"
fi

echo -n "Launching signer ... "
"$SIGNER_BIN" -d /home/pi/.tezos-signer-encrypted launch socket signer -a 10.0.0.1 -W --allow-list-known-keys >> $SIGNER_LOG_FILE 2>&1 &
echo "Done"

echo "$(head -n 1 $SIGNER_LOG_FILE)"
