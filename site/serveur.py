#!/usr/bin/env python3
"""
serveur.py -- donne l'etat de la CN au Pi du site (service systemd « cnc-etat »)

Tourne en permanence, meme quand LinuxCNC est ferme. N'accepte que des lectures :
    GET /etat                 etat complet, en JSON
    GET /fichiers             G-codes du dossier nc_files
    GET /fichier?nom=a/b.ngc  debut du contenu d'un G-code
Aucune autre methode n'existe : rien ne peut etre commande par ici.

Acces : adresses de CNC_AUTORISES seulement, avec l'en-tete X-Cle.
Installation : sudo bash site/installer.sh
"""
import hmac
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

PORT = int(os.environ.get("CNC_PORT", "8791"))
ETAT = os.path.join(os.environ.get("CNC_ETAT_DIR", "/run/cnc-etat"), "etat.json")
GCODES = os.path.realpath(os.environ.get("CNC_GCODES", "/home/cnc/linuxcnc/nc_files"))
AUTORISES = set(os.environ.get("CNC_AUTORISES", "127.0.0.1").split())
CLE = os.path.join(os.environ.get("CREDENTIALS_DIRECTORY", "/etc/cnc-etat"), "cle")
PENDANT = os.environ.get("CNC_PENDANT", "/dev/pendant")
PROC = os.environ.get("CNC_PROC", "/proc")
ETHERCAT = os.environ.get("CNC_ETHERCAT", "ethercat")

PERIME_S = 5.0                   # au-dela, l'etat n'est plus cru
PROCESSUS = {"rtapi_app", "milltask"}
EXTENSIONS = (".ngc", ".nc", ".tap", ".gcode", ".cnc")
FICHIERS_MAX = 500
CONTENU_MAX = 256 * 1024
MODULES = 14                     # cf. CLAUDE.md, topologie EtherCAT
DRIVES = {"X": 11, "Y": 12, "Z": 13}


