#!/usr/bin/env python3
"""
ethercat_op.py — Garantit que tous les esclaves EtherCAT arrivent en OP au démarrage

POURQUOI (2026-12-21, cf. installation/installation-ethercat.md section 11.5)
  Le maître IgH 1.6.8 a une course entre deux threads :
    - le thread servo de LinuxCNC (lcec.write-all -> ecrt_master_send) marque le
      datagramme du maître comme « injecté » AVANT de l'envoyer ;
    - le thread noyau EtherCAT-OP (machines d'état : SDO, changements d'état) tourne
      par défaut sur n'importe quel coeur. S'il passe dans cette fenêtre, il trouve
      son datagramme encore « queued » et déclare l'échange raté.
  Résultat : « Failed to receive ... datagram: Datagram queued », SDO de mapping PDO
  déclarés ratés puis réponse tardive rejetée, et un variateur différent à chaque fois
  reste en PREOP E (le maître ne réessaie pas). Le maître réécrit TOUJOURS le mapping
  PDO des LC10E à chaque démarrage (SII « Enable PDO Configuration: yes »), d'où ~20
  échanges exposés par variateur.

CE QUE ÇA FAIT
  1. Épingle EtherCAT-OP sur le coeur du thread servo (FIFO 98). Le servo ne pouvant
     pas être interrompu par un thread moins prioritaire du même coeur, la fenêtre
     disparaît. Mesuré : 2/4 cycles PREOP->OP en erreur avant, 0/8 après.
  2. Surveille que chaque esclave déclaré dans ethercat-conf.xml atteint OP. Un esclave
     bloqué (PREOP E, ou pas en OP 8 s après les autres) reçoit une nouvelle demande OP
     (3 essais max) : le maître refait alors toute sa configuration.
  Sans danger : tant qu'un LC10E n'est pas en OP, LC10E.hal met son joint en
  amp-fault (lut5 sur lcec.0.N.slave-oper), la machine ne peut pas être mise en marche.

Usage (LC10E.hal, juste après loadrt lcec, SANS -w : tourne en tâche de fond) :
    loadusr ./scripts/ethercat_op.py
Messages : sortie d'erreur de LinuxCNC (terminal / ~/linuxcnc_print.txt).
"""

import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

CONF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ethercat-conf.xml")
CPU_DEFAUT = 3          # coeur du servo si on ne le trouve pas (isolcpus=2,3)
DUREE_MAX = 60.0        # s : abandon de la surveillance
DEMARRAGE_MAX = 30.0    # s : attente du premier OP (halcmd start arrive après tous les HALFILE)
DELAI_RETARD = 8.0      # s après le premier OP : un esclave pas encore en OP est bloqué
ESSAIS_MAX = 3


def log(msg):
    print("ethercat_op: " + msg, file=sys.stderr, flush=True)


def esclaves_conf():
    """Positions des esclaves déclarés dans ethercat-conf.xml."""
    try:
        return sorted(int(s.get("idx")) for s in ET.parse(CONF).getroot().iter("slave"))
    except (OSError, ET.ParseError, TypeError, ValueError) as e:
        log("lecture de %s impossible (%s)" % (CONF, e))
        return []


def pid_op():
    r = subprocess.run(["pgrep", "-x", "EtherCAT-OP"], capture_output=True, text=True)
    pids = r.stdout.split()
    return int(pids[0]) if pids else None


def cpu_servo():
    """Coeur du thread temps réel le plus prioritaire de rtapi_app (le servo)."""
    meilleur = None
    r = subprocess.run(["pgrep", "-x", "rtapi_app"], capture_output=True, text=True)
    for pid in r.stdout.split():
        try:
            taches = os.listdir("/proc/%s/task" % pid)
        except OSError:
            continue
        for tid in taches:
            try:
                with open("/proc/%s/task/%s/stat" % (pid, tid)) as f:
                    champs = f.read().rsplit(")", 1)[1].split()
                prio, cpu = int(champs[37]), int(champs[36])   # rt_priority, processor
            except (OSError, IndexError, ValueError):
                continue
            if prio > 0 and (meilleur is None or prio > meilleur[0]):
                meilleur = (prio, cpu)
    return meilleur[1] if meilleur else CPU_DEFAUT


