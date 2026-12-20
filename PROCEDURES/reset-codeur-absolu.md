# Procédure — Réinitialiser le codeur absolu d'un LC10E (Er.731 / Er.733)

**Quand** : après avoir débranché puis rebranché un moteur (la pile du codeur est côté
câble, donc le multi-tours est forcément perdu), ou sur un « Joint N amplifier fault »
avec `0x603F = 0x7305`.

## Préconditions
- Machine arrêtée (F2 off), outil dégagé.
- Savoir quel variateur : 11 = X (joint 0), 12 = Y (joint 1), 13 = Z (joint 2).

## Étapes
1. Lire l'alarme réelle : `ethercat upload -p <N> 0x200B 35 --type uint16`.
   `0x6733` = Er.733 (multi-tours), `0x6731` = Er.731 (pile).
2. **Au panneau du variateur** : `P0D-20 = 2` (reset du défaut et du multi-tours), puis
   `P0D-01 = 1` (reset du défaut).
   **Ou par le bus**, LinuxCNC lancé : `scripts/reset_codeur.sh <N>`. Le script lit
   l'alarme, ne fait rien s'il n'y a pas de défaut et demande confirmation.
3. Remettre la machine en marche (F2), puis faire le homing.

## Critères de succès
- La lecture de l'étape 1 renvoie 0 et `0x603F` vaut 0.
- F2 est accepté, sans amplifier fault.

## Si ça ne marche pas
- L'alarme revient tout de suite : vérifier la pile du codeur et le connecteur du câble.
- ⚠️ **Sur X** (`HOME_ABSOLUTE_ENCODER`) : la position absolue est perdue, il faut
  **refaire la calibration d'origine** (CLAUDE.md, section Homing). Y et Z se
  référencent sur place.
- Le script par le bus n'a jamais servi en vrai (au 2026-12-21). En cas de doute,
  passer par le panneau.
