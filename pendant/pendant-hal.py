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
        M n               impose le mode n de l'ecran (-1 = mode normal)

En mode CNC (mode == --mode-cnc), `cran` vaut l'indice de l'axe choisi :
0 = X, 1 = Y, 2 = Z ; toute autre valeur = aucun axe.

Mode RONDS (pin pendant.ronds, case "Ronds" du panneau) : le volant passe en
pendant (mode 0 de l'ecran, 100 crans par tour, sans butee) et X et Y decrivent
un cercle de rayon `pendant.rayon` qui passe par la position de depart. Le
volant ET la molette font avancer l'angle : un tour de volant = un tour de
cercle, un cran de molette = 1/--ronds-molette de tour. Vitesse sur le cercle
bornee a `pendant.vmax` mm/s, quelle que soit la vitesse du volant.

Pins exposees :
    pendant.counts-x/y/z (s32, out) crans accumules cote hote, par axe ->
                                  axis.L.jog-counts ; en mode CNC la molette
                                  pousse l'axe choisi, en mode RONDS le
                                  cercle pousse X et Y
    pendant.scale    (float, out) mm par count -> axis.L.jog-scale : increment
                                  d'Axis en mode CNC, 1 um en mode RONDS
    pendant.increment (float, in) axisui.jog.increment (0 = "Continuous")
    pendant.ronds    (bit, in)    demande du mode RONDS
    pendant.ronds-actif (bit, out) le cercle est en cours
    pendant.rayon    (float, param) rayon du cercle en mm, lu a l'entree
    pendant.vmax     (float, param) vitesse maxi sur le cercle, mm/s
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
import math
import os
import sys
import time

import hal
import serial

AXES = "xyz"
PAS_RONDS = 0.001        # mm par count en mode RONDS
INC_REPLI = 0.100        # increment quand Axis est en "Continuous"
CRANS_VOLANT = 100.0     # crans par tour du volant en mode pendant (profil_pendant)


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
    p.add_argument("--mode-ronds", type=int, default=0,
                   help="mode de l'ecran ou le volant est un pendant (defaut: 0)")
    p.add_argument("--ronds-molette", type=float, default=100.0,
                   help="crans de molette par tour de cercle (defaut: 100)")
    p.add_argument("--rayon", type=float, default=5.0,
                   help="rayon initial du cercle, mm (defaut: 5)")
    p.add_argument("--vmax", type=float, default=20.0,
                   help="vitesse maxi sur le cercle, mm/s (defaut: 20)")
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
        self.last_cran = 0
        self.counts = [0, 0, 0]
        self.jog = 0                 # crans de molette pas encore appliques
        self.tours = 0.0             # angle voulu sur le cercle, en tours
        self.tours_suivi = 0.0       # angle applique (borne en vitesse)
        self.ronds = False
        self.ronds_base = (0, 0)
        self.ronds_r = 0.0
        self.t_prec = time.time()
        self.scale = INC_REPLI
        self.mode_envoye = None
        self.next_mode_send = 0.0
        self.rx_count = 0
        self.mode = -1
        self.cran = 0
        self.next_open_attempt = 0.0
        self.sent_um = None
        self.next_send = 0.0

        self.h = hal.component(args.name)
        self.h.newpin("scale", hal.HAL_FLOAT, hal.HAL_OUT)
        self.h.newpin("increment", hal.HAL_FLOAT, hal.HAL_IN)
        self.h.newpin("ronds", hal.HAL_BIT, hal.HAL_IN)
        self.h.newpin("ronds-actif", hal.HAL_BIT, hal.HAL_OUT)
        self.h.newparam("rayon", hal.HAL_FLOAT, hal.HAL_RW)
        self.h.newparam("vmax", hal.HAL_FLOAT, hal.HAL_RW)
        self.h.newpin("online", hal.HAL_BIT, hal.HAL_OUT)
        self.h.newpin("rx-count", hal.HAL_S32, hal.HAL_OUT)
        self.h.newpin("cnc", hal.HAL_BIT, hal.HAL_OUT)
        self.h.newpin("mode", hal.HAL_S32, hal.HAL_OUT)
        self.h.newpin("cran", hal.HAL_S32, hal.HAL_OUT)
        for a in AXES:
            self.h.newpin("jog-" + a, hal.HAL_BIT, hal.HAL_OUT)
            self.h.newpin("counts-" + a, hal.HAL_S32, hal.HAL_OUT)
            self.h.newpin("pos-" + a, hal.HAL_FLOAT, hal.HAL_IN)
        self.h["rayon"] = args.rayon
        self.h["vmax"] = args.vmax
        self.h["scale"] = self.scale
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
        self.mode_envoye = None       # la carte a pu redemarrer : on renvoie M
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

        # Deltas appliques seulement entre deux trames du MEME mode : au
        # changement de mode le cran repart de 0 et la molette a pu servir
        # a choisir le mode. On suit les valeurs sans appliquer le saut.
        if self.last_molette is not None and mode == self.mode:
            dm = molette - self.last_molette
            if mode == self.args.mode_cnc:
                self.jog += dm
            elif mode == self.args.mode_ronds:
                self.tours += (cran - self.last_cran) / CRANS_VOLANT \
                    + dm / self.args.ronds_molette
        self.last_molette = molette
        self.last_cran = cran
        self.mode = mode
        self.cran = cran

        self.rx_count += 1
        self.last_rx = time.time()
        if self.args.verbose:
            print("pendant: %s -> counts=%s tours=%.3f"
                  % (line, self.counts, self.tours), file=sys.stderr)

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

    def send_mode(self, voulu):
        """Impose le mode de l'ecran : `voulu` = mode RONDS, ou -1 pour rendre
        la main au firmware. Renvoye tant que la carte ne l'a pas pris."""
        now = time.time()
        pris = (self.mode == voulu) if voulu >= 0 \
            else (self.mode != self.args.mode_ronds)
        if voulu == self.mode_envoye and (pris or now < self.next_mode_send):
            return
        try:
            self.port.write(b"M %d\n" % voulu)
        except (OSError, serial.SerialException) as e:
            print("pendant: ecriture perdue: %s" % e, file=sys.stderr)
            self.close_port()
            return
        self.mode_envoye = voulu
        self.next_mode_send = now + 1.0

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

    # -- jog ----------------------------------------------------------

    def update_counts(self, axe, ronds):
        """Fait avancer counts-x/y/z.

        Piege : motion multiplie le DELTA de counts par jog-scale, lu a
        chaque periode servo. Changer scale et counts dans la meme passe
        peut faire lire le nouveau delta avec l'ancienne echelle (x100 entre
        0,1 mm et 1 um). Donc : quand l'echelle change, cette passe ne
        change QUE l'echelle ; les counts suivent a la passe d'apres (5 ms,
        soit 5 periodes servo plus tard)."""
        now = time.time()
        dt, self.t_prec = now - self.t_prec, now

        inc = self.h["increment"]
        scale = PAS_RONDS if ronds else (inc if inc > 0.0 else INC_REPLI)
        if scale != self.scale:
            self.scale = scale
            self.h["scale"] = scale
            self.jog = 0
            return

        if ronds and not self.ronds:
            # Entree : le cercle part de la position actuelle, sans saut.
            self.ronds = True
            self.ronds_base = (self.counts[0], self.counts[1])
            self.ronds_r = max(0.0, min(float(self.h["rayon"]), 100.0))
            self.tours = self.tours_suivi = 0.0
            print("pendant: ronds, rayon %.3f mm" % self.ronds_r,
                  file=sys.stderr)
            return
        if not ronds:
            if self.ronds:
                print("pendant: fin des ronds", file=sys.stderr)
            self.ronds = False      # on s'arrete la ou on est, sans retour
            if axe >= 0:
                self.counts[axe] += self.jog
            self.jog = 0
            return

        # Angle applique borne en vitesse : un coup de volant ne lance pas
        # les moteurs a 500 mm/s (MAX_VELOCITY de l'INI).
        r = self.ronds_r
        if r <= 0.0:
            return
        pas = max(0.0, float(self.h["vmax"])) * min(dt, 0.05) \
            / (2.0 * math.pi * r)
        ecart = self.tours - self.tours_suivi
        self.tours_suivi += max(-pas, min(pas, ecart))
        a = 2.0 * math.pi * self.tours_suivi
        bx, by = self.ronds_base
        self.counts[0] = bx + int(round(r * (math.cos(a) - 1.0) / PAS_RONDS))
        self.counts[1] = by + int(round(r * math.sin(a) / PAS_RONDS))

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

                demande = bool(self.h["ronds"])
                if self.port is not None:
                    self.send_mode(self.args.mode_ronds if demande else -1)

                cnc = online and self.mode == self.args.mode_cnc
                axe = self.cran if cnc and 0 <= self.cran < len(AXES) else -1
                if axe >= 0:
                    self.send_position(axe)
                ronds = online and demande and \
                    self.mode == self.args.mode_ronds
                self.update_counts(axe, ronds)

                self.h["online"] = online
                self.h["rx-count"] = self.rx_count
                self.h["cnc"] = cnc
                self.h["mode"] = self.mode
                self.h["cran"] = self.cran
                self.h["ronds-actif"] = self.ronds
                for i, a in enumerate(AXES):
                    self.h["jog-" + a] = (i == axe) or (self.ronds and i < 2)
                    self.h["counts-" + a] = self.counts[i]

                time.sleep(0.005)
        except KeyboardInterrupt:
            pass
        finally:
            if self.port is not None:
                try:
                    self.port.write(b"M -1\n")   # volant rendu au mode CNC
                    self.port.flush()
                except Exception:
                    pass
            self.close_port()


if __name__ == "__main__":
    Pendant(parse_args()).run()