def epingler():
    pid = pid_op()
    if pid is None:
        log("thread EtherCAT-OP introuvable : pas d'epinglage")
        return
    cpu = cpu_servo()
    r = subprocess.run(["sudo", "-n", "taskset", "-pc", str(cpu), str(pid)],
                       capture_output=True, text=True)
    if r.returncode == 0:
        log("EtherCAT-OP (pid %d) epingle sur CPU%d (coeur du servo)" % (pid, cpu))
    else:
        log("epinglage EtherCAT-OP impossible : %s" % (r.stderr.strip() or r.returncode))


def etats():
    """{position: (etat, erreur)} d'apres `ethercat slaves`."""
    r = subprocess.run(["ethercat", "slaves"], capture_output=True, text=True, timeout=5)
    res = {}
    for ligne in r.stdout.splitlines():
        c = ligne.split()
        if len(c) >= 4 and c[0].isdigit():
            res[int(c[0])] = (c[2], c[3] == "E")
    return res


def surveiller(liste):
    t0 = time.monotonic()
    premier_op = None
    essais = {p: 0 for p in liste}
    derniere_demande = {}
    while time.monotonic() - t0 < DUREE_MAX:
        time.sleep(1.0)
        if pid_op() is None:
            log("LinuxCNC arrete pendant la surveillance")
            return
        try:
            e = etats()
        except (OSError, subprocess.TimeoutExpired):
            continue
        pas_op = [p for p in liste if e.get(p, ("?", False))[0] != "OP"]
        if not pas_op:
            msg = "tous les esclaves en OP (%s)" % " ".join(map(str, liste))
            relances = {p: n for p, n in essais.items() if n}
            if relances:
                msg += ", apres relance de %s" % ", ".join(
                    "%d (x%d)" % (p, n) for p, n in sorted(relances.items()))
            log(msg)
            return
        if premier_op is None:
            if any(e.get(p, ("?",))[0] == "OP" for p in liste):
                premier_op = time.monotonic()
            elif time.monotonic() - t0 > DEMARRAGE_MAX:
                log("aucun esclave en OP apres %.0f s : abandon" % DEMARRAGE_MAX)
                return
            continue
        maintenant = time.monotonic()
        for p in pas_op:
            etat, err = e.get(p, ("absent", False))
            bloque = err or maintenant - premier_op > DELAI_RETARD
            if not bloque or maintenant - derniere_demande.get(p, 0) < 4.0:
                continue
            if essais[p] >= ESSAIS_MAX:
                continue
            essais[p] += 1
            derniere_demande[p] = maintenant
            log("esclave %d bloque en %s%s : nouvelle demande OP (essai %d/%d)"
                % (p, etat, " E" if err else "", essais[p], ESSAIS_MAX))
            subprocess.run(["ethercat", "state", "-p", str(p), "OP"],
                           capture_output=True, timeout=5)
        if all(essais[p] >= ESSAIS_MAX for p in pas_op) and \
                maintenant - max(derniere_demande.get(p, 0) for p in pas_op) > 6.0:
            break
    e = etats()
    log("ECHEC : esclave(s) %s pas en OP -> joints en amp-fault, machine non activable. "
        "Machine arretee : ethercat state -p N OP"
        % " ".join("%d(%s)" % (p, e.get(p, ("absent",))[0])
                   for p in liste if e.get(p, ("?",))[0] != "OP"))


def main():
    liste = esclaves_conf()
    epingler()
    if liste:
        surveiller(liste)


if __name__ == "__main__":
    main()
