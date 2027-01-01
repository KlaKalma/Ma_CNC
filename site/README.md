# État de la CN sur le site (page `/cnc/` de la console)

Montre à distance ce qui est allumé, les drives, le pendant, le programme en cours et
les G-codes. **Lecture seule** : aucun code d'ici ne sait commander la machine.

```
LinuxCNC ── lecteur.py ──► /run/cnc-etat/etat.json ── serveur.py (8791) ──► Pi du site (service cnc) ──► page
```

| Fichier | Rôle |
|---|---|
| `site.hal` | Lance `lecteur.py`, en dernier `POSTGUI_HALFILE` des deux INI |
| `lecteur.py` | Relève `linuxcnc.stat()` et des pins HAL une fois par seconde |
| `serveur.py` | Service `cnc-etat` : tourne aussi LinuxCNC fermé, donne l'état et les G-codes |
| `installer.sh` | Installe le service, crée la clé, affiche la ligne à copier sur le Pi du site |
| `essais/` | Fausse CN et tests, sans machine |

La page et le service du site sont dans le dépôt `serveur-klak`, `Outils/pi_web/cnc/`.

## Installer

1. Pi de la CN sur le réseau de la maison , par une autre liaison que le port
   EtherCAT. Réserver son adresse dans le routeur.
2. LinuxCNC fermé : `git pull`, puis `sudo SITE="adresses du Pi du site" bash site/installer.sh`
   (elles sont dans `serveur-klak`, `Docs/README.md` ; retenues pour les fois suivantes).
3. Copier la ligne affichée dans `/etc/cnc/cnc.json` sur le Pi du site, puis
   `sudo systemctl restart cnc`.
4. Lancer LinuxCNC et faire les vérifications du bloc « À VALIDER » de `JOURNAL.md`.

Retirer : enlever la ligne `POSTGUI_HALFILE = site/site.hal` des INI, puis
`sudo systemctl disable --now cnc-etat`.

## Ce qu'il faut savoir

- **L'arrêt d'urgence n'est pas lisible** : `LC10E.hal` force `iocontrol.0.emc-enable-in` à 1.
  La page le dit ; ne jamais afficher « OK » tant qu'il n'est pas câblé sur une entrée.
  En simulation, F1 dans Axis s'affiche « à l'arrêt » et non « arrêt d'urgence » avec ce forçage.
- **Axe simulé** : `axes_absents.py` simule un axe sans moteur, et sa position bouge quand
  même. Le lecteur relit `/tmp/axes_absents.hal` et la page affiche « Simulé ».
- **Pas de `linuxcnc.error_channel()`** : c'est une file, un message lu ici disparaîtrait d'Axis.
- **Fin de programme** : une fin normale et un arrêt à la main se ressemblent ; la page donne
  la dernière ligne atteinte.
- **Codes actifs** : LinuxCNC lit le programme en avance. Pendant un usinage, ils peuvent être
  ceux de lignes pas encore exécutées (constaté : M5 affiché, broche en marche).
- **Une page sans nouvelles ne ment pas** : un relevé de plus de 5 s est ignoré (« État inconnu »).
- Si la topologie EtherCAT change, adapter `AXES` et `lcec.0.8` dans `lecteur.py`, `DRIVES` et
  `MODULES` dans `serveur.py`.

## Essayer sans machine

```
python3 site/essais/test_site.py
python3 site/essais/simulateur.py usinage    # ferme arret prete usinage pause defaut simule muet
```
