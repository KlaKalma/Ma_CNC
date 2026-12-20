#!/usr/bin/env python3
"""
axes_absents.py — Simule automatiquement les axes dont le moteur n'est pas branché

POURQUOI
  Sans codeur, un variateur LC10E est en défaut 0x7305 (capteur absent). cia402
  remonte ce défaut dès la mise en marche et LinuxCNC coupe aussitôt la machine :
  un seul moteur débranché empêche de tester les autres.

CE QUE ÇA FAIT
  Appelé au démarrage en tête de LC10E.hal, AVANT le chargement de lcec : ensuite
  le maître EtherCAT ne traite plus les SDO tant que les threads HAL ne tournent pas
  (`halcmd start` n'arrive qu'après tous les HALFILE). Pour chaque variateur, lit
  le code d'erreur 0x603F par SDO. Si c'est 0x7305, écrit dans le
  fichier HAL généré (sourcé juste après) de quoi simuler le joint :
    - défaut et enable du variateur détachés : il n'est jamais activé ;
    - consigne bouclée sur le retour : l'axe « bouge » à l'écran seulement ;
    - FREIN GARDÉ SERRÉ : un câble codeur débranché n'implique pas un câble
      de puissance débranché, et un Z desserré sans asservissement tombe ;
    - message dans Axis à chaque mise en marche.

SÉCURITÉ
  Décision prise une seule fois, au démarrage, et uniquement sur 0x7305. Un défaut
  qui apparaît en cours d'usage n'est JAMAIS masqué. Variateur muet ou lecture
  impossible = axe considéré présent (comportement normal : défaut à la mise en
  marche), jamais simulé par défaut.

Usage :
    LC10E.hal, avant lcec :  loadusr -w ./scripts/axes_absents.py /tmp/axes_absents.hal
    axes_absents.hal :       source /tmp/axes_absents.hal
"""

import subprocess
import sys
import time

# joint, lettre, position EtherCAT du variateur (cf. CLAUDE.md), canal de frein EL2024
AXES = [(0, "x", 11, 0), (1, "y", 12, 1), (2, "z", 13, 2)]
CAPTEUR_ABSENT = 0x7305


def code_erreur(slave):
    """Code 0x603F du variateur, ou None si illisible."""
    for _ in range(3):
        try:
            r = subprocess.run(["ethercat", "upload", "-p", str(slave), "0x603F", "0"],
                               capture_output=True, text=True, timeout=3)
            if r.returncode == 0:
                return int(r.stdout.split()[0], 0)
        except (OSError, subprocess.TimeoutExpired, ValueError, IndexError):
            pass
        time.sleep(0.5)
    return None


def hal_joint_simule(joint, lettre, frein):
    return [
        "# %s : moteur absent (defaut 0x%04X) -> joint %d simule"
        % (lettre.upper(), CAPTEUR_ABSENT, joint),
        "unlinkp joint.%d.amp-fault-in" % joint,
        "unlinkp cia402.%d.enable" % joint,
        "unlinkp pid.%s.enable" % lettre,
        "unlinkp joint.%d.motor-pos-fb" % joint,
        "net %s-pos-cmd => joint.%d.motor-pos-fb" % (lettre, joint),
        "unlinkp lcec.0.1.dout-%d" % frein,
        "",
    ]


def main():
    sortie = sys.argv[1] if len(sys.argv) > 1 else "/tmp/axes_absents.hal"
    lignes = ["# Genere par scripts/axes_absents.py au demarrage -- ne pas editer", ""]
    absents = []
    for joint, lettre, slave, frein in AXES:
        code = code_erreur(slave)
        if code == CAPTEUR_ABSENT:
            absents.append(lettre.upper())
            lignes += hal_joint_simule(joint, lettre, frein)
        etat = "illisible -> considere present" if code is None else "0x%04X" % code
        print("axes_absents: %s (slave %d) : %s%s"
              % (lettre.upper(), slave, etat,
                 " -> SIMULE" if code == CAPTEUR_ABSENT else ""), file=sys.stderr)

    if absents:
        noms = " ".join(absents)
        lignes += [
            "loadrt message names=msg-axes-absents "
            "messages=\"Moteur non branche sur %s : axe simule (bouge a l ecran seulement)\""
            % noms,
            "addf msg-axes-absents servo-thread",
            "net axes-absents-machine-on motion.motion-enabled => msg-axes-absents.trigger",
        ]
    with open(sortie, "w") as f:
        f.write("\n".join(lignes) + "\n")


if __name__ == "__main__":
    main()
