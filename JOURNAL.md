# Journal de modifications — Ma_CNC

Plus récent en haut. Une entrée par intervention : motivation, fichiers, tests réels.
Décisions argumentées dans `ADR/`, procédures dans `PROCEDURES/`.

---

## ⏳ À VALIDER au prochain lancement (état au 2026-12-21, rien n'est commité)

Tout ce qui suit est écrit et vérifié à vide, mais **pas encore éprouvé par un vrai
lancement de LinuxCNC**. Dans l'ordre :

1. Lancer LinuxCNC. Le terminal doit afficher deux messages :
   - `ethercat_op: EtherCAT-OP (pid …) epingle sur CPU3` ;
   - `ethercat_op: tous les esclaves en OP`.
2. `ethercat slaves` : 11, 12 et 13 en `OP +`, **sans `E`**. Relancer LinuxCNC 3 ou 4 fois.
   Un `E` ou un PREOP sur un LC10E veut dire que le correctif ADR-001 ne suffit pas :
   relever `sudo dmesg | grep -E "ERROR|UNMATCHED|queued"`.
3. Test du verrou : machine arrêtée, `ethercat state -p 12 PREOP`. F2 doit être refusé
   avec « Joint 1 amplifier fault ». Revenir ensuite avec `ethercat state -p 12 OP`.
4. Refaire le homing de **Y** : il est référencé sur une fausse position à 0, voir
   l'entrée « following error Y » ci-dessous.
5. Vérifier la latence : `halcmd show thread`, le tmax du servo doit rester proche de
   ~116 µs, la valeur mesurée avant que EtherCAT-OP partage le CPU3.
6. Mode ronds du pendant : test réel à faire, d'abord avec un petit rayon.
7. Si tout est bon, commiter (messages proposés en bas de chaque entrée).

### Page `/cnc/` du site (ajoutée le 2027-01-01, jamais lancée sur la machine)

1. `halcmd show thread` **avant** l'ajout : noter le tmax du servo (~116 µs).
2. `sudo SITE="adresses du Pi du site" bash site/installer.sh` : doit finir par `active` et un JSON `"etat": "ferme"`, avec
   14 modules et X, Y, Z `"en_ligne": true`.
3. Lancer LinuxCNC : Axis démarre comme avant, `halcmd show comp lecteur-site` le trouve.
4. Comparer la page et Axis : positions, programme, codes actifs, broche à l'arrêt.
5. Débrancher l'USB du pendant : la page passe à « Débranché », puis revient.
6. Refaire l'étape 1 après une heure : le tmax ne doit pas avoir augmenté.
7. Fermer LinuxCNC : la page doit dire « LinuxCNC est fermé » en moins de 10 s.

### Mise à jour automatique (ajoutée le 2027-01-01, jamais lancée sur la machine)

Suivre `PROCEDURES/mise-a-jour-auto.md`, puis : LinuxCNC ouvert,
`bash scripts/maj_auto.sh --etat` doit dire « LinuxCNC tourne » au bout de 5 min.

### Points ouverts (non tranchés, ne bloquent rien aujourd'hui)

| ID | Question | Comment y répondre |
|---|---|---|
| Q-001 | EtherCAT-OP sur le CPU3 dégrade-t-il la latence du servo ? | tmax du servo avant et après, sur une heure de G-code |
| Q-002 | `axes_absents.py` simule tout axe en 0x7305, y compris en Er.733, quand le moteur est branché mais a perdu son multi-tours. Faut-il distinguer les deux avec l'alarme `0x200B:35` ? | lire 0x200B:35 au démarrage, simuler seulement si ce n'est pas 0x6733 |
| Q-003 | Le LC10E garde-t-il son mapping PDO après une coupure de courant (il n'a pas d'objet 0x1010) ? | sans importance depuis ADR-001, car le maître réécrit à chaque lancement |
| Q-004 | Le premier test du correctif sur Y n'est pas valable (LinuxCNC fermé pendant le test) | il sera couvert par l'étape 2 ci-dessus |

---

## 2027-01-01 — État de la CN sur le site, en lecture seule

