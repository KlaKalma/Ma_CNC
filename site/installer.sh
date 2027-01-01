#!/usr/bin/env bash
# Installe le service « cnc-etat » sur le Pi de la CN. A lancer LinuxCNC ferme :
#     sudo SITE="ADRESSES_DU_PI_DU_SITE" bash site/installer.sh
# SITE : seules adresses autorisees a lire (separees par une espace), retenues pour la suite.
# Elles ne sont pas ecrites ici : ce depot est public.
# Peut etre relance sans risque (mise a jour) : la cle existante est gardee.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "A lancer avec sudo"; exit 1; }
ICI="$(cd "$(dirname "$0")" && pwd)"
COMPTE="$(stat -c %U "$ICI/serveur.py")"          # le compte qui lance LinuxCNC
[ "$COMPTE" != root ] || { echo "Le depot appartient a root : impossible de savoir quel compte lance LinuxCNC"; exit 1; }
GCODES="$(sed -n 's/^PROGRAM_PREFIX *= *//p' "$ICI/../LC10E.ini" | head -1)"
SITE="${SITE:-$(cat /etc/cnc-etat/site 2>/dev/null || true)}"
[[ "$SITE" =~ ^[0-9.]+(\ [0-9.]+)*$ ]] || { echo "Donner les adresses du Pi du site : sudo SITE=\"...\" bash site/installer.sh"; exit 1; }
PORT=8791
ETHERCAT="$(command -v ethercat || echo /usr/local/etherlab/bin/ethercat)"

chmod 755 "$ICI/lecteur.py"
install -d -m 755 /opt/cnc-etat
install -m 644 "$ICI/serveur.py" /opt/cnc-etat/
install -d -m 700 /etc/cnc-etat
echo "$SITE" >/etc/cnc-etat/site
[ -s /etc/cnc-etat/cle ] || (umask 077; head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n' >/etc/cnc-etat/cle)

cat >/etc/systemd/system/cnc-etat.service <<FIN
[Unit]
Description=Etat de la CN pour le site (lecture seule)
After=network.target

[Service]
ExecStart=/usr/bin/python3 /opt/cnc-etat/serveur.py
User=$COMPTE
Environment=PYTHONUNBUFFERED=1 CNC_PORT=$PORT CNC_ETHERCAT=$ETHERCAT
Environment="CNC_GCODES=$GCODES"
Environment="CNC_AUTORISES=127.0.0.1 $SITE"
LoadCredential=cle:/etc/cnc-etat/cle
# lecteur.py (lance par LinuxCNC) ecrit dans /run/cnc-etat : le dossier survit aux relances du service
RuntimeDirectory=cnc-etat
RuntimeDirectoryPreserve=yes
Restart=always
RestartSec=5
# ne gene pas LinuxCNC : priorite basse, jamais sur les coeurs 2 et 3 (isolcpus)
Nice=19
CPUAffinity=0 1
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=read-only
RestrictAddressFamilies=AF_INET AF_UNIX
IPAddressDeny=any
IPAddressAllow=localhost $SITE

[Install]
WantedBy=multi-user.target
FIN
systemctl daemon-reload
systemctl enable cnc-etat >/dev/null 2>&1
systemctl restart cnc-etat
sleep 1
systemctl is-active cnc-etat
curl -sf -H "X-Cle: $(cat /etc/cnc-etat/cle)" "http://127.0.0.1:$PORT/etat" && echo

echo
echo "Adresses de ce Pi : $(hostname -I)"
echo "Sur le Pi du site, mettre dans /etc/cnc/cnc.json (ADRESSE = celle du reseau de la maison) :"
echo "  {\"adresse\": \"ADRESSE\", \"port\": $PORT, \"cle\": \"$(cat /etc/cnc-etat/cle)\"}"
echo "puis : sudo systemctl restart cnc"
