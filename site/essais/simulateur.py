#!/usr/bin/env python3
"""
simulateur.py -- fausse CN, pour essayer la page sans la machine

Lance les VRAIS lecteur.py et serveur.py avec de faux modules hal et linuxcnc.
    python3 site/essais/simulateur.py usinage     (cle « essai », port 8791)
Scenarios : ferme, arret, prete, usinage, pause, defaut, simule, muet
"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import time

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ICI)
GCODE = ["%", "(Support moteur Z, ebauche poche)", "G21 G90 G17 G40 G49 G64 P0.01", "G54", "T3 M6", "S12000 M3", "G0 X0 Y0 Z5"]
for passe in range(1, 21):
    GCODE += ["(passe %d)" % passe, "G1 Z-%.2f F300" % (passe * 0.5), "G1 X80 F1800", "G2 X90 Y10 I0 J10", "G1 Y50",
              "G3 X80 Y60 I-10 J0", "G1 X0", "G1 Y0"]
GCODE += ["G0 Z50", "M5", "M2", "%"]


def scenario(nom, dossier):
    """(contenu pour les faux modules, pendant branche, processus LinuxCNC present)"""
    pins = {"lcec.0.link-up": True, "lcec.0.slaves-responding": 14, "lcec.0.all-op": True,
            "lcec.0.8.slave-oper": True, "vfd-run": False, "vfd-fault": False, "x-neg-lim": False, "x-pos-lim": False,
            "pendant.online": True, "pendant.cnc": True, "pendant.jog-x": True, "pendant.jog-y": False, "pendant.jog-z": False}
    pos = {"x": 42.318, "y": 10.0, "z": -3.5}
    for j, (a, n) in enumerate((("x", 11), ("y", 12), ("z", 13))):
        pins.update({"lcec.0.%d.slave-online" % n: True, "lcec.0.%d.slave-oper" % n: True,
                     "cia402.%d.stat-op-enabled" % j: True, "cia402.%d.drv-fault" % j: False,
                     "cia402.%d.stat-warning" % j: False, "halui.axis.%s.pos-relative" % a: pos[a]})
    stat = {"task_state": 4, "task_mode": 1, "interp_state": 1, "paused": False, "motion_line": 0, "current_vel": 0.0,
            "file": os.path.join(dossier, "support-moteur-z.ngc"), "homed": [1, 1, 1] + [0] * 13,
            "gcodes": [0, 10, -1, 170, 400, 210, 900, 940, 540, 490, 990, 640, -1, 970, 911, 80, -1],
            "mcodes": [0, -1, 5, -1, 9, -1, 48, -1, 53, 0], "settings": [0.0, 0.0, 0.0, 0.01, 0.0],
            "feedrate": 1.0, "rapidrate": 1.0, "joint_actual_position": [142.318, 110.0, 96.5] + [0.0] * 13,
            "joint": [{"ferror_current": e} for e in (0.004, -0.007, 0.001)],
            "spindle": [{"speed": 0.0, "direction": 0, "enabled": 0, "override": 1.0}], "tool_in_spindle": 3}
    if nom in ("usinage", "pause"):
        stat.update(task_mode=2, interp_state=4, motion_line=83, current_vel=30.0, settings=[0.0, 1800.0, 12000.0, 0.01, 0.0])
        stat["mcodes"][2] = 3
        stat["spindle"] = [{"speed": 12000.0, "direction": 1, "enabled": 1, "override": 1.0}]
        pins.update({"vfd-run": True, "pendant.cnc": False, "pendant.jog-x": False})
    if nom == "pause":
        stat.update(paused=True, current_vel=0.0)
    if nom == "arret":
        stat["task_state"] = 2
        for j in range(3):
            pins["cia402.%d.stat-op-enabled" % j] = False
    if nom == "defaut":                       # Y decroche du bus, la machine s'est coupee
        stat["task_state"] = 2
        for j in range(3):
            pins["cia402.%d.stat-op-enabled" % j] = False
        pins.update({"lcec.0.12.slave-online": False, "lcec.0.12.slave-oper": False, "lcec.0.slaves-responding": 12,
                     "lcec.0.all-op": False, "pendant.online": False, "pendant.cnc": False, "pendant.jog-x": False,
                     "lcec.0.13.slave-online": False, "lcec.0.13.slave-oper": False})
    if nom == "simule":                       # moteur Z debranche : defaut permanent, mais l'axe est simule
        pins.update({"cia402.2.drv-fault": True, "cia402.2.stat-op-enabled": False})
    return {"stat": stat, "pins": pins}, nom != "defaut", nom != "ferme"


class Simulateur:
    def __init__(self, port=8791, cle="essai"):
        self.d = tempfile.mkdtemp(prefix="cnc-essai-")
        d = self.d
        self.nc = os.path.join(d, "nc_files")
        for x in ("run", "proc/1", "nc_files/essais", "bin"):
            os.makedirs(os.path.join(d, x))
        self._texte("cle", cle + "\n")
        self._texte("nc_files/support-moteur-z.ngc", "\n".join(GCODE) + "\n")
        self._texte("nc_files/test-servo.ngc", "G21 G90\nG1 X10 F500\nM2\n")
        self._texte("nc_files/essais/cercle.ngc", "G2 X0 Y0 I5 J0 F600\nM2\n")
        self._texte("nc_files/notes.txt", "pas un G-code\n")
        self._texte("secret.ngc", "hors du dossier\n")
        for i, nom in enumerate(("support-moteur-z.ngc", "test-servo.ngc", "essais/cercle.ngc")):
            t = time.time() - 86400 * 3 * i - 5400
            os.utime(os.path.join(self.nc, nom), (t, t))
        faux = self._texte("bin/ethercat", "#!/bin/sh\n" + "".join(
            "echo '%d  0:%d  PREOP  +  module'\n" % (i, i) for i in range(14)))
        os.chmod(faux, 0o755)
        self.env = dict(os.environ, CNC_PORT=str(port), CNC_ETAT_DIR=d + "/run", CNC_GCODES=self.nc, CNC_PROC=d + "/proc",
                        CNC_PENDANT=d + "/pendant", CNC_ETHERCAT=faux, CNC_ABSENTS=d + "/absents.hal", CNC_PERIODE="0.2",
                        CNC_SCENARIO=d + "/scenario.json", CREDENTIALS_DIRECTORY=d,
                        PYTHONPATH=os.path.join(ICI, "faux"), PYTHONDONTWRITEBYTECODE="1")
        self.lecteur = None
        self.serveur = subprocess.Popen([sys.executable, os.path.join(SITE, "serveur.py")], env=self.env)

    def _texte(self, nom, texte):
        chemin = os.path.join(self.d, nom)
        with open(chemin + ".tmp", "w", encoding="utf-8") as f:
            f.write(texte)
        os.replace(chemin + ".tmp", chemin)
        return chemin

    def jouer(self, nom, **stat):
        donnees, branche, ouvert = scenario(nom, self.nc)
        donnees["stat"].update(copy.deepcopy(stat))
        self._texte("scenario.json", json.dumps(donnees))
        self._texte("absents.hal", "# Z : moteur absent (defaut 0x7305) -> joint 2 simule\n" if nom == "simule" else "# rien\n")
        self._texte("proc/1/comm", "milltask\n" if ouvert else "bash\n")
        if branche:
            self._texte("pendant", "")
        elif os.path.exists(self.d + "/pendant"):
            os.unlink(self.d + "/pendant")
        if nom in ("ferme", "muet", "simule"):     # simule : les axes absents ne sont lus qu'au lancement
            self.arreter_lecteur()
        if nom not in ("ferme", "muet") and self.lecteur is None:
            self.lecteur = subprocess.Popen([sys.executable, os.path.join(SITE, "lecteur.py")], env=self.env)
        time.sleep(0.8)

    def arreter_lecteur(self):
        if self.lecteur:
            self.lecteur.terminate()
            self.lecteur.wait(5)
            self.lecteur = None

    def fermer(self):
        self.arreter_lecteur()
        self.serveur.terminate()
        self.serveur.wait(5)


if __name__ == "__main__":
    s = Simulateur()
    try:
        s.jouer(sys.argv[1] if len(sys.argv) > 1 else "usinage")
        print("fausse CN prete sur le port 8791, cle « essai » ; Ctrl+C pour arreter", flush=True)
        s.serveur.wait()
    except KeyboardInterrupt:
        pass
    finally:
        s.fermer()
