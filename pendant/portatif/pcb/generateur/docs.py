import csv,collections
from design import C
O="out/pendant_cnc_pcb/"
G=collections.OrderedDict()
key=lambda r:(r.rstrip("0123456789"),int("".join(c for c in r if c.isdigit())))
for r in sorted(C,key=key):
    d=C[r]
    if r.startswith("TP"): continue
    G.setdefault((d["val"] if r[0]!="J" or r.startswith("JP") else d["mpn"],d["mpn"]),[]).append(r)
KIT={"100nF":10,"47nF":10,"22nF":10,"1nF":10,"470uF 50V":10,"100uF 50V":10,"10uF 50V":10,"1N5819":10,"47R":20,"100R":20,"330R":20,"1k":20,"4k7":20,"10k":20}
def kit(r):
    v,q=r[2],r[1]
    if v in KIT: return f"oui ({q} sur {KIT[v]})" if q<=KIT[v] else f"en partie ({KIT[v]} sur {q})"
    return "non"
rows=[(", ".join(v),len(v),k[0],k[1],C[v[0]]["desc"] if len(v)==1 else "") for k,v in G.items()]
rows+=[("U1",2,"Barrette femelle 1x24 pas 2,54","","Support de la carte WeAct"),("U2",2,"Barrette femelle 1x8 pas 2,54","","Support du module TMC6300"),("U3, U4, U5, U6, U8, U9",6,"Support DIP-16","","Toutes les puces ont 16 broches"),("JP1, JP2",2,"Cavalier 2,54","","JP1 : essais USB seulement ; JP2 : tension molette"),
 ("cables",26,"Boitiers XH 2,54 femelles + 94 contacts a sertir","2 broches x6, 3 broches x7, 4 broches x6, 5 broches x5, 6 broches x2","Cote cables. Sans J11, J17, J18 et J19 (facultatifs) : 22 boitiers et 76 contacts")]
