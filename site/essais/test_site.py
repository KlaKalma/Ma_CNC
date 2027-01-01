#!/usr/bin/env python3
"""Essais sans machine : python3 site/essais/test_site.py"""
import json
import os
import re
import sys
import time
import unittest
import urllib.error
import urllib.request
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simulateur import GCODE, SITE, Simulateur  # noqa: E402

PORT = 18791


def appel(chemin, cle="essai", methode="GET"):
    r = urllib.request.Request("http://127.0.0.1:%d%s" % (PORT, chemin), method=methode, headers={"X-Cle": cle},
                               data=b"{}" if methode == "POST" else None)
    try:
        with urllib.request.urlopen(r, timeout=5) as x:
            return x.status, json.loads(x.read())
    except urllib.error.HTTPError as e:
        return e.code, None


class Essais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = Simulateur(PORT)
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.s.fermer()

    def etat(self, nom, **stat):
        self.s.jouer(nom, **stat)
        code, d = appel("/etat")
        self.assertEqual(code, 200)
        return d

    def test_resume_de_chaque_etat(self):
        for nom, attendu in (("prete", "prete"), ("usinage", "usinage"), ("pause", "pause"), ("arret", "arret"),
                             ("defaut", "defaut"), ("simule", "prete"), ("muet", "muet"), ("ferme", "ferme")):
            with self.subTest(nom):
                self.assertEqual(self.etat(nom)["etat"], attendu)

    def test_arret_urgence_et_mouvement(self):
        self.assertEqual(self.etat("prete", task_state=1)["etat"], "arret_urgence")
        self.assertEqual(self.etat("prete", current_vel=5.0)["etat"], "mouvement")

    def test_usinage(self):
        d = self.etat("usinage")
        p = d["programme"]
        self.assertEqual((p["nom"], p["ligne"], p["lignes"]), ("support-moteur-z.ngc", 83, 171))
        self.assertEqual([x["n"] for x in p["extrait"]], list(range(80, 87)))
        self.assertEqual(p["extrait"][3]["texte"], GCODE[82])
        self.assertIn("G54", d["codes"]["g"])
        self.assertIn("G91.1", d["codes"]["g"])
        self.assertEqual(d["codes"]["m"], ["M3", "M9", "M48", "M53"])
        self.assertEqual(d["avance_mm_min"], 1800)
        self.assertTrue(d["broche"]["tourne"])

    def test_fin_de_programme_gardee(self):
        self.etat("usinage")
        p = self.etat("prete")["programme"]
        self.assertFalse(p["actif"])
        self.assertEqual(p["dernier"]["ligne"], 83)

    def test_axe_simule_jamais_donne_pour_reel(self):
        z = self.etat("simule")["drives"][2]
        self.assertTrue(z["simule"])

    def test_ferme_lit_le_bus_et_le_pendant(self):
        d = self.etat("ferme")
        self.assertEqual(d["bus"]["modules"], 14)
        self.assertTrue(all(x["en_ligne"] for x in d["drives"]))
        self.assertTrue(d["pendant"]["branche"])
        self.assertFalse(os.path.exists(self.s.d + "/run/etat.json"))

    def test_fichiers(self):
        _, d = appel("/fichiers")
        self.assertEqual([x["nom"] for x in d["fichiers"]], ["support-moteur-z.ngc", "test-servo.ngc", "essais/cercle.ngc"])
        self.assertIn("G2 X0", appel("/fichier?nom=" + quote("essais/cercle.ngc"))[1]["texte"])
        os.symlink(self.s.d + "/secret.ngc", self.s.nc + "/lien.ngc")
        for nom in ("../secret.ngc", self.s.d + "/secret.ngc", "lien.ngc", "notes.txt", "", "absent.ngc", "a\0.ngc"):
            with self.subTest(nom):
                self.assertEqual(appel("/fichier?nom=" + quote(nom))[0], 404)

    def test_acces(self):
        self.assertEqual(appel("/etat", cle="faux")[0], 403)
        self.assertEqual(appel("/etat", cle="")[0], 403)
        for m in ("POST", "PUT", "DELETE"):
            self.assertEqual(appel("/etat", methode=m)[0], 501)

    def test_aucune_commande_dans_le_code(self):
        """Lecture seule : le code (hors commentaires) ne contient rien qui agisse sur la machine."""
        interdits = re.compile(r"\.command\(|error_channel\(|set_p\(|newpin|do_POST|halcmd|\"(state|download|upload)\"")
        for nom in ("lecteur.py", "serveur.py"):
            with open(os.path.join(SITE, nom), encoding="utf-8") as f:
                code = f.read()
            code = re.sub(r'"""[\s\S]*?"""', "", code)
            self.assertIsNone(interdits.search(code), nom)
        with open(os.path.join(SITE, "site.hal"), encoding="utf-8") as f:
            lignes = [l for l in f.read().splitlines() if l and not l.startswith("#")]
        self.assertEqual(lignes, ["loadusr ./site/lecteur.py"])


if __name__ == "__main__":
    unittest.main()