def cle():
    try:
        with open(CLE, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def linuxcnc_ouvert():
    for pid in os.listdir(PROC):
        if pid.isdigit():
            try:
                with open(os.path.join(PROC, pid, "comm")) as f:
                    if f.read().strip() in PROCESSUS:
                        return True
            except OSError:
                pass
    return False


def lire_releve():
    """Releve de lecteur.py, ou None s'il est absent ou trop vieux.
    Horloge monotone : le Pi n'a pas d'heure sauvegardee, elle saute au demarrage."""
    try:
        with open(ETAT, encoding="utf-8") as f:
            d = json.load(f)
        return d if 0 <= time.monotonic() - d["mono"] <= PERIME_S else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def analyser_slaves(texte):
    """`ethercat slaves` -> {position: etat}"""
    res = {}
    for ligne in texte.splitlines():
        c = ligne.split()
        if len(c) >= 4 and c[0].isdigit():
            res[int(c[0])] = c[2]
    return res


class Bus:
    """`ethercat slaves`, seulement LinuxCNC ferme (sinon lcec donne deja tout)."""

    def __init__(self):
        self.verrou = threading.Lock()
        self.a = None
        self.valeur = None

    def lire(self):
        with self.verrou:
            if self.a is None or time.monotonic() - self.a > 5.0:
                try:
                    r = subprocess.run([ETHERCAT, "slaves"], capture_output=True, text=True, timeout=4)
                    self.valeur = analyser_slaves(r.stdout) if r.returncode == 0 else None
                except (OSError, subprocess.TimeoutExpired):
                    self.valeur = None
                self.a = time.monotonic()
            return self.valeur


BUS = Bus()


def resumer(d):
    """Un seul mot pour toute la machine, du plus grave au plus calme."""
    reels = [x for x in d["drives"] if not x["simule"]]
    if any(x["defaut"] or x["operationnel"] is False or x["en_ligne"] is False for x in reels) \
            or d["broche"]["defaut"]:
        return "defaut"
    if d["puissance"] != "marche":
        return d["puissance"]
    if d["programme"]["pause"]:
        return "pause"
    if d["programme"]["actif"]:
        return "usinage"
    return "mouvement" if d["bouge"] else "prete"


def etat():
    branche = os.path.exists(PENDANT)
    d = lire_releve()
    if d:
        d.pop("mono")
        d["etat"] = resumer(d)
        d["linuxcnc"] = True
        d["pendant"]["branche"] = branche
        d["bus"]["attendus"] = MODULES
        return d
    ouvert = linuxcnc_ouvert()
    res = {"v": 1, "etat": "muet" if ouvert else "ferme", "linuxcnc": ouvert,
           "pendant": {"branche": branche, "en_ligne": None},
           "bus": {"lien": None, "modules": None, "tous_op": None, "attendus": MODULES}, "drives": []}
    if not ouvert:
        esclaves = BUS.lire()
        if esclaves is not None:
            res["bus"]["modules"] = len(esclaves)
        res["drives"] = [{"axe": a, "en_ligne": None if esclaves is None else n in esclaves}
                         for a, n in DRIVES.items()]
    return res


def lister():
    res = []
    for racine, dossiers, noms in os.walk(GCODES):
        rel = os.path.relpath(racine, GCODES)
        if rel != "." and rel.count(os.sep) >= 2:
            dossiers[:] = []
        dossiers[:] = [d for d in dossiers if not d.startswith(".")]
        for nom in noms:
            if nom.startswith(".") or not nom.lower().endswith(EXTENSIONS):
                continue
            chemin = os.path.join(racine, nom)
            if os.path.islink(chemin):
                continue
            try:
                s = os.stat(chemin)
            except OSError:
                continue
            res.append({"nom": os.path.normpath(os.path.join(rel, nom)), "taille": s.st_size, "date": int(s.st_mtime)})
    res.sort(key=lambda x: (-x["date"], x["nom"]))
    return {"fichiers": res[:FICHIERS_MAX], "total": len(res)}


def contenu(nom):
    """Debut d'un G-code ; None si ce n'est pas un G-code du dossier."""
    if not nom or "\0" in nom or not nom.lower().endswith(EXTENSIONS):
        return None
    chemin = os.path.realpath(os.path.join(GCODES, nom))
    if os.path.commonpath([chemin, GCODES]) != GCODES or not chemin.lower().endswith(EXTENSIONS) \
            or not os.path.isfile(chemin):
        return None
    try:
        with open(chemin, "rb") as f:
            brut = f.read(CONTENU_MAX + 1)
    except OSError:
        return None
    return {"nom": nom, "texte": brut[:CONTENU_MAX].decode("utf-8", "replace"), "tronque": len(brut) > CONTENU_MAX}


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "cnc-etat"
    sys_version = ""
    timeout = 10

    def _json(self, code, donnees):
        corps = json.dumps(donnees, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def do_GET(self):
        attendue = cle()
        donnee = self.headers.get("X-Cle") or ""
        if self.client_address[0] not in AUTORISES or not attendue \
                or not hmac.compare_digest(donnee.encode(), attendue.encode()):
            return self._json(403, {"erreur": "acces refuse"})
        url = urlsplit(self.path)
        if url.path == "/etat":
            return self._json(200, etat())
        if url.path == "/fichiers":
            return self._json(200, lister())
        if url.path == "/fichier":
            c = contenu((parse_qs(url.query).get("nom") or [""])[0])
            return self._json(200, c) if c else self._json(404, {"erreur": "fichier introuvable"})
        self._json(404, {"erreur": "introuvable"})

    def log_message(self, *a):
        pass                     # interroge toutes les 2 s


def main():
    print("cnc-etat: port %d, G-codes %s%s" % (PORT, GCODES, "" if cle() else " -- ATTENTION : cle absente"),
          file=sys.stderr, flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Gestionnaire).serve_forever()


if __name__ == "__main__":
    main()