Couche       : IHM / INI
Motivation   : voir à distance, comme pour l'imprimante 3D, ce qui est allumé, les drives, le
               pendant, le programme en cours et les G-codes. Ne rien pouvoir lancer.
Modification : - `site/` (nouveau) : `lecteur.py`, `serveur.py` (service `cnc-etat`, port 8791),
                 `site.hal`, `installer.sh`, essais sans machine.
               - `LC10E.ini`, `LC10E-calib.ini` : `POSTGUI_HALFILE = site/site.hal` en dernier.
Décision     : - deux programmes, et non un seul : le lecteur vit et meurt avec LinuxCNC (un
                 programme resté attaché à HAL gênerait le lancement suivant), le serveur
                 répond aussi LinuxCNC fermé.
               - lecture par `hal.get_value`, sans `net` ni pin : rien ne change dans HAL, et un
                 `loadusr` sans `-W` ne peut pas bloquer le démarrage.
               - serveur sur la CN interrogé par le site, et non l'inverse : le pare-feu du Pi du
                 site reste fermé.
Sécurité     : aucune sortie, aucun signal, aucune pin. 🔶 L'effet sur la latence du servo n'est
               pas mesuré (le lecteur tourne en priorité 19, hors des cœurs 2 et 3).
               ⚠️ La page ne remplace aucun arrêt et ne sait pas lire l'arrêt d'urgence.
Tests        : palier (a) : `site/essais/test_site.py` (9 essais, fausse CN), et un vrai LinuxCNC
               2.9.4 compilé en simulation avec Axis, sans EtherCAT (pins lcec, cia402 et
               pendant imitées) : arrêt, marche, jog, usinage, pause, reprise, abandon, MDI et
               fermeture bien rendus ; Axis démarre et s'arrête normalement.
               **Jamais lancé sur la machine.**
Reste à faire: bloc « À VALIDER » en haut du journal.
Procédure    : `site/README.md`
Commit       : `Site : etat de la CN en lecture seule (lecteur, serveur, installation)`

---

## 2027-01-01 — Mise à jour automatique depuis GitHub

Couche       : outillage (aucun fichier de la machine modifié)
Motivation   : Clarence veut que le Pi récupère le dépôt tout seul.
Modification : - `scripts/maj_auto.sh` (nouveau) : minuteur `cnc-maj`, toutes les 5 min.
               - `scripts/essai_maj_auto.sh` : essais sur de faux dépôts.
               - `PROCEDURES/mise-a-jour-auto.md`.
Choix        : - jamais pendant que LinuxCNC tourne : il relit des fichiers en marche
                 (scripts, panneau), et le réseau ne doit pas gêner le servo ;
               - avance rapide seulement, car le Pi modifie lui-même des fichiers suivis
                 (`linuxcnc.var`, `pid_tuning.hal`) ;
               - tourne sous le compte du dépôt, sans root : `cia402.comp` est signalé, pas
                 recompilé.
Sécurité     : ⚠️ un push sur `main` arrive sur la machine sans relecture sur place, et sert
               au lancement suivant. Regarder `--etat` avant de lancer après un push.
Tests        : palier (a), `scripts/essai_maj_auto.sh` : 13 sur 13. 🔶 Installation et
               minuteur jamais lancés sur le Pi.

---

## 2026-12-21 — Variateur LC10E bloqué en PREOP au démarrage : vraie cause et correctif

Couche       : EtherCAT / HAL
Motivation   : à chaque lancement, un LC10E différent restait en `PREOP E`. LinuxCNC
               pilotait quand même les autres axes et référençait l'axe absent sur une
               position à 0. C'est le même symptôme qu'en novembre 2025
               (`installation/installation-ethercat.md` §11).
Cause        : une course dans le maître IgH 1.6.8 entre le thread servo
               (`ecrt_master_send`) et le kthread `EtherCAT-OP` quand ils sont sur deux
               cœurs différents. Elle donne « Datagram queued » et des SDO de mapping
               PDO déclarés ratés ; le variateur est marqué E et le maître ne réessaie
               pas. Détails dans ADR-001.
