#!/usr/bin/env python3
"""
pendant-hal.py -- composant HAL userspace pour le pendant USB (Ma_CNC)

Pendant STM32 (pendant/stm32/haptique) : volant haptique + molette + ecran.
En mode CNC, le volant haptique choisit l'axe (3 crans X / Y / Z) et la
molette le deplace. L'ecran du pendant affiche la position de l'axe choisi.

    loadusr -Wn pendant ./pendant/pendant-hal.py --device /dev/pendant

Protocole (lignes de texte, port serie virtuel) :
    carte -> hote, toutes les 20 ms :
        P mode cran molette axe_um broche jog_pct crc
    hote -> carte :
        A axe_um          position de l'axe choisi, en um, pour l'ecran

En mode CNC (mode == --mode-cnc), `cran` vaut l'indice de l'axe choisi :
0 = X, 1 = Y, 2 = Z ; toute autre valeur = aucun axe.

Pins exposees :
    pendant.counts   (s32, out)   crans de molette, accumules cote hote, et
                                  SEULEMENT en mode CNC -> axis.N.jog-counts
    pendant.jog-x/y/z (bit, out)  axe choisi au volant, et liaison vivante,
                                  et mode CNC -> axis.N.jog-enable
    pendant.cnc      (bit, out)   le pendant est en mode CNC
    pendant.mode     (s32, out)   mode de l'ecran (diagnostic)
    pendant.cran     (s32, out)   cran du volant (diagnostic)
    pendant.online   (bit, out)   true tant que des trames arrivent ; retombe
                                  apres --timeout secondes de silence
    pendant.rx-count (s32, out)   nombre de trames recues (diagnostic)
    pendant.pos-x/y/z (float, in) position affichee par Axis, en mm, renvoyee
                                  a l'ecran pour l'axe choisi

SECURITE : l'USB n'est pas temps reel. Ce composant ne porte AUCUNE fonction
de securite. L'E-stop reste cable sur le bus EtherCAT. `online` sert
uniquement a inhiber le jog si le pendant est debranche en cours d'usage.

Le compteur HAL est un accumulateur local alimente par les DELTAS de la
molette : un reboot de la carte, un rebranchement ou un passage par un autre
mode (ou la molette sert a changer de mode) ne provoque jamais de saut de jog.
"""

import argparse
import os
import sys
import time

import hal
import serial

AXES = "xyz"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device", default="/dev/pendant",
                   help="port serie du pendant (defaut: /dev/pendant)")
    p.add_argument("--baud", type=int, default=115200,
                   help="debit (ignore en USB natif, mais requis par le driver)")
    p.add_argument("--name", default="pendant",
                   help="nom du composant HAL (defaut: pendant)")
    p.add_argument("--timeout", type=float, default=0.5,
                   help="secondes de silence avant online=false (defaut: 0.5)")
    p.add_argument("--mode-cnc", type=int, default=8,
                   help="numero du mode CNC dans le firmware (defaut: 8)")
    p.add_argument("--verbose", action="store_true",
                   help="trace les trames sur stderr")
    return p.parse_args()


