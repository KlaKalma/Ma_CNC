#!/usr/bin/env python3
"""
lecteur.py -- releve l'etat de la CN pour la page /cnc/ du site (lecture seule)

Lance par LinuxCNC (site/site.hal) et arrete avec lui :
    loadusr ./site/lecteur.py

Une fois par seconde, lit linuxcnc.stat() et des pins HAL, puis ecrit
/run/cnc-etat/etat.json, que site/serveur.py sert au Pi du site.

LECTURE SEULE, volontairement :
  - pas de linuxcnc.command(), pas de hal.set_p, aucune pin exportee, aucun net ;
  - pas de linuxcnc.error_channel() : c'est une file, un message lu ici
    n'apparaitrait plus dans Axis.

NE GENE PAS LE TEMPS REEL : priorite la plus basse, hors des coeurs 2 et 3
(isolcpus). Lance sans -W : s'il plante, LinuxCNC demarre et tourne quand meme.
"""
import array
import json
import os
import signal
import sys
import time

DOSSIER = os.environ.get("CNC_ETAT_DIR", "/run/cnc-etat")
SORTIE = os.path.join(DOSSIER, "etat.json")
ABSENTS = os.environ.get("CNC_ABSENTS", "/tmp/axes_absents.hal")
PERIODE = float(os.environ.get("CNC_PERIODE", "1.0"))
COEURS_TEMPS_REEL = {2, 3}
TAILLE_MAX = 100 * 1024 * 1024   # au-dela : ni nombre de lignes ni extrait
AUTOUR = 3                       # lignes de G-code montrees avant et apres

# joint, lettre, position EtherCAT du variateur (cf. CLAUDE.md)
AXES = [(0, "x", 11), (1, "y", 12), (2, "z", 13)]


def dit(msg):
    print("lecteur-site: " + msg, file=sys.stderr, flush=True)


class Programme:
    """Fichier charge : nombre de lignes et extrait, sans le garder en memoire."""

    def __init__(self):
        self.cle = None
        self.debuts = None

    def _indexer(self, chemin):
        try:
            s = os.stat(chemin)
        except OSError:
            self.cle = self.debuts = None
            return
        cle = (chemin, s.st_mtime_ns, s.st_size)
        if cle == self.cle:
            return
        self.cle, self.debuts = cle, None
        if s.st_size > TAILLE_MAX:
            return
        debuts, pos = array.array("Q"), 0
        try:
            with open(chemin, "rb") as f:
                for ligne in f:
                    debuts.append(pos)
                    pos += len(ligne)
        except OSError:
            return
        self.debuts = debuts

    def lire(self, chemin, ligne):
        """(nombre de lignes ou None, [{"n", "texte"}] autour de `ligne`)."""
        if not chemin:
            return None, []
        self._indexer(chemin)
        if self.debuts is None:
            return None, []
        total, extrait = len(self.debuts), []
        if ligne and 1 <= ligne <= total:
            a, b = max(1, ligne - AUTOUR), min(total, ligne + AUTOUR)
            try:
                with open(chemin, "rb") as f:
                    f.seek(self.debuts[a - 1])
                    for n in range(a, b + 1):
                        t = f.readline(400).decode("utf-8", "replace").rstrip("\r\n")
                        extrait.append({"n": n, "texte": t[:200]})
                        if n < b:
                            f.seek(self.debuts[n])
            except OSError:
                extrait = []
        return total, extrait


class Chrono:
    """Temps d'usinage, pauses deduites, et souvenir du dernier programme."""

    def __init__(self):
        self.actif = False
        self.cours = None
        self.dernier = None
        self.t = None

    def suivre(self, actif, pause, fichier, ligne, total, maintenant):
        dt = 0.0 if self.t is None else maintenant - self.t
        self.t = maintenant
        if actif and not self.actif:
            self.cours = {"fichier": fichier, "debut": time.time(), "duree_s": 0.0, "ligne": 0, "lignes": total}
        elif actif and not pause:
            self.cours["duree_s"] += dt
        if actif and ligne:
            self.cours["ligne"] = ligne
            self.cours["lignes"] = total
        if self.actif and not actif:
            # Une fin normale et un arret a la main se ressemblent vus d'ici :
            # on garde la derniere ligne atteinte, sans pretendre savoir.
            self.dernier = dict(self.cours, fin=time.time())
            self.cours = None
        self.actif = actif
        return self.cours


def axes_simules():
    """Lettres des axes simules par scripts/axes_absents.py a ce demarrage."""
    try:
        with open(ABSENTS) as f:
            lignes = f.read().splitlines()
    except OSError:
        return []
    return [a for _, a, _ in AXES
            if any(l.startswith("# %s : moteur absent" % a.upper()) for l in lignes)]


