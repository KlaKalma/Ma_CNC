#!/bin/bash
# reset_codeur.sh -- efface l'alarme codeur absolu d'un variateur LC10E par le bus
#
#   scripts/reset_codeur.sh 13        (11 = X, 12 = Y, 13 = Z)
#
# Cas d'usage : moteur rebranche -> "Joint N amplifier fault", 0x603F = 0x7305,
# alarme variateur Er.731 (pile codeur) / Er.733 (comptage multi-tours).
# Fait l'equivalent du panneau : P0D-20 = 2 (reset defaut + multi-tours) puis
# P0D-01 = 1 (reset defaut). Parametre Pgg-yy = objet 0x20gg, sous-index yy+1.
#
# ATTENTION : P0D-20 = 2 remet le compte de tours a zero -> la position absolue de
# l'axe est perdue. Sur X (HOME_ABSOLUTE_ENCODER) il faut refaire la calibration
# d'origine ensuite (cf. CLAUDE.md, section Homing).
#
# Marche LinuxCNC lance (maitre en OP). Sans LinuxCNC, le maitre doit tourner.
set -e
S=${1:?usage: $0 <slave 11|12|13>}
lire() { ethercat upload -p "$S" "$1" "$2" --type uint16 | awk '{print $1}'; }

echo "slave $S avant : 603F=$(lire 0x603F 0)  alarme P0B-34=$(lire 0x200B 35)"
if [ "$(lire 0x603F 0)" = "0x0000" ]; then
  echo "aucun defaut : rien a faire (P0D-20 effacerait le multi-tours pour rien)"
  exit 0
fi
read -r -p "Remettre a zero le multi-tours du slave $S ? [o/N] " r
[ "$r" = o ] || exit 1
ethercat download -p "$S" 0x200D 21 2 --type uint16   # P0D-20 = 2
sleep 1
ethercat download -p "$S" 0x200D 2 1 --type uint16    # P0D-01 = 1
sleep 1
echo "slave $S apres : 603F=$(lire 0x603F 0)  alarme P0B-34=$(lire 0x200B 35)"
echo "si le defaut reste : couper/remettre le variateur, puis relancer ce script"
