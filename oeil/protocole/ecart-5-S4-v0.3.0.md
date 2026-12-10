# Œil à détection quantique — écart au protocole n° 5 (méthode S4)

Rédigé le 6 décembre 2026 vers 8 h 30 (heure française), **avant** toute mesure faite avec la méthode S4 dans le firmware.

## Décision
Proposition de Claude (06/12, vers 8 h 20). Bran, 06/12/2026 à 8 h 24 : « oui écart 5 ».

## Constat qui motive l'écart
- Les deux tirages longs de V5 (29-30/11 et 5-6/12, 8 388 608 bits bruts chacun) échouent de la même façon au critère du 30/11 : corrélation de rang 1 −11,8 σ, séries z +11,8, χ² des octets 381 et 372.
- Diagnostics exploratoires du 06/12 (firmware 0.2.0-diag1 et diag2, `diag-comp-2026-12-06.*` et `diag-diff-2026-12-06.*`) : la cause est un **décalage de lumière global entre les deux images d'une paire** (écart-type 0,18 niveau de gris, corrélé à 0,996 avec la différence des moyennes d'image), qui pousse toutes les comparaisons d'une paire du même côté. Le lien entre pixels voisins après retrait de ce décalage est faible (+0,01) et nul à 60 pixels. Une première hypothèse (lien entre pixels voisins comme cause principale) a été réfutée par ces données.
- Essai hors ligne sur les données `diag-diff` (exploratoire) : S4 donne 439 553 bits, proportion z −1,27, rang 1 z +0,90, rang 2 z +1,10, soit 293 bits par paire d'images au lieu de 77 pour V5.

## Méthode S4 (commande `flux4 N`, firmware 0.3.0)
Pour chaque paire d'images A puis B (pose 300, gain 20) : on prend 1 ligne sur 2 et 1 pixel sur 8 dans la ligne (comme V5), et on forme des couples disjoints de deux pixels voisins (colonnes 0-1, 2-3, …, 18-19 de cette grille, soit 10 couples par ligne). Pour chaque couple (i, j), si les quatre valeurs sont utiles (ni 0 ni ≥ 250) : d_i = A_i − B_i, d_j = A_j − B_j ; bit 1 si d_i > d_j, bit 0 si d_i < d_j, couple sauté si égalité. Un décalage commun à toute l'image s'annule dans d_i − d_j. Pas de von Neumann. Bloc = 8 192 bits bruts, écrits en entier (`{"t":"f","src":"S4",...}`).

## Critère fixé d'avance (le même que le 30/11, `analyse_nuit.py`)
Tirage neuf de 1 024 blocs (8 388 608 bits bruts) avec S4, montage et réglages du 05/12 inchangés. **Concluant** seulement si : 1 024 blocs complets ; proportion de 1 |z| < 3 ; séries |z| < 3 ; corrélations aux décalages 1 à 16 toutes |z| < 4 ; χ² des octets entre 187 et 323. Sinon : pas concluant.

## Limites à déclarer
- S4 a été choisie après avoir vu les données de diagnostic (5 façons essayées hors ligne le même jour) : seule la mesure neuve compte pour conclure.
- Le test hors ligne n'avait qu'une puissance juste pour un défaut de la taille de celui de V5 (−0,004).
- Le contrôle `controle` et la commande `tirage` utilisent encore V5 ; ils ne passeront à S4 qu'après un résultat concluant.
- Premier contrôle, pas une batterie NIST SP 800-22.
