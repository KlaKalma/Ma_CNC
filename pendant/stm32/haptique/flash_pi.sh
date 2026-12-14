#!/bin/bash
# Compile et flashe le pendant depuis le Raspberry Pi, par l'USB, sans ST-Link ni BOOT0.
#   ./flash_pi.sh
# La commande "B" fait sauter le firmware en place au bootloader systeme (DFU), puis
# dfu-util ecrit la flash et relance la carte. Premiere fois, ou firmware plante :
# maintenir BOOT0, appuyer sur RST, relacher BOOT0, puis relancer ce script.
# La calibration (derniere page de flash, 0x0807F800) n'est pas effacee.
set -e
cd "$(dirname "$0")"
~/.platformio-venv/bin/pio run -e g474_pi | grep -E 'Flash:|SUCCESS|FAILED|error'
BIN=.pio/build/g474_pi/firmware.bin

if ! lsusb -d 0483:df11 >/dev/null; then
  echo "passage en bootloader"
  # Port garde ouvert un instant : ferme tout de suite, la commande peut se perdre.
  python3 -c "
import serial, time
s = serial.Serial('/dev/pendant')
s.write(b'B\n'); s.flush(); time.sleep(1)" 2>/dev/null || true
  for i in $(seq 10); do lsusb -d 0483:df11 >/dev/null && break; sleep 1; done
fi
lsusb -d 0483:df11 >/dev/null || { echo "pas de bootloader : BOOT0 + RST"; exit 1; }

# "Error during download get_status" a la fin est normal : le bootloader part sans repondre.
sudo dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D "$BIN" 2>&1 | tr '\r' '\n' \
  | grep -E 'successfully|rror' || true

for i in $(seq 15); do [ -e /dev/pendant ] && break; sleep 1; done
[ -e /dev/pendant ] && echo "pendant relance" || { echo "pendant absent apres le flash"; exit 1; }
