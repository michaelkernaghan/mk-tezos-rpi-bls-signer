#!/bin/bash

#set -x

BLS_SIGNER_INTERFACE="usblsigner0"

while ! ip link show $BLS_SIGNER_INTERFACE | grep -q 'state UP'; do
  echo "$(date) - waiting for $BLS_SIGNER_INTERFACE to be up"
  sleep 2
done

BLS_SIGNER_ADDR="10.0.0.1"
BLS_SIGNER_USER="pi"

# WARNING: un-encrypted password for testing purpose only!
BLS_SIGNER_PWD="blsigner"

ssh -l $BLS_SIGNER_USER $BLS_SIGNER_ADDR '/home/pi/launch_signer.sh'
