# Pendant portatif

Boîtier de commande tenu en main, posé sur un berceau aimanté : arrêt, écran 4 pouces, pavé numérique, bouton haptique, volant et boutons.

**État au 30/12/2026 : conception seulement.** Rien n'a été fabriqué, imprimé ni essayé. Le firmware en service n'est pas modifié et ne connaît pas cette carte.

> **Sécurité.** Le bouton rouge du boîtier n'arrête rien tant que sa boucle n'est pas branchée sur un circuit qui coupe la machine. STOP BROCHE passe par l'USB : ce n'est pas un arrêt d'urgence. L'alimentation 24 V du boîtier doit être isolée du secteur (SELV ou PELV). Faire vérifier le circuit d'arrêt par quelqu'un de qualifié avant de s'en servir.

![Face avant](boitier_3d/face.png)

![Les 4 couches de la carte](pcb/carte_4_couches.png)

## Contenu

| Dossier | Contenu |
|---|---|
| `pcb/` | Projet KiCad v1.7 (ouvrir `pendant.kicad_pro`), Gerbers, nomenclature, schéma en PDF, gabarit à l'échelle 1 |
| `pcb/carte_couleurs.html` | La carte en couleurs, une par fonction, couche par couche (télécharger puis double-clic) |
| `pcb/LISEZMOI.md` | Connecteurs, brochage STM32, première mise sous tension, limites |
| `pcb/generateur/` | Scripts Python qui ont produit la carte et le schéma, gardés comme trace (chemins à adapter) |
| `boitier_3d/stl/` | Les 15 pièces à imprimer et les 8 étiquettes, déjà tournées dans le sens d'impression |
| `boitier_3d/pendant_complet.step` | Assemblage complet pour Fusion ou un autre logiciel de CAO |
| `boitier_3d/sources/` | Sources du modèle 3D (texte) |
| `ecrans/` | Ce que montrent les deux écrans, page par page |

## Impression

PETG, buse de 0,4, sans supports d'après le calcul. Couches de 0,12 mm pour `lunette`, `bouton` et `porte_ecran`. Imprimer d'abord `lunette` et `bouton` pour essayer leur clip.

Exception : `mat_creux`, buse de 0,2 et couches de 0,1 mm, debout. Sa paroi de 0,9 mm avant filetage peut casser au serrage ; sa forme reste à revoir.

| Fichier | Pièce |
|---|---|
| `facade`, `coque`, `couvercle`, `berceau` | boîtier et berceau |
| `poignee_g`, `poignee_d` | poignées |
| `cadre_40`, `cadre_pave` | cadres de l'écran et du pavé |
| `support`, `bouton`, `lunette`, `porte_ecran`, `diffuseur` | bouton haptique : support moteur, moyeu, couronne, porte-écran, halo |
| `bride` | passage du câble USB |
| `etiquette_1` à `etiquette_7`, `etiquette_0_vierge` | noms des six boutons et du bouton I/O, tenus par aimants, à poser par l'avant |
| `mat_creux` | tube qui tient l'écran rond et laisse passer ses fils |

Pour changer un nom : modifier le mot dans `boitier_3d/sources/noms.part.txt`, puis réimprimer seulement cette étiquette. Pour la retirer, appuyer sur son bout droit : elle bascule et son bout gauche sort.

Aimants des étiquettes : Ø5 × 3 mm, un par place dans la façade (enfoncé par l'arrière) et un par étiquette (enfoncé par l'arrière, avec une goutte de colle). Tous les aimants dans le même sens, sinon l'étiquette est repoussée. Essayer avec une étiquette avant de toutes les imprimer.

À mesurer sur les vraies pièces avant d'imprimer : découpe du pavé, épaisseur de l'écran 4 pouces, profondeur des boutons.

## Versions de la carte

| Version | Changement |
|---|---|
| v1.0 | 140 × 90 mm, 2 couches |
| v1.1 | Un seul bouton I/O, touches F1 à F4, fusible réarmable |
| v1.2 | 4 couches, BP4, troisième 74HC165 et entrées libres |
| v1.3 | Boucle d'arrêt sur borniers, BP5 et BP6, voyants 24 V par registre de puissance |
| v1.4 | 168 × 90 mm, pavé numérique, touches F1 à F6, toutes les puces en 16 broches |
| v1.5 | Projet KiCad complet, boutons et voyants en USART2 + DMA |
| v1.6 | Pistes de la boucle d'arrêt écartées (0,36 à 2,0 mm), voyants effacés à la mise sous tension, horloges amorties, champs du schéma recopiés dans la carte |
| v1.7 | Régulateur Mornsun K7805-2000R3 (le RECOM se monte toujours), deux condensateurs de 22 µF contre ses broches |

Les versions d'avant la v1.5 et les anciens boîtiers sont dans l'historique git : ils ont été ajoutés après coup, depuis les copies de travail.