Modification : - `scripts/ethercat_op.py` (nouveau, lancé par `loadusr` juste après
                 `loadrt lcec` dans `LC10E.hal`) : épingle EtherCAT-OP sur le cœur du
                 servo, puis relance un esclave bloqué (3 essais au plus).
               - `LC10E.hal` : verrou `lut5.{x,y,z}-ampf` (fonction 0xB). Il met
                 `joint.N.amp-fault-in` à vrai si `cia402.N.drv-fault` OU si
                 `lcec.0.1x.slave-oper` est faux. Nouveaux signaux : `x/y/z-oper`,
                 `x/y/z-amp-fault`. Les signaux `x/y/z-fault` alimentent maintenant le
                 lut5 (le pyvcp les lit toujours).
               - `ethercat-conf.xml` : `configPdos` passé à "false", puis **remis à
                 "true"** (le maître écrit le mapping dans les deux cas, voir ADR-001),
                 avec un commentaire.
               - `~/Desktop/start-ethercat.sh` (hors dépôt) : la remise à zéro des PDO
                 sur les esclaves 0 et 1 est retirée. Ces esclaves sont l'EK1100 et
                 l'EL2024 depuis l'ajout du rail.
               - Doc : `installation-ethercat.md` §11.5, CLAUDE.md, skill ethercat-linuxcnc.
Décision     : ADR-001
Sécurité     : ⚠️ amélioration. Un variateur hors OP empêche désormais la mise en marche,
               au lieu de laisser bouger les autres axes. 🔶 L'effet sur la latence du
               servo (EtherCAT-OP sur le même cœur) n'est pas mesuré.
Tests        : palier (b), banc machine arrêtée, LinuxCNC lancé, cycles
               `ethercat state -p 13 PREOP` puis `OP` :
               - de référence : 2 cycles sur 4 avec erreurs (5 sur 5 lors d'une série
                 précédente) ;
               - EtherCAT-OP épinglé sur CPU3 : **0 sur 8**.
               - EtherCAT-OP sur CPU2 (cœur libre) : toujours des erreurs, 1 blocage sur 5.
               - Remise à zéro 0x1C12/0x1C13 : 1 blocage sur 6, aucun effet.
               - EL1008 Beckhoff : 0 erreur sur 4.
               Test sur Y non valable : LinuxCNC a été fermé à 03:59:04 au milieu de la
               série. Script `ethercat_op.py` testé à vide seulement (lecture du XML et
               des états).
               **Pas encore testé lors d'un vrai lancement.**
Reste à faire: voir le bloc « À VALIDER » en haut du journal.
Commit       : `EtherCAT : EtherCAT-OP epingle sur le coeur servo + verrou amp-fault si variateur hors OP`

## 2026-12-21 — Following error sur Y (joint 1) au homing — diagnostic seulement

Couche       : EtherCAT / homing
Motivation   : « Joint 1 following error » pendant le homing.
Cause        : le variateur Y (esclave 12) n'était pas en OP au démarrage. Son retour de
               position valait donc 0, Y a été référencé sur ce 0 alors qu'il était
               réellement à 52,79 mm, et le retour a sauté au-delà de MIN_FERROR (50 mm)
               dès que le variateur est passé en OP. C'est une conséquence de l'entrée
               précédente.
Modification : aucune, en dehors du correctif PREOP.
Tests        : palier (a), lecture des pins et de `ethercat slaves`.
Reste à faire: refaire le homing de Y après un lancement propre.

## 2026-12-21 — Z en « amplifier fault » : codeur absolu à réinitialiser (Er.733)

Couche       : Variateur / Câblage
Motivation   : « Joint 2 amplifier fault » après avoir rebranché le moteur Z.
Cause        : débrancher un moteur coupe la pile du codeur, car la pile est côté câble.
               Le compteur multi-tours est perdu : Er.731 (pile) puis Er.733 (comptage
               multi-tours). CiA402 ne donne que `0x603F = 0x7305`, trop vague.
