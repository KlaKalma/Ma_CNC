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
    if v in KIT: assert q<=KIT[v],(v,q); return f"oui ({q} sur {KIT[v]})"
    return "non"
rows=[(", ".join(v),len(v),k[0],k[1],C[v[0]]["desc"] if len(v)==1 else "") for k,v in G.items()]
rows+=[("U1",2,"Barrette femelle 1x24 pas 2,54","","Support de la carte WeAct"),("U2",2,"Barrette femelle 1x8 pas 2,54","","Support du module TMC6300"),("U3, U4, U6",3,"Support DIP-16","",""),("U5",1,"Support DIP-14","",""),("JP1, JP2",2,"Cavalier 2,54","","JP1 : essais USB seulement ; JP2 : tension molette"),
 ("cables",13,"Boitiers XH femelles + contacts","XHP-2 x3, XHP-3 x5, XHP-4, XHP-5, XHP-6, XHP-7, XHP-8, XHP-9","Cote cables (XHP-7 facultatif)")]
rows[-1]=("cables",14,)+rows[-1][2:]
with open(O+"nomenclature.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["Repere","Qte","Valeur","Reference","Role","Dans le kit 1500 pcs"]); w.writerows([r+(kit(r),) for r in rows])
xh=collections.Counter(C[r]["mpn"] for r in C if C[r]["mpn"].startswith("JST")); print(xh,sum(xh.values()))
con="\n".join(f"| {r} | {C[r]['label']} | "+", ".join(f"{k} = {v}" for k,v in sorted(C[r]['names'].items()))+" |" for r in sorted((r for r in C if r[0]=="J"),key=key))
nm={v:C["U1"]["nets"][str(k)] for k,v in C["U1"]["names"].items() if str(k) in C["U1"]["nets"]}
md=f"""# PCB du pendant CNC, v1.1 (30/12/2026)

Carte 140 x 90 mm, 2 couches, composants traversants uniquement. Trous M3 a 5 mm des bords.

## Changements de la v1.1
- Condensateurs des puces (C7, C8, C9) : a 4 mm de la patte d'alimentation, contre 20 a 25 mm avant.
- Condensateurs des connecteurs (C10 a C13) : a 6 ou 7 mm de la broche VCC, contre 16 a 22 mm.
- Condensateurs des boutons (C20 a C34) : juste sous les 74HC165.
- C15 et C16 : a 2 mm de la broche de la STM32.
- J5 = grand ecran, J10 = bouton I/O, J11 = deux entrees libres, J16 = touches F1 a F4. Le fusible s'appelle FU1. Contour, trous et position des connecteurs inchanges.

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
- Les 10 condensateurs de 100 nF et les 10 de 47 nF du kit sont tous utilises : aucune reserve, prendre un sachet de plus.
- Condensateurs ceramiques : pas de 2,54 mm (le plus courant pour ces kits, non confirme sur le tien). Presenter un condensateur sur le gabarit avant de commander. Ils n'ont pas de sens.
- Condensateurs chimiques C1 a C4 : patte longue (+) dans la pastille carree, cote marque +. La bande claire du boitier est le moins, cote plein du cercle imprime. Monte a l'envers sur le 24 V, C1 peut eclater.
- Diodes : l'anneau du composant cote K.
- C33 et C34 ne servent que si E14 et E15 sont utilisees, C24 et C25 que si L1 et L2 le sont.

A acheter : 2x 74HC165N, 74AHCT125N, ULN2003AN, LD1117V33 (TO-220), R-78B5.0-2.0, P6KE30A, fusible rearmable 0,75 A / 60 V, 2x reseau 10k SIP-9 (4609X-101-103LF), supports DIP, barrettes, borniers et connecteurs XH.

## Touches F1 a F4
Quatre poussoirs simples (NO, sans verrouillage) sur J16, avec un seul fil commun sur COM. Leur fonction est decidee par le firmware et affichee au-dessus de chaque touche. A la mise en route, apres une coupure USB et apres un arret d'urgence, aucune fonction ne doit rester active : il faut un nouvel appui.

## Bouton I/O (2NO)
Un seul double bouton, sur J10 : fil commun sur COM, contact du vert sur I, contact du rouge sur O. Au repos les deux contacts sont ouverts. Le firmware memorise le dernier appui et revient sur O au demarrage, apres une coupure USB et apres un arret d'urgence. O gagne si les deux sont enfonces.

## Entrees libres
L1 et L2 (J11), E14 et E15 (J16). Prevues pour le bouton « maintenir pour bouger un axe » et pour un vrai contact Y du selecteur.

## Grand ecran
Waveshare 3.5inch Capacitive Touch LCD (ST7796S, 320 x 480). Son connecteur a 15 broches dans un autre ordre que J5 : cabler par NOM. Module vers J5 : VCC vers VCC, GND vers GND, MOSI vers MOSI, SCLK vers SCK, LCD_CS vers CS, LCD_DC vers DC, LCD_RST vers RST, LCD_BL vers BL. Laisser 3V3, MISO, SD_CS et les quatre broches TP (tactile) non branches. L'ecran 2,8 pouces d'origine marche aussi sur J5.

## Selecteur d'axe
Y = aucun contact ferme : un fil coupe sur J9 se lit donc comme Y. Pour l'eviter, donner un contact a Y et le lire sur L1 (J11), puis bloquer le jog si un seul des trois n'est pas actif.

## Brochage STM32
Inchange (deja valide dans le firmware) : moteur A8/B13/A9/B14/A10/B15, DIAG B12, codeur B3/B4/B10, ecran rond A5/A7/A4/B0/B1.

| Broche | Usage | Changement dans le firmware |
|---|---|---|
| B6, B7 | Molette A, B | TIM2 (A0/A1) devient TIM4 CH1/CH2. A0/A1 ne supportent que 3,6 V |
| C6, B5, C13 | 74HC165 : horloge, /PL, donnee | Nouveau. Ne plus piloter C6 comme LED temoin |
| A0 | Donnee anneau LED | Nouveau, TIM2 CH1 + DMA |
| A1, A3, A15, B9 | Voyants V1 a V4 | Nouveau, sorties actives a 1 |
| C4, B2 | Grand ecran : CS, retroeclairage | Nouveau, SCK/MOSI/DC/RST partages |
| A6 | Retroeclairage ecran rond | Nouveau |
| A2 | Potentiometre | Nouveau, ADC |
| B11 | Courant moteur (shunt 0,12 ohm) | Facultatif, ADC |
| C10, C11 | Liaison UART4 vers une 2e STM32 | Reserve |

Ordre de lecture des 74HC165, premier bit sorti en premier : BP2, BP1, L2, L1, IO_O, IO_I, SEL_Z, SEL_X, puis toujours 0, E15, E14, F4, F3, F2, F1, BP3. Contact ferme = 0. Le 9e bit, toujours a 0, permet de verifier la lecture.

## Premiere mise sous tension
0. Mettre des lunettes (un condensateur a l'envers peut eclater). Prevoir un fusible 1 A temporise sur le +24 V cote armoire : FU1 ne protege pas le cable.
1. Sans WeAct, TMC6300 ni ecrans : amener 24 V avec une alim limitee a 200 mA. Mesurer +24V, puis +5V (5,0 V), puis 5V MCU (environ 4,7 V), puis 3V3 LCD (3,3 V).
2. Couper, mettre la WeAct, verifier 3V3. Puis le TMC6300 et le moteur, puis les ecrans.
3. JP1 reste ouvert en usage normal. Ferme, il alimente tout par l'USB, pour des essais sans 24 V et a courant moteur reduit.
4. JP2 sur 5V pour la molette 5 V. En cas de doute, commencer sur 3V3 comme aujourd'hui.

## Limites
- Rien n'a ete fabrique ni essaye. Verifie par calcul : regles de dessin KiCad (0 erreur electrique, 0 piste manquante) et concordance schema/carte.
- Des petits composants sont volontairement places sous la carte WeAct, qui est surelevee par ses barrettes femelles. Les coucher si besoin : il reste environ 11 mm.
- L'arret d'urgence ne passe pas par cette carte. Seul son voyant (V4) s'y branche. Son contact doit etre cable a une entree que LinuxCNC lit reellement.
- L'anneau de 24 LED peut depasser 1 A en blanc plein : limiter a environ 0,3 A dans le firmware.
"""
open(O+"LISEZMOI.md","w").write(md)
