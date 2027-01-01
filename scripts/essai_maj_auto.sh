#!/usr/bin/env bash
# Essaie maj_auto.sh sur de faux depots, dans un dossier temporaire. Sans reseau ni machine.
set -u
T="$(mktemp -d)"; R=0; ICI="$(cd "$(dirname "$0")" && pwd)"
export GIT_AUTHOR_NAME=x GIT_AUTHOR_EMAIL=x@x GIT_COMMITTER_NAME=x GIT_COMMITTER_EMAIL=x@x
export MAJ_SOURCE="$T/github" MAJ_ETAT="$T/etat" MAJ_VERROU_CNC="$T/linuxcnc.lock"
gh_() { git -C "$T/github" "$@"; }; pi() { git -C "$T/pi" "$@"; }
pousse() { echo "$2" >"$T/github/$1"; gh_ add -A; gh_ commit -qm "change $1"; }
maj() { bash "$T/pi/scripts/maj_auto.sh" "$@"; }
verifie() { if [ "$2" = "$3" ]; then echo "ok    $1"; else echo "RATE  $1 : « $2 », attendu « $3 »"; R=1; fi; }
res() { cut -c1-"$1" "$T/etat/resultat"; }

git init -q -b main "$T/github"; mkdir "$T/github/scripts"; cp "$ICI/maj_auto.sh" "$T/github/scripts/"
for f in LC10E.ini linuxcnc.var cia402.comp; do pousse $f un; done
git clone -q "$T/github" "$T/pi"

maj >/dev/null;                       verifie "rien de neuf" "$(res 9)" "a jour"
verifie "pas de ligne repetee" "$(maj)" ""
pousse LC10E.ini deux; touch "$T/linuxcnc.lock"
maj >/dev/null;                       verifie "LinuxCNC tourne : rien ne change" "$(cat "$T/pi/LC10E.ini")" un
rm "$T/linuxcnc.lock"; echo local >"$T/pi/linuxcnc.var"
maj >/dev/null;                       verifie "LinuxCNC ferme : mis a jour" "$(cat "$T/pi/LC10E.ini")" deux
verifie "modification locale gardee" "$(cat "$T/pi/linuxcnc.var")" local
pousse linuxcnc.var github; pousse LC10E.ini trois
maj >/dev/null;                       verifie "meme fichier modifie : refus" "$(res 300)" "REFUS : fichiers modifies sur ce Pi et sur GitHub : linuxcnc.var "
verifie "refus : rien d'ecrase" "$(cat "$T/pi/linuxcnc.var" "$T/pi/LC10E.ini" | tr '\n' ' ')" "local deux "
pi checkout -q linuxcnc.var; pousse cia402.comp deux
maj >/dev/null;                       verifie "cia402.comp : recompilation signalee" "$(cut -d' ' -f1-4 "$T/etat/a_faire")" "sudo halcompile --install cia402.comp"
echo "# suite" >>"$T/github/scripts/maj_auto.sh"; gh_ commit -qam script
maj >/dev/null;                       verifie "se remplace lui-meme" "$? $(tail -1 "$T/pi/scripts/maj_auto.sh")" "0 # suite"
MAJ_SOURCE="$T/absent" maj >/dev/null; verifie "pas de reseau" "$? $(res 30)" "0 GitHub injoignable"
pi checkout -qb essai; maj >/dev/null; verifie "autre branche : refus" "$(res 5)" REFUS
pi checkout -q main; pi commit -q --allow-empty -m local; pousse LC10E.ini quatre
maj >/dev/null;                       verifie "commit local : refus" "$(res 60)" "REFUS : ce Pi a des commits qui ne sont pas sur GitHub"
maj --etat >/dev/null;                verifie "--etat" "$?" 0
rm -rf "$T"; exit $R