Modification : - `scripts/reset_codeur.sh <esclave>` (nouveau) : lit 0x603F et l'alarme,
                 ne fait rien s'il n'y a pas de défaut, demande confirmation, puis écrit
                 `0x200D:21 = 2` (P0D-20) et `0x200D:02 = 1` (P0D-01).
               - CLAUDE.md : section « Moteur débranché = codeur absolu à réinitialiser »,
                 avec la lecture des vraies alarmes (`Pgg-yy` = `0x20gg` sous-index `yy+1`).
Sécurité     : 🔶 sur X (`HOME_ABSOLUTE_ENCODER`), un reset multi-tours **impose de
               refaire la calibration d'origine**.
Tests        : l'utilisateur a corrigé le défaut au panneau (P0D-20 = 2 puis P0D-01 = 1).
               L'accès en écriture SDO est vérifié, mais l'écriture elle-même n'a jamais
               été faite par le bus. Essai à blanc du script sur l'esclave 13 sans défaut :
               il sort sans rien écrire, comme prévu.
Reste à faire: première utilisation réelle du script lors d'un prochain Er.733.
Procédure    : `PROCEDURES/reset-codeur-absolu.md`
Commit       : `Script reset codeur absolu LC10E (Er.731/Er.733) + doc`

## 2026-12-21 — Pendant : mode « ronds » X/Y (volant haptique + molette)

Couche       : Pendant / IHM / HAL
Motivation   : tracer des cercles en X/Y, en faisant avancer l'angle à la main avec les
               deux codeurs du pendant.
Modification : - `pendant/stm32/haptique/src/main.c` : nouvelle commande USB `M n`, qui
                 force le mode haptique du volant (`M -1` rend la main). Elle est ignorée
                 environ 3 s après le démarrage de la carte. Flashé par DFU.
               - `pendant/pendant-hal.py` : pins `counts-x/y/z` (remplace `counts`),
                 `scale`, `increment`, `ronds`, `ronds-actif` ; paramètres `rayon` (5 mm)
                 et `vmax` (20 mm/s). Les tours de volant (100 crans par tour, mode 0) et
                 de molette font avancer l'angle. Un changement d'échelle n'est jamais
                 appliqué dans le même cycle qu'un changement de counts (le jog multiplie
                 les deux).
               - `pendant/pendant.hal`, `pendant-postgui.hal` : jog-counts par axe, et
                 jog-scale fourni par le pendant (`comp.pend-inc` et `mux2.pend-scale`
                 retirés).
               - `pyvcp_panel.xml` : cadre « Ronds (volant + molette) » avec la case
                 `ronds` et la LED `ronds-actif`.
Sécurité     : 🔶 le mouvement est généré par le jog, donc les limites logicielles et la
               machine à l'arrêt restent respectées ; la vitesse est plafonnée par `vmax`.
               Pas testé sur la machine réelle.
Tests        : palier (a) sous halrun avec un faux pendant (pty) : le cercle est correct,
               la molette ajoute un quart de tour, vmax est respecté, et le jog CNC remarche
               à la sortie du mode. Carte : `M 6`, `M 0` et `M -1` vérifiés.
               **Non testé sur la machine.**
Reste à faire: essai réel, petit rayon, à vide.
Commit       : `Pendant : mode ronds X/Y pilote par volant haptique et molette`

## 2026-12-15 — Axes sans moteur simulés automatiquement (non commité)

Couche       : HAL
Motivation   : un moteur débranché (0x7305) bloquait la mise en marche de toute la machine.
Modification : `scripts/axes_absents.py` (lit 0x603F avant lcec et génère
               `/tmp/axes_absents.hal`) et `axes_absents.hal`, qui remplacent
               `axe_z_absent.hal` (supprimé). Les deux INI sont adaptés.
Sécurité     : 🔶 **0x7305 est aussi le code d'Er.733**, un moteur BRANCHÉ qui a perdu son
               multi-tours. Un tel axe serait simulé, avec le frein gardé serré : c'est
               sans danger mais le message est trompeur. Voir Q-002.
Tests        : non noté à l'époque.
Commit       : `Axes sans moteur simules automatiquement (remplace axe_z_absent.hal)`