with open(O+"nomenclature.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Repere","Qte","Valeur","Reference","Role","Dans le kit 1500 pcs"]); w.writerows([r+(kit(r),) for r in rows])
xh=collections.Counter(C[r]["mpn"] for r in C if C[r]["mpn"].startswith("XH")); print(xh,sum(xh.values()))
con="\n".join(f"| {r} | {C[r]['label']} | "+", ".join(f"{k} = {v}" for k,v in sorted(C[r]['names'].items()))+" |" for r in sorted((r for r in C if r[0]=="J"),key=key))
nm={v:C["U1"]["nets"][str(k)] for k,v in C["U1"]["names"].items() if str(k) in C["U1"]["nets"]}
md=f"""# PCB du pendant CNC, v1.6 (30/12/2026)

Carte 168 x 90 mm, 4 couches (signaux, masse, 5 V et 24 V, signaux), composants traversants uniquement. Trous M3 a 5 mm des bords.

## Changements de la v1.6
Corrections tirees du controle de la v1.5. Le brochage de la STM32 ne change pas.
- Boucle d'arret : la piste AU B passe plus loin des pastilles AU A (0,36 mm avant). Une regle impose 1,5 mm entre les deux.
- C3 passe de 470 a 100 uF : 570 uF en tout sur le 5 V. Le convertisseur R-78B5.0-2.0 en accepte 820 au plus.
- U6 (voyants) est efface tout seul a la mise sous tension par R20 et C51, pendant environ 0,1 s.
- R21, R22 et R23 (10k vers GND) gardent l'anneau LED et les voyants stables pendant que la STM32 demarre.
- R24 et R25 (47 ohms) amortissent les deux horloges rapides, celle du codeur et celle des registres.
- C52 double le condensateur de sortie du regulateur des ecrans.
- L'horloge du codeur ne longe plus le bord de la carte, et il n'y a plus de cuivre sous la tete des vis.
- Traits et textes de la carte epaissis : 0,15 mm et 0,8 mm au moins.

## Regles de conception (dans `pendant.kicad_pro` et `pendant.kicad_dru`)
| Classe | Piste | Ecart |
|---|---|---|
| Signaux, codeur, horloges, analogique | 0,3 mm | 0,22 a 0,26 mm |
| Alimentations 3,3 V et 5 V MCU | 0,6 mm | 0,22 mm |
| 24 V, 5 V, moteur, boucle d'arret | 1,2 mm | 0,25 a 0,3 mm |

En plus : boucle d'arret a 1,5 mm au moins du 24 V (mesure : @V24@), AU A a 1,5 mm au moins de AU B (mesure : @AUAB@), moteur a 0,5 mm au moins du codeur et de l'analogique, anneau de cuivre 0,15 mm au moins, trous espaces de 0,4 mm au moins, cuivre a 0,4 mm du bord au moins.

## Points de test
Pastilles de 2,5 mm avec un trou de 1,2 mm pour caler la pointe du multimetre. Quatre points GND avec un trou de 2,2 mm, ou la pointe noire tient seule. Les cinq tensions sont en ligne au-dessus de U9, avec la valeur attendue imprimee dessous.

## Contenu
- `pendant.kicad_pro`, `pendant.kicad_sch` et ses 8 feuilles, `pendant.kicad_pcb`, `pendant.kicad_dru` (regles), `pendant.pretty`, `pendant.kicad_sym`, `3d/` : projet KiCad complet. Ouvrir `pendant.kicad_pro` avec KiCad 7 ou plus recent. EasyEDA Pro peut aussi l'importer (Fichier > Importer > KiCad), mais il faut alors recontroler les plans et les regles.
- `gerbers/` : Gerbers et percage pour JLCPCB (a zipper seuls pour la commande).
- `pendant_schema.pdf`, `gabarit_echelle_1.pdf`, `nomenclature.csv`.
- `carte_couleurs.html` (double-clic), `carte_couleurs.png` et `carte_4_couches.png` : la carte avec une couleur par fonction, couche par couche.

## Avant de commander
1. Imprimer `gabarit_echelle_1.pdf` a 100 % et y poser la carte WeAct, le module TMC6300, un connecteur XH et un bornier. Prendre le module TMC6300 de SparkFun (ROB-21867). La carte TMC6300-BOB de Trinamic a un autre brochage et ne va pas.
2. Verifier que le module TMC6300 se monte composants vers le haut, VIO en haut a gauche.
3. Mesurer l'epaisseur des condensateurs ceramiques : 2,9 mm au plus, sinon ils se touchent sur la rangee des boutons.

## Connecteurs
| Repere | Fonction | Broches |
|---|---|---|
{con}

Sur les connecteurs XH du bas de la carte, la broche 1 est a droite. Les noms sont serigraphies.
**Les deux connecteurs XH a 6 broches (J15 et J27) sont les seuls a porter du 24 V, et aucun autre connecteur n'a 6 broches.** Leur 24 V ne peut donc pas etre branche ailleurs par erreur. Garder cette regle si tu ajoutes un cable.

## Arret d'urgence
- Le contact NF du bouton va sur J20 (A et B). Deux pistes de 1,2 mm relient J20 aux bornes AU A et AU B de J1, puis le cable part vers l'armoire. Aucun composant en serie, aucun contact ajoute.
- La STM32 et l'USB ne sont pas dans la boucle : la couper ne depend ni du firmware, ni du Pi, ni du cordon USB.
- La carte lit seulement l'etat de la boucle, par R13 (10k), R14 (1k) et R15 (330R), pour l'afficher a l'ecran. Elle prend environ 2 mA a 24 V.
- Cablage prevu : l'armoire envoie +24 V sur AU A et recupere le retour sur AU B, avec le meme 0 V que l'alimentation du pendant. Avec une autre tension, la boucle marche pareil mais l'affichage de l'etat devient faux.
- La carte lit la boucle avant le fil de retour AU B : si ce fil est coupe dans le cable, la machine s'arrete, mais l'ecran affiche encore une boucle fermee.
- Le voyant du bouton d'arret se branche sur J15 (24V et VA).
- Le retour AU B n'arrete rien tant qu'il n'est pas branche sur quelque chose qui coupe la machine et que LinuxCNC ne le lit pas (voir le README du dossier).

## Cable du pendant : cable Ethernet (idee du 30/12/2026, pas essayee)
Cable rond, souple (multibrin) et blinde, utilise comme simple cable 8 fils, fiches RJ45 coupees. Le cordon USB reste a part.

| Paire | Role |
|---|---|
| Orange | orange = +24 V, blanc-orange = 0 V |
| Bleue | pareil, en parallele de la paire orange |
| Verte | vert = AU A, blanc-vert = 0 V |
| Marron | marron = AU B, blanc-marron = 0 V |

AU A et AU B sont dans deux paires separees, chacune avec un fil a 0 V. Si le cable est ecrase, le fil AU a donc plus de chances de toucher le 0 V, ce qui ouvre la boucle, que de toucher l'autre fil AU, ce qui cacherait l'arret. Relier les fils blanc-vert et blanc-marron au 0 V cote armoire seulement ; les isoler cote pendant.

Embouts sertis sur chaque fil. Blindage a la terre cote armoire seulement. Controler chaque fil a l'ohmmetre avant de brancher. Pas de cable plat (fils trop fins).

## Composants
Toutes les resistances, tous les condensateurs et les 1N5819 sont dans le kit 1500 pieces ; les valeurs ont ete choisies pour cela et sont imprimees sur la carte.
- Les 10 condensateurs de 47 nF du kit sont tous utilises. Il faut 11 condensateurs de 100 nF (10 dans le kit) et 24 de 22 nF (10 dans le kit) : prendre un sachet de chaque.
- Condensateurs ceramiques : pas de 2,54 mm (le plus courant pour ces kits, non confirme sur le tien). Presenter un condensateur sur le gabarit avant de commander. Ils n'ont pas de sens.
- Condensateurs chimiques C1 a C4, C51 et C52 : patte longue (+) dans la pastille carree, cote marque +. La bande claire du boitier est le moins, cote plein du cercle imprime. Monte a l'envers sur le 24 V, C1 peut eclater.
- Diodes : l'anneau du composant cote K.
- Les 22 nF servent dans cet ordre : C27 a C40 (BP3 a BP6, F1 a F6, lignes du pave), puis C41 a C50, qui ne servent que pour les entrees libres.

A acheter : 4x 74HC165N, CD74HCT367E (ou CD74HCT365E, meme brochage), TPIC6C595N, LD1117V33 (TO-220), R-78B5.0-2.0, P6KE30A, fusible rearmable 0,75 A / 60 V, 4x reseau 10k SIP-9 (4609X-101-103LF), 6 supports DIP-16, barrettes, borniers et connecteurs XH.

## Touches F1 a F6
Six poussoirs simples (NO, sans verrouillage), avec un fil commun sur COM pour chaque connecteur. Leur fonction est decidee par le firmware et affichee au-dessus de chaque touche. A la mise en route, apres une coupure USB et apres un arret d'urgence, aucune fonction ne doit rester active : il faut un nouvel appui.

## Pave numerique
Clavier matriciel 4x4 a 16 touches, par exemple Purecrea 4x4 (68 x 65 x 10 mm). Huit fils : lignes sur J28, colonnes sur J24. L'ordre des pastilles change d'une marque a l'autre : le trouver a l'ohmmetre, touche par touche, avant de souder.
Lecture : mettre A1, B2, B9 et C13 en sortie a drain ouvert, sans rappel. Tirer une seule colonne a 0, attendre 1 ms (condensateurs de 22 nF), lire les lignes, passer a la suivante. Une ligne a 0 = touche enfoncee.
Proposition : touche * = point, touche # = moins, A = valider, B = effacer un chiffre, C = tout effacer, D = annuler la saisie. Une valeur tapee ne doit rien deplacer avant un appui sur valider.

## Bouton I/O (2NO)
Un seul double bouton, sur J10 : fil commun sur COM, contact du vert sur I, contact du rouge sur O. Au repos les deux contacts sont ouverts. Le firmware memorise le dernier appui et revient sur O au demarrage, apres une coupure USB et apres un arret d'urgence. O gagne si les deux sont enfonces.

## Entrees libres
E1 et E2 (J11), E3 a E6 (J18), E7 a E10 (J19). Un contact entre l'entree et COM. Prevues pour des boutons en plus, pour le bouton « maintenir pour bouger un axe » et pour un vrai contact Y du selecteur.

## Grand ecran
Module SPI 4 pouces ST7796S, 480 x 320 (LCDwiki MSP4020 sans tactile, MSP4021 avec). Ses broches 1 a 8 (VCC, GND, CS, RESET, DC, MOSI, SCK, LED) sont dans le meme ordre : 1 a 5 sur J5, 6 a 8 sur J25. Laisser les broches 9 a 14 en l'air. Les ecrans Waveshare 2,8 et 3,5 pouces marchent aussi, mais leur ordre est different : cabler par nom.
Le retroeclairage du grand ecran est commande par A6.

## Ecran rond
Module 1,28 pouce GC9A01 a 7 broches (disque de 38 mm, 46 mm avec la languette). Cabler par nom : VCC, GND, SDA sur MOSI, SCL sur SCK (J4), puis CS, DC, RST (J26). Il n'a pas de broche BL : son retroeclairage reste toujours allume.
Le schema du module montre une resistance de 1 k en serie sur chacun des 5 signaux. A 85 MHz (reglage actuel du firmware), elles risquent de brouiller l'image. Les fils se soudent dans les 7 trous, donc ces resistances restent en serie : commencer a 10 MHz, puis monter tant que l'image reste propre. La carte a deja 47 ohms en serie sur SCK et MOSI.
Coupe : seulement les deux coins du bas, sur un arc de 27,5 mm de rayon autour du centre de l'image (environ 6 x 2 mm chacun). Plus loin, on entame les pastilles VCC et RST.
Le schema montre aussi CS tire a 0 par 51 k : mettre les CS des deux ecrans a 1 avant d'initialiser l'un des deux.

## Selecteur d'axe
Y = aucun contact ferme : un fil coupe sur J9 se lit donc comme Y. Pour l'eviter, donner un contact a Y et le lire sur E1 (J11), puis bloquer le jog si un seul des trois n'est pas actif.

## Brochage STM32
Inchange (deja valide dans le firmware) : moteur A8/B13/A9/B14/A10/B15, DIAG B12, codeur B3/B4/B10, ecran rond A5/A7/A4/B0/B1.

| Broche | Usage | Changement dans le firmware |
|---|---|---|
| B6, B7 | Molette A, B | TIM2 (A0/A1) devient TIM4 CH1/CH2. A0/A1 ne supportent que 3,6 V |
| B5, A15, A2 | Boutons et voyants : horloge (USART2_CK), donnee lue (USART2_RX), donnee envoyee (USART2_TX) | Nouveau, USART2 synchrone + DMA |
| C6 | Chargement des 74HC165 et validation des voyants (SR_LOAD) | Nouveau. Ne plus piloter C6 comme LED temoin |
| A0 | Donnee anneau LED | Nouveau, TIM2 CH1 + DMA |
| C4 | Grand ecran : CS | Nouveau, SCK/MOSI/DC/RST partages |
| A6 | Retroeclairage du grand ecran | Nouveau |
| A3 | Potentiometre | Nouveau, ADC1 voie 4 + DMA |
| B11 | Courant moteur (shunt 0,12 ohm) | Facultatif, ADC1 voie 14 |
| C10, C11 | Liaison UART4 vers une 2e STM32 | Reserve |
| A1, B2, B9, C13 | Pave numerique : colonnes C1 a C4 | Nouveau, sorties a drain ouvert |

### Lire les boutons et ecrire les voyants
USART2 en maitre synchrone, 8 bits, CPOL = 0, CPHA = 0, dernier coup d'horloge actif (LBCL = 1), bit de poids fort en premier, 2 Mbit/s. Une fois par milliseconde :
1. C6 a 0 puis a 1 : les 74HC165 photographient les boutons, et le TPIC6C595 applique les voyants envoyes au tour d'avant.
2. Lancer un DMA de 5 octets en envoi et de 5 octets en reception. Cela dure environ 25 us, sans le processeur.
3. L'interruption de fin de DMA (priorite basse) range les 32 premiers bits recus. Le bit suivant est toujours a 0 ; avec le premier, toujours a 1, il permet de verifier la lecture.

| Registre | Bits, dans l'ordre de sortie |
|---|---|
| U3 | temoin (1), BP2, BP1, IO_O, IO_I, SEL_Z, SEL_X, AU |
| U4 | F4, F3, F2, F1, BP6, BP5, BP4, BP3 |
| U8 | E2, E1, F6, F5, L4, L3, L2, L1 (lignes du pave) |
| U9 | E10, E9, E8, E7, E6, E5, E4, E3 |

Contact ferme = 0, sauf AU : 1 = boucle fermee et sous tension, 0 = arret enfonce ou boucle sans tension.

Voyants : ils sont dans le 5e octet envoye, dans l'ordre V7, VA, V6, V5, V4, V3, V2, V1. Bit a 1 = voyant allume. U6 est efface a la mise sous tension ; envoyer quand meme des zeros au demarrage.

### Details a respecter dans le firmware
- TIM4 compte sur 16 bits : additionner des differences signees de 16 bits, pas la valeur brute.
- B6 et B7 sans rappel interne (GPIO_NOPULL), et 5,0 V au plus sur B6. Si la molette a des sorties actives (push-pull), mettre JP2 sur 3V3.
- C6 : le garder a 0 pendant 1 us au moins. B5 en vitesse lente, B3 en vitesse moyenne.
- C13 : 3 mA au plus. Elle sert de sortie a drain ouvert pour le pave.
- Pave : ignorer la lecture si trois touches ou plus sont enfoncees, car une touche fantome peut apparaitre.
- Essayer chaque bouton un par un au premier demarrage : un decalage d'un bit est possible selon le reglage de l'USART. Ensuite, essayer 4 Mbit/s.
- Sur la WeAct, laisser le pont a souder SB1 ouvert. Sur le grand ecran, laisser J1 ouvert.

## Pour ne jamais freiner le moteur et le codeur
| Fonction | Peripherique | Temps processeur |
|---|---|---|
| Boucle moteur | TIM1, interruption toutes les 20 us, priorite 0 | la seule urgente |
| Codeur MT6701 | SPI3, seul sur ce bus, lu dans la boucle moteur | environ 2,3 us par lecture |
| Deux ecrans | SPI1 + DMA | un lancement par bloc d'image |
| Boutons, voyants | USART2 + DMA | un lancement par ms |
| Molette | TIM4 compte seul | une lecture de registre |
| Anneau LED | TIM2 + DMA | un lancement par image |
| Potentiometre | ADC1 + DMA | aucun |
| Pi | USB | un message toutes les 20 ms |

Toutes les autres interruptions doivent avoir une priorite plus basse que celle du moteur, et aucune ne doit la masquer.

## Premiere mise sous tension
0. Mettre des lunettes (un condensateur a l'envers peut eclater). Controler le + et le - du 24 V au multimetre avant de brancher l'USB. Prevoir un fusible 1 A temporise sur le +24 V cote armoire : FU1 ne protege pas le cable.
1. Sans WeAct, TMC6300 ni ecrans : amener 24 V avec une alim limitee a 200 mA. Mesurer +24V, puis +5V (5,0 V), puis 5V MCU (environ 4,7 V), puis 3V3 LCD (3,3 V).
2. Couper, mettre la WeAct, verifier 3V3. Puis le TMC6300 et le moteur, puis les ecrans.
3. JP1 reste ouvert en usage normal. Ferme, il alimente tout par l'USB, pour des essais sans 24 V et a courant moteur reduit.
4. JP2 sur 5V pour la molette 5 V. En cas de doute, commencer sur 3V3 comme aujourd'hui.

## Limites
- Voyants : 24 V regule. Le TPIC6C595 supporte 33 V et 100 mA par sortie au maximum.
- Si seule l'USB est branchee, le 5 V de U5 est absent : R16 a R19 (1 k) limitent alors le courant qui entre par ses entrees. Ne pas les remplacer par des fils.
- Rien n'a ete fabrique ni essaye. Verifie par calcul : controle DRC de KiCad 7 (0 defaut, 0 piste manquante), regles du `.kicad_dru` mesurees a part, et concordance schema/carte (500 broches, 0 ecart).
- La v1.5 est passee au DRC de KiCad 10.0.9 le 30/12/2026 : 0 defaut, 0 piste manquante, 171 avertissements d'etiquettes, corriges dans la v1.6. La v1.6 reste a repasser dans KiCad 10, avec l'ERC du schema (cocher Erreurs et Avertissements avant d'enregistrer le rapport, sinon il est toujours vide).
- Des petits composants sont volontairement places sous la carte WeAct, qui est surelevee par ses barrettes femelles. Les coucher si besoin : il reste environ 11 mm.
- L'anneau de 24 LED peut depasser 1 A en blanc plein : limiter a environ 0,3 A dans le firmware.
"""
import json
m_=json.load(open("mesures.json"))
for k_ in m_: md=md.replace("@"+k_+"@",str(m_[k_]).replace(".",","))
assert "@" not in md
open(O+"LISEZMOI.md","w").write(md)