class Pendant:
    def __init__(self, args):
        self.args = args
        self.port = None
        self.buf = b""
        self.last_rx = 0.0
        self.last_molette = None     # None = pas encore synchronise
        self.counts = 0
        self.rx_count = 0
        self.mode = -1
        self.cran = 0
        self.next_open_attempt = 0.0
        self.sent_um = None
        self.next_send = 0.0

        self.h = hal.component(args.name)
        self.h.newpin("counts", hal.HAL_S32, hal.HAL_OUT)
        self.h.newpin("online", hal.HAL_BIT, hal.HAL_OUT)
        self.h.newpin("rx-count", hal.HAL_S32, hal.HAL_OUT)
        self.h.newpin("cnc", hal.HAL_BIT, hal.HAL_OUT)
        self.h.newpin("mode", hal.HAL_S32, hal.HAL_OUT)
        self.h.newpin("cran", hal.HAL_S32, hal.HAL_OUT)
        for a in AXES:
            self.h.newpin("jog-" + a, hal.HAL_BIT, hal.HAL_OUT)
            self.h.newpin("pos-" + a, hal.HAL_FLOAT, hal.HAL_IN)
        self.h.ready()

    # -- liaison serie ------------------------------------------------

    def open_port(self):
        now = time.time()
        if now < self.next_open_attempt:
            return False
        self.next_open_attempt = now + 1.0
        if not os.path.exists(self.args.device):
            return False
        try:
            self.port = serial.Serial(self.args.device, self.args.baud,
                                      timeout=0)
            self.port.reset_input_buffer()
        except (OSError, serial.SerialException) as e:
            print("pendant: ouverture %s impossible: %s"
                  % (self.args.device, e), file=sys.stderr)
            self.close_port()
            return False
        self.buf = b""
        self.last_molette = None      # resynchronisation sans saut
        self.sent_um = None
        self.last_rx = time.time()
        print("pendant: connecte sur %s" % self.args.device, file=sys.stderr)
        return True

    def close_port(self):
        if self.port is not None:
            try:
                self.port.close()
            except Exception:
                pass
        self.port = None
        self.last_molette = None
        self.mode = -1

    # -- trames -------------------------------------------------------

    def handle_line(self, line):
        line = line.strip()
        if not line.startswith("P "):
            return
        parts = line.split()
        if len(parts) < 8:
            return
        try:
            mode, cran, molette = int(parts[1]), int(parts[2]), int(parts[3])
        except ValueError:
            return

        # La molette ne deplace l'axe qu'en mode CNC : ailleurs elle sert a
        # changer de mode. On suit sa valeur sans appliquer le delta.
        if self.last_molette is not None and mode == self.args.mode_cnc \
                and self.mode == self.args.mode_cnc:
            self.counts += molette - self.last_molette
        self.last_molette = molette
        self.mode = mode
        self.cran = cran

        self.rx_count += 1
        self.last_rx = time.time()
        if self.args.verbose:
            print("pendant: %s -> counts=%d" % (line, self.counts),
                  file=sys.stderr)

    def poll(self):
        try:
            data = self.port.read(256)
        except (OSError, serial.SerialException) as e:
            print("pendant: lecture perdue: %s" % e, file=sys.stderr)
            self.close_port()
            return
        if data:
            self.buf += data
            while b"\n" in self.buf:
                raw, self.buf = self.buf.split(b"\n", 1)
                self.handle_line(raw.decode("ascii", "replace"))
            if len(self.buf) > 512:      # ligne aberrante : on jette
                self.buf = b""

    def send_position(self, axe):
        """Renvoie a l'ecran la position de l'axe choisi, sur changement ou
        toutes les 0,5 s (une ligne perdue ne laisse pas l'ecran faux)."""
        um = int(round(self.h["pos-" + AXES[axe]] * 1000.0))
        now = time.time()
        if um == self.sent_um and now < self.next_send:
            return
        try:
            self.port.write(b"A %d\n" % um)
        except (OSError, serial.SerialException) as e:
            print("pendant: ecriture perdue: %s" % e, file=sys.stderr)
            self.close_port()
            return
        self.sent_um = um
        self.next_send = now + 0.5

    # -- boucle -------------------------------------------------------

    def run(self):
        try:
            while True:
                if self.port is None:
                    if self.open_port():
                        continue
                else:
                    self.poll()

                online = (self.port is not None and
                          (time.time() - self.last_rx) < self.args.timeout)
                if self.port is not None and not online:
                    # Carte muette : cable arrache ou firmware plante.
                    print("pendant: silence > %.1fs, reconnexion"
                          % self.args.timeout, file=sys.stderr)
                    self.close_port()

                cnc = online and self.mode == self.args.mode_cnc
                axe = self.cran if cnc and 0 <= self.cran < len(AXES) else -1
                if axe >= 0:
                    self.send_position(axe)

                self.h["counts"] = self.counts
                self.h["online"] = online
                self.h["rx-count"] = self.rx_count
                self.h["cnc"] = cnc
                self.h["mode"] = self.mode
                self.h["cran"] = self.cran
                for i, a in enumerate(AXES):
                    self.h["jog-" + a] = (i == axe)

                time.sleep(0.005)
        except KeyboardInterrupt:
            pass
        finally:
            self.close_port()


if __name__ == "__main__":
    Pendant(parse_args()).run()
