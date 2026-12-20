# ADR-001 — Épingler EtherCAT-OP sur le cœur du servo (et garder configPdos="true")

Date : 2026-12-21 | Statut : **proposée**, à valider au prochain lancement (voir JOURNAL.md)

## Contexte
À chaque lancement, un variateur LC10E différent (esclaves 11, 12 ou 13) restait en
`PREOP E`. Le journal noyau montre trois symptômes : « Failed to receive … datagram:
Datagram queued », des datagrammes `UNMATCHED`/`SKIPPED`, et, avec `ethercat debug 1`,
un SDO de mapping (par exemple 0x1600:04) déclaré raté sans réponse, puis la vraie
réponse rejetée (« Invalid SDO download response »). Le maître ne réessaie jamais.

Le code du maître (`/usr/src/ethercat-dkms-1.6.8`) explique les deux points suivants.
- `master/master.c`, `ecrt_master_send()` : `injection_seq_rt` est mis à jour **avant**
  l'envoi des trames. Le kthread `EtherCAT-OP` (`ec_master_operation_thread`), s'il
  tourne sur un autre cœur, peut relancer ses machines d'état dans cette fenêtre. Il
  trouve alors son datagramme encore QUEUED et l'échange est déclaré raté.
- `master/fsm_pdo.c` : quand le SII annonce « Enable PDO Assign/Configuration » (c'est
  le cas des LC10E), le maître **écrit toujours** le mapping et l'assignation, environ
  20 SDO par variateur et par lancement. Il le fait même avec `configPdos="false"`,
  auquel cas il recopie le mapping lu au scan.

## Options envisagées
1. `configPdos="false"` pour ne plus écrire le mapping. **Essayé puis abandonné** le
   même jour : le maître écrit quand même (voir le Contexte).
2. Remettre 0x1C12/0x1C13 à zéro avant le lancement (contournement de 2025). Aucun effet
   mesuré : 1 blocage sur 6.
3. Mettre EtherCAT-OP sur le cœur libre (CPU2). Aucun effet, car les deux threads restent
   simultanés.
4. Corriger le maître (ordre injection/envoi, ou « écrire seulement si différent »). Il
   faudrait patcher et recompiler un module noyau DKMS, signé MOK. C'est lourd et à
   refaire à chaque mise à jour.
5. **Mettre EtherCAT-OP sur le même cœur que le servo (CPU3, FIFO 98).** Un thread moins
   prioritaire du même cœur ne peut pas interrompre le servo au milieu de
   `ecrt_master_send`, donc la fenêtre disparaît.

## Décision
L'option 5, appliquée à chaque lancement par `scripts/ethercat_op.py`
(`loadusr` après `loadrt lcec`). Le script surveille aussi que les esclaves passent en OP
et relance un esclave bloqué, 3 essais au plus. On revient à `configPdos="true"` : c'est le
XML qui s'écrit, 60FD de X compris, même si un variateur avait perdu son mapping.
En parallèle, un verrou HAL (`lut5`) met un joint en amp-fault tant que son variateur
n'est pas en OP.

## Conséquences
- \+ Mesure sur Z : 2 cycles sur 4 en erreur avant, 0 sur 8 après. Aucun module noyau
  modifié.
- \+ La configuration PDO est réimposée et confirmée à chaque lancement.
- − EtherCAT-OP partage le CPU3 avec le servo. La latence est à surveiller (tmax était de
  ~116 µs).
- − Le correctif dépend d'un script et de `sudo -n taskset`, autorisé sans mot de passe
  aujourd'hui. Si sudo change, le script le signale (« epinglage impossible ») et le
  problème revient.

## Ce qui invaliderait cette décision
- Un `PREOP E` ou un « Datagram queued » sur un LC10E alors que le terminal confirme
  l'épinglage.
- Un tmax du servo nettement en hausse, ou des « Unexpected realtime delay ».
- Une mise à jour du maître IgH qui corrige la course (ce serait à revérifier) ou qui
  change le nom du thread.
