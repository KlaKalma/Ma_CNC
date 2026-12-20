# Procédure — Variateur EtherCAT bloqué en PREOP

**Symptômes** : « Joint N amplifier fault » dès F2 (verrou `slave-oper`), ou
`ethercat slaves` qui montre un esclave en `PREOP E` pendant que LinuxCNC tourne.

## Préconditions
- LinuxCNC lancé (sans lui, aucun esclave ne peut passer en OP).
- **Machine arrêtée** (F2 off).

## Étapes
1. `ethercat slaves` : repérer le numéro N qui n'est pas en `OP`.
2. Regarder dans le terminal de LinuxCNC ce qu'a fait `ethercat_op:` (il relance déjà
   3 fois tout seul).
3. `ethercat state -p N OP`, attendre 3 s, puis relancer `ethercat slaves`.
4. Si l'axe concerné a été référencé alors que son variateur n'était pas en OP, **refaire
   son homing** (sa position était lue à 0).

## Critères de succès
- N est en `OP` (le `E` peut rester jusqu'au prochain lancement) et F2 est accepté.

## Si ça ne marche pas
- `sudo dmesg | tail -40` :
  - « Invalid input/output configuration » (AL 0x001E/0x001D) : relire le mapping
    (`ethercat upload -p N 0x1A00 0`, etc.) et le comparer à `ethercat-conf.xml` ;
  - « Datagram queued » à répétition : le correctif ADR-001 ne tient pas. Vérifier
    `grep Cpus_allowed_list /proc/$(pgrep -x EtherCAT-OP)/status`, qui doit valoir 3.
- **Ne jamais** remettre 0x1C12/0x1C13 à 0 sur un LC10E. C'est un vieux contournement de
  2025, inutile et nuisible ici.
- En dernier recours : quitter LinuxCNC, puis le relancer.
