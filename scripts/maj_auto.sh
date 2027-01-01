#!/usr/bin/env bash
# Met a jour ce depot tout seul depuis GitHub (branche main), sur le Pi de la CN.
#     sudo bash scripts/maj_auto.sh --installer   installe le minuteur (1 min apres le demarrage, puis toutes les 5 min)
#     bash scripts/maj_auto.sh --etat             version, dernier resultat, ce qui reste a faire
#     bash scripts/maj_auto.sh                    une mise a jour tout de suite
#     sudo bash scripts/maj_auto.sh --retirer     retire le minuteur
# - Rien ne change pendant que LinuxCNC (ou halrun) tourne.
# - Avance rapide seulement : une modification locale n'est jamais ecrasee. Si elle touche
#   le meme fichier que GitHub, la mise a jour est refusee en entier, et --etat le dit.
# - Ne recompile rien et ne flashe rien.
set -uo pipefail
ICI="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
SOURCE="${MAJ_SOURCE:-https://github.com/KlaKalma/Ma_CNC.git}"     # depot public : aucune cle
VERROU_CNC="${MAJ_VERROU_CNC:-/tmp/linuxcnc.lock}"
export GIT_TERMINAL_PROMPT=0 LC_ALL=C
g() { git -C "$ICI" "$@"; }

cnc_en_marche() {
  [ -e "$VERROU_CNC" ] || pgrep -x 'linuxcncsvr|milltask|rtapi_app|halrun' >/dev/null
}

# N'ecrit que si le resultat change : pas une ligne toutes les 5 minutes.
dire() {
  [ "$1" = "$(cat "$ETAT/resultat" 2>/dev/null)" ] && return
  echo "$1"; echo "$1" >"$ETAT/resultat"
}

a_faire() {
  echo "A FAIRE : $1"
  grep -qxF -- "$1" "$ETAT/a_faire" 2>/dev/null || echo "$1" >>"$ETAT/a_faire"
}

maj() {
  exec 9>"$ETAT/verrou"; flock -n 9 || return 0
  cnc_en_marche && { dire "LinuxCNC tourne (ou $VERROU_CNC existe) : mise a jour reportee"; return 0; }
  [ "$(g symbolic-ref --short -q HEAD)" = main ] || { dire "REFUS : le depot n'est pas sur la branche main"; return 1; }
  timeout 120 git -C "$ICI" fetch -q "$SOURCE" +main:refs/remotes/origin/main 2>"$ETAT/erreur" \
    || { dire "GitHub injoignable"; return 0; }
  local avant apres change
  avant="$(g rev-parse HEAD)"; apres="$(g rev-parse origin/main)"
  g merge-base --is-ancestor "$apres" "$avant" && { dire "a jour"; return 0; }
  g merge-base --is-ancestor "$avant" "$apres" \
    || { dire "REFUS : ce Pi a des commits qui ne sont pas sur GitHub"; return 1; }
  # le telechargement a pu durer : LinuxCNC a pu demarrer entre-temps
  cnc_en_marche && { dire "LinuxCNC tourne (ou $VERROU_CNC existe) : mise a jour reportee"; return 0; }
  g merge -q --ff-only "$apres" >"$ETAT/erreur" 2>&1 \
    || { dire "REFUS : fichiers modifies sur ce Pi et sur GitHub : $(sed -n 's/^\t//p' "$ETAT/erreur" | tr '\n' ' ')"; return 1; }
  echo "$(date '+%F %T')  $(g rev-parse --short "$avant") -> $(g rev-parse --short "$apres")" | tee -a "$ETAT/historique"
  g log --format='  %s' "$avant..$apres" | tee -a "$ETAT/historique"
  change="$(g diff --name-only "$avant" "$apres")"
  grep -qx 'cia402.comp' <<<"$change" && a_faire "sudo halcompile --install cia402.comp   (avant de lancer LinuxCNC)"
  grep -qE '^site/(serveur\.py|installer\.sh)$' <<<"$change" && a_faire "sudo bash site/installer.sh"
  grep -qx 'scripts/maj_auto.sh' <<<"$change" && a_faire "sudo bash scripts/maj_auto.sh --installer"
  dire "a jour"
}

etat() {
  echo "Version  : $(g log -1 --format='%h du %cd, %s' --date=format:'%d.%m.%Y %H:%M')"
  echo "Resultat : $(cat "$ETAT/resultat" 2>/dev/null || echo 'jamais lance')"
  echo "Modifies sur ce Pi : $(g status --porcelain -uno | cut -c4- | tr '\n' ' ')"
  [ -s "$ETAT/a_faire" ] && { echo "A faire (puis : rm $ETAT/a_faire) :"; sed 's/^/  /' "$ETAT/a_faire"; }
  [ -s "$ETAT/historique" ] && { echo "Dernieres mises a jour :"; tail -12 "$ETAT/historique"; }
  return 0
}

installer() {
  [ "$(id -u)" = 0 ] || { echo "A lancer avec sudo"; exit 1; }
  local compte; compte="$(stat -c %U "$ICI/LC10E.ini")"
  [ "$compte" != root ] || { echo "Le depot appartient a root"; exit 1; }
  cat >/etc/systemd/system/cnc-maj.service <<FIN
[Unit]
Description=Mise a jour du depot Ma_CNC depuis GitHub (LinuxCNC ferme seulement)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
User=$compte
ExecStart=/usr/bin/env bash "$ICI/scripts/maj_auto.sh"
# ne gene pas LinuxCNC : priorite basse, jamais sur les coeurs 2 et 3 (isolcpus)
Nice=19
CPUAffinity=0 1
NoNewPrivileges=yes
FIN
  cat >/etc/systemd/system/cnc-maj.timer <<FIN
[Unit]
Description=Mise a jour du depot Ma_CNC toutes les 5 minutes

[Timer]
OnBootSec=1min
OnUnitInactiveSec=5min

[Install]
WantedBy=timers.target
FIN
  systemctl daemon-reload && systemctl enable --now cnc-maj.timer && systemctl start cnc-maj.service
  systemctl is-active cnc-maj.timer
  sudo -u "$compte" bash "$ICI/scripts/maj_auto.sh" --etat
}

retirer() {
  [ "$(id -u)" = 0 ] || { echo "A lancer avec sudo"; exit 1; }
  systemctl disable --now cnc-maj.timer
  rm -f /etc/systemd/system/cnc-maj.service /etc/systemd/system/cnc-maj.timer
  systemctl daemon-reload
}

principal() {
  case "${1:-}" in --installer) installer; return;; --retirer) retirer; return;; esac
  ETAT="${MAJ_ETAT:-$HOME/.local/state/cnc-maj}"; mkdir -p "$ETAT"
  case "${1:-}" in "") maj;; --etat) etat;; *) sed -n '2,7p' "$0"; return 2;; esac
}
principal "$@"; exit $?      # une seule ligne : git peut remplacer ce fichier pendant qu'il tourne