def codes(valeurs, lettre):
    """(-1, 540, 21, ...) -> ["G54", "G2.1"...]. G : dixiemes ; M : entiers.
    Le premier element est un numero de sequence, pas un code. Le dixieme M n'est
    jamais rempli par LinuxCNC : il vaut 0 et se lirait « M0 »."""
    res = []
    for v in valeurs[1:]:
        if v < 0:
            continue
        if lettre == "G":
            res.append("G%d" % (v // 10) + (".%d" % (v % 10) if v % 10 else ""))
        else:
            res.append("M%d" % v)
    return res


class Lecteur:
    def __init__(self, linuxcnc, hal):
        self.lc, self.hal = linuxcnc, hal
        self.stat = linuxcnc.stat()
        self.programme = Programme()
        self.chrono = Chrono()
        self.simules = axes_simules()

    def pin(self, nom):
        """Valeur d'une pin ou d'un signal HAL ; None s'il n'existe pas."""
        try:
            return self.hal.get_value(nom)
        except RuntimeError:
            return None

    def drive(self, joint, lettre, esclave):
        s, p = self.stat, self.pin
        bus = "lcec.0.%d." % esclave
        cia = "cia402.%d." % joint
        j = s.joint[joint]
        return {
            "axe": lettre.upper(),
            "simule": lettre in self.simules,
            "en_ligne": p(bus + "slave-online"),
            "operationnel": p(bus + "slave-oper"),
            "active": p(cia + "stat-op-enabled"),
            "defaut": p(cia + "drv-fault"),
            "avertissement": p(cia + "stat-warning"),
            "origine": bool(s.homed[joint]),
            "position": p("halui.axis.%s.pos-relative" % lettre),
            "position_machine": s.joint_actual_position[joint],
            "ecart_suivi": j["ferror_current"],
            # seul X remonte ses fins de course (LC10E.hal)
            "fin_moins": p("x-neg-lim") if lettre == "x" else None,
            "fin_plus": p("x-pos-lim") if lettre == "x" else None,
        }

    def broche(self):
        s, b = self.stat, self.stat.spindle[0]
        module = self.pin("lcec.0.8.slave-oper")      # EL1008 des retours du variateur
        return {
            "consigne": abs(b["speed"]),
            "sens": b["direction"],
            "demandee": bool(b["enabled"]),
            "correction": b["override"],
            "tourne": self.pin("vfd-run") if module else None,
            "defaut": self.pin("vfd-fault") if module else None,
            "outil": s.tool_in_spindle,
        }

    def relever(self, maintenant):
        s, lc, p = self.stat, self.lc, self.pin
        s.poll()
        actif = s.task_mode == lc.MODE_AUTO and s.interp_state != lc.INTERP_IDLE
        pause = bool(s.paused) or s.interp_state == lc.INTERP_PAUSED
        ligne = s.motion_line if actif else 0
        total, extrait = self.programme.lire(s.file, ligne)
        cours = self.chrono.suivre(actif, pause, s.file, ligne, total, maintenant)
        puissance = {lc.STATE_ON: "marche", lc.STATE_ESTOP: "arret_urgence"}.get(s.task_state, "arret")
        return {
            "v": 1,
            "mono": maintenant,
            "puissance": puissance,
            "mode": {lc.MODE_AUTO: "auto", lc.MODE_MDI: "mdi"}.get(s.task_mode, "manuel"),
            "bouge": s.current_vel > 0.001,
            "programme": {
                "fichier": s.file or None,
                "nom": os.path.basename(s.file) or None,
                "actif": actif,
                "pause": actif and pause,
                "ligne": ligne or None,
                "lignes": total,
                "extrait": extrait,
                "duree_s": round(cours["duree_s"]) if cours else None,
                "dernier": self.chrono.dernier,
            },
            "codes": {"g": codes(s.gcodes, "G"), "m": codes(s.mcodes[:9], "M"),
                      "avance": s.settings[1], "vitesse": s.settings[2]},
            "avance_mm_min": s.current_vel * 60.0,
            "correction_avance": s.feedrate,
            "correction_rapide": s.rapidrate,
            "drives": [self.drive(*a) for a in AXES],
            "broche": self.broche(),
            "bus": {"lien": p("lcec.0.link-up"), "modules": p("lcec.0.slaves-responding"),
                    "tous_op": p("lcec.0.all-op")},
            "pendant": {"en_ligne": p("pendant.online"), "mode_cnc": p("pendant.cnc"),
                        "axe": next((a.upper() for _, a, _ in AXES if p("pendant.jog-" + a)), None)},
        }


def ecrire(donnees):
    """Remplacement atomique : le serveur ne lit jamais un fichier a moitie ecrit."""
    tmp = SORTIE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(donnees, f)
    os.replace(tmp, SORTIE)


def discret():
    try:
        os.nice(19)
        libres = os.sched_getaffinity(0) - COEURS_TEMPS_REEL
        if libres:
            os.sched_setaffinity(0, libres)
    except (OSError, AttributeError) as e:
        dit("priorite inchangee (%s)" % e)


def main():
    discret()

    import hal
    import linuxcnc
    comp = hal.component("lecteur-site")   # sans pin : sert seulement a pouvoir lire HAL
    comp.ready()

    def fin(*_):
        raise SystemExit(0)
    signal.signal(signal.SIGTERM, fin)     # apres hal, qui pose les siens
    signal.signal(signal.SIGINT, fin)

    lecteur, derniere = Lecteur(linuxcnc, hal), None
    try:
        while True:
            try:
                ecrire(lecteur.relever(time.monotonic()))
                erreur = None
            except OSError as e:              # service cnc-etat pas installe : /run/cnc-etat absent
                erreur = "ecriture impossible : %s" % e
            except (linuxcnc.error, SystemError) as e:
                # LinuxCNC demarre ou s'arrete. SystemError : poll() de 2.9.4 echoue
                # parfois sans dire pourquoi ; un nouveau stat() repart proprement.
                erreur = "etat illisible : %s" % e
                try:
                    lecteur.stat = linuxcnc.stat()
                except (linuxcnc.error, SystemError):
                    pass
            if erreur and erreur != derniere:
                dit(erreur)
            derniere = erreur
            time.sleep(PERIODE)
    finally:
        try:
            os.unlink(SORTIE)                 # sinon la page montrerait un etat perime
        except OSError:
            pass
        comp.exit()


if __name__ == "__main__":
    main()
