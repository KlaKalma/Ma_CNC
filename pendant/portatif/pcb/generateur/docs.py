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
rows+=[("U1",2,"Barrette femelle 1x24 pas 2,54","","Support de la carte WeAct"),("U2",2,"Barrette femelle 1x8 pas 2,54","","Support du module TMC6300"),("U3, U4, U6, U8",4,"Support DIP-16","",""),("U5",1,"Support DIP-14","",""),("JP1, JP2",2,"Cavalier 2,54","","JP1 : essais USB seulement ; JP2 : tension molette"),
 ("cables",13,"Boitiers XH femelles + contacts","XHP-2 x4, XHP-3 x4, XHP-4, XHP-5 x6, XHP-6, XHP-8 x2","Cote cables (4 XHP-5 facultatifs : J11, J17, J18, J19)")]
rows[-1]=("cables",18,)+rows[-1][2:]
with open(O+"nomenclature.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Repere","Qte","Valeur","Reference","Role","Dans le kit 1500 pcs"]); w.writerows([r+(kit(r),) for r in rows])
xh=collections.Counter(C[r]["mpn"] for r in C if C[r]["mpn"].startswith("JST")); print(xh,sum(xh.values()))
con="\n".join(f"| {r} | {C[r]['label']} | "+", ".join(f"{k} = {v}" for k,v in sorted(C[r]['names'].items()))+" |" for r in sorted((r for r in C if r[0]=="J"),key=key))
nm={v:C["U1"]["nets"][str(k)] for k,v in C["U1"]["names"].items() if str(k) in C["U1"]["nets"]}
md=f"""# PCB du pendant CNC, v1.2 (30/12/2026)

Carte 140 x 90 mm, 4 couches (signaux, masse, 5 V et 24 V, signaux), composants traversants uniquement. Trous M3 a 5 mm des bords.

## Changements de la v1.2
- 4 couches. La couche 2 est un plan de masse complet, sans aucune piste. La couche 3 porte le 5 V et le 24 V. Le vide autour des pistes du dessus et du dessous est rempli de masse et relie au plan par des vias.
- Les fils sensibles (codeur, potentiometre, ecrans) passent a plus de 0,9 mm de ceux du moteur.
- Troisieme 74HC165 (U8) : 24 entrees au total, dont 12 libres sur J11, J18 et J19.
- Connecteurs XH partout, y compris J17 pour la deuxieme STM32. Seuls J1 (24 V) et J2 (moteur) restent a vis, pour qu'on ne puisse pas brancher le 24 V sur une entree par erreur.
- Quatrieme poussoir (J21) et son voyant (V4). Le voyant de l'arret d'urgence passe sur V5.
- J5 suit l'ordre des broches 1 a 8 du module 4 pouces : cable droit, broche a broche. Il fournit du 5 V.
- Points de test de 2,5 mm avec un trou de 1,2 mm pour caler la pointe. Quatre points GND avec un trou de 2,2 mm, ou la pointe noire tient seule. Les cinq tensions sont en ligne au-dessus de U8, avec la valeur attendue imprimee dessous.
- Condensateurs des puces a 4 mm de leur patte, condensateurs des boutons juste sous les 74HC165.

## Contenu
- `pendant.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `pendant.pretty`, `pendant.kicad_sym` : projet KiCad 7, a importer dans EasyEDA Pro (Fichier > Importer > KiCad, en donnant le zip).
- `gerbers/` : Gerbers et percage pour JLCPCB (a zipper seuls pour la commande).
- `pendant_schema.pdf`, `gabarit_echelle_1.pdf`, `nomenclature.csv`.

## Avant de commander
1. Imprimer `gabarit_echelle_1.pdf` a 100 % et y poser la carte WeAct, le module TMC6300, un connecteur XH et un bornier. L'empreinte TMC6300 vient des fichiers SparkFun ; un module compatible peut differer.
2. Verifier que le module TMC6300 se monte composants vers le haut, VIO en haut a gauche.

## Connecteurs
| Repere | Fonction | Broches |
|---|---|---|
{con}

Sur les connecteurs du bas de la carte, la broche 1 est a droite. Les noms sont serigraphies.

## Cable du pendant : cable Ethernet (idee du 30/12/2026, pas essayee)
Cable rond, souple (multibrin) et blinde, utilise comme simple cable 8 fils, fiches RJ45 coupees. Le cordon USB reste a part.

| Paire | Role |
|---|---|
| Orange | orange = +24 V, blanc-orange = 0 V |
| Bleue | pareil, en parallele de la paire orange |
| Verte | contact d'arret 1 |
| Marron | contact d'arret 2 (isole tant qu'il n'est pas branche) |

Embouts sertis sur chaque fil. Blindage a la terre cote armoire seulement. Controler chaque fil a l'ohmmetre avant de brancher. Pas de cable plat (fils trop fins).

## Composants
Toutes les resistances, tous les condensateurs et les 1N5819 sont dans le kit 1500 pieces ; les valeurs ont ete choisies pour cela et sont imprimees sur la carte.
- Les 10 condensateurs de 100 nF et les 10 de 47 nF du kit sont tous utilises : aucune reserve, prendre un sachet de plus de 100 nF, 47 nF et 22 nF.
- Condensateurs ceramiques : pas de 2,54 mm (le plus courant pour ces kits, non confirme sur le tien). Presenter un condensateur sur le gabarit avant de commander. Ils n'ont pas de sens.
- Condensateurs chimiques C1 a C4 : patte longue (+) dans la pastille carree, cote marque +. La bande claire du boitier est le moins, cote plein du cercle imprime. Monte a l'envers sur le 24 V, C1 peut eclater.
- Diodes : l'anneau du composant cote K.
- C32 a C43 ne servent que pour les entrees libres E1 a E12. Le kit a 10 condensateurs de 22 nF sur 16 : assez pour F1 a F4 et six entrees libres.

A acheter : 3x 74HC165N, 74AHCT125N, ULN2003AN, LD1117V33 (TO-220), R-78B5.0-2.0, P6KE30A, fusible rearmable 0,75 A / 60 V, 3x reseau 10k SIP-9 (4609X-101-103LF), supports DIP, barrettes, borniers et connecteurs XH.

## Touches F1 a F4
Quatre poussoirs simples (NO, sans verrouillage) sur J16, avec un seul fil commun sur COM. Leur fonction est decidee par le firmware et affichee au-dessus de chaque touche. A la mise en route, apres une coupure USB et apres un arret d'urgence, aucune fonction ne doit rester active : il faut un nouvel appui.

## Bouton I/O (2NO)
Un seul double bouton, sur J10 : fil commun sur COM, contact du vert sur I, contact du rouge sur O. Au repos les deux contacts sont ouverts. Le firmware memorise le dernier appui et revient sur O au demarrage, apres une coupure USB et apres un arret d'urgence. O gagne si les deux sont enfonces.

## Entrees libres
E1 a E4 (J11), E5 a E8 (J18), E9 a E12 (J19). Un contact entre l'entree et COM. Prevues pour des boutons en plus, pour le bouton « maintenir pour bouger un axe » et pour un vrai contact Y du selecteur.

## Grand ecran
Module SPI 4 pouces ST7796S, 480 x 320 (LCDwiki MSP4020 sans tactile, MSP4021 avec). Ses broches 1 a 8 (VCC, GND, CS, RESET, DC, MOSI, SCK, LED) sont dans le meme ordre que J5. Laisser les broches 9 a 14 en l'air. Les ecrans Waveshare 2,8 et 3,5 pouces marchent aussi, mais leur ordre est different : cabler par nom.
Les deux ecrans partagent le meme retroeclairage (A6).

## Selecteur d'axe
Y = aucun contact ferme : un fil coupe sur J9 se lit donc comme Y. Pour l'eviter, donner un contact a Y et le lire sur E1 (J11), puis bloquer le jog si un seul des trois n'est pas actif.

## Brochage STM32
Inchange (deja valide dans le firmware) : moteur A8/B13/A9/B14/A10/B15, DIAG B12, codeur B3/B4/B10, ecran rond A5/A7/A4/B0/B1.

| Broche | Usage | Changement dans le firmware |
|---|---|---|
| B6, B7 | Molette A, B | TIM2 (A0/A1) devient TIM4 CH1/CH2. A0/A1 ne supportent que 3,6 V |
| C6, B5, C13 | 74HC165 : horloge, /PL, donnee | Nouveau. Ne plus piloter C6 comme LED temoin |
| A0 | Donnee anneau LED | Nouveau, TIM2 CH1 + DMA |
| A1, A3, A15, B9, B2 | Voyants V1 a V5 | Nouveau, sorties actives a 1 |
| C4 | Grand ecran : CS | Nouveau, SCK/MOSI/DC/RST partages |
| A6 | Retroeclairage des deux ecrans | Nouveau |
| A2 | Potentiometre | Nouveau, ADC |
| B11 | Courant moteur (shunt 0,12 ohm) | Facultatif, ADC |
| C10, C11 | Liaison UART4 vers une 2e STM32 | Reserve |

Ordre de lecture des trois 74HC165 (24 bits), premier bit sorti en premier : BP4, BP3, BP2, BP1, IO_O, IO_I, SEL_Z, SEL_X, puis E4, E3, E2, E1, F4, F3, F2, F1, puis E12, E11, E10, E9, E8, E7, E6, E5. Contact ferme = 0. Un 25e bit, toujours a 0, permet de verifier la lecture.

## Premiere mise sous tension
0. Mettre des lunettes (un condensateur a l'envers peut eclater). Prevoir un fusible 1 A temporise sur le +24 V cote armoire : FU1 ne protege pas le cable.
1. Sans WeAct, TMC6300 ni ecrans : amener 24 V avec une alim limitee a 200 mA. Mesurer +24V, puis +5V (5,0 V), puis 5V MCU (environ 4,7 V), puis 3V3 LCD (3,3 V).
2. Couper, mettre la WeAct, verifier 3V3. Puis le TMC6300 et le moteur, puis les ecrans.
3. JP1 reste ouvert en usage normal. Ferme, il alimente tout par l'USB, pour des essais sans 24 V et a courant moteur reduit.
4. JP2 sur 5V pour la molette 5 V. En cas de doute, commencer sur 3V3 comme aujourd'hui.

## Limites
- Rien n'a ete fabrique ni essaye. Verifie par calcul : regles de dessin KiCad (0 erreur electrique, 0 piste manquante) et concordance schema/carte.
- Des petits composants sont volontairement places sous la carte WeAct, qui est surelevee par ses barrettes femelles. Les coucher si besoin : il reste environ 11 mm.
- L'arret d'urgence ne passe pas par cette carte. Seul son voyant (V5) s'y branche. Son contact doit etre cable a une entree que LinuxCNC lit reellement.
- L'anneau de 24 LED peut depasser 1 A en blanc plein : limiter a environ 0,3 A dans le firmware.
"""
open(O+"LISEZMOI.md","w").write(md)
