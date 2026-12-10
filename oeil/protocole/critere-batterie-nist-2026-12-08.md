# Critère de la batterie NIST pour le tirage S6 long (fixé le 08/12/2026 à 22 h 25, AVANT toute mesure)

Tirage : nist-s6-batterie-2026-12-08-2237*.jsonl (12 288 blocs S6, firmware 0.4.1), départ 22 h 37.
Outil : nist_sts_py.py (réécriture Python de sts 2.1.2, parce que Smart App Control bloque assess.exe), paramètres par défaut de sts,
100 flux de 1 000 000 bits bruts S6 (les 100 premiers millions de bits, dans l'ordre), alpha = 0,01.

## Validation de l'outil (faite avant la mesure)
- 16 valeurs publiées par le NIST (exemples de la section 2 et annexe B, fichier data.e) retrouvées sur 16 (validation-2026-12-08.txt).
- Hasard du PC (os.urandom), deux essais de 100 flux : 187 lignes réussies sur 188 à chaque fois ; l'échec est de justesse (95/100,
  minimum 96) et tombe sur un test différent à chaque fois. C'est attendu : avec 188 lignes, environ 1 échec de justesse est normal.

## Critère
CONCLUANT si toutes ces conditions sont remplies :
1. aucune ligne en échec d'uniformité (P-value(unif.) < 0,0001) ;
2. au plus 3 lignes en échec de proportion sur 188, chacune « de justesse » (au plus 2 flux sous le minimum admis) ;
3. aucun échec sur une famille entière (par exemple les deux lignes de CumulativeSums, ou plus de 2 des 148 gabarits).
Sinon : PAS CONCLUANT, et on regarde quels tests échouent (piste : décalages 2 et 6).

## Ce que ça ne prouve pas
Ce n'est pas assess.exe lui-même. Une confirmation avec le programme officiel (WSL, après le tirage) reste possible.
