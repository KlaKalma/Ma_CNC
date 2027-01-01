# Procédure — Mise à jour automatique du dépôt sur le Pi de la CN

Le Pi récupère `main` depuis GitHub 1 min après son démarrage, puis toutes les 5 min,
**seulement quand LinuxCNC est fermé**. Un push sur `main` est donc ce que la machine
utilisera à son prochain lancement.

## Installer (une fois)
1. LinuxCNC fermé, dans le dossier du dépôt : `git status`, puis `git pull`. Si git refuse,
   régler d'abord les fichiers modifiés sur le Pi.
2. `sudo bash scripts/maj_auto.sh --installer` : doit finir par `active` et `Resultat : a jour`.

## Vérifier
`bash scripts/maj_auto.sh --etat` : version, dernier résultat, mises à jour, reste à faire.

## Ce qu'il ne fait pas
- **Recompiler** : si `cia402.comp` change, `--etat` l'indique. Lancer
  `sudo halcompile --install cia402.comp` avant LinuxCNC.
- **Flasher** le pendant.
- **Écraser** une modification faite sur le Pi (gains PID, `linuxcnc.var`…). Si le même
  fichier a changé des deux côtés, rien n'est mis à jour et `--etat` affiche `REFUS`.

## Si ça ne marche pas
- `LinuxCNC tourne` alors qu'il est fermé : `/tmp/linuxcnc.lock` est resté après un
  plantage. Relancer puis fermer LinuxCNC, ou redémarrer le Pi.
- `REFUS : fichiers modifies…` : `git diff FICHIER`, puis commiter et pousser la version du
  Pi, ou l'abandonner.
- Revenir à la version d'avant : `sudo systemctl stop cnc-maj.timer` (sinon elle revient),
  puis `git checkout VERSION` avec une version lue dans `--etat`.
- Tout retirer : `sudo bash scripts/maj_auto.sh --retirer`.
