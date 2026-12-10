# Œil à détection quantique — écart au protocole n° 6 (méthode S5)

Rédigé le 6 décembre 2026 vers 10 h 55 (heure française), **avant** toute mesure faite avec la méthode S5.

## Décision
Proposition de Claude (06/12, vers 10 h 27). Bran, 06/12/2026 à 10 h 53 : « ok si ça marche pas on change la position de la LED en tranche ».

## Constat qui motive l'écart
- Tirage long S4 (écart n° 5, `nist-s4-2026-12-06-0826.jsonl`) : pas concluant. Le défaut de rang 1 de V5 est corrigé (z +2,53), mais il reste des corrélations positives aux décalages 2 à 8 (jusqu'à +10,73 σ) et un χ² des octets de 338.
- Diagnostic exploratoire n° 3 (`diag-s4-2026-12-06.analyse.txt`) : la lumière varie aussi en proportion d'une image à l'autre (pente β entre paires deux fois plus dispersée que le bruit seul). Avec la tache centrale, deux voisins sur une pente d'éclairage réagissent différemment. Dans les zones en pente (|ΔI| ≥ 8), les bits S4 suivent le sens prédit 51,25 % du temps (z +8,5) ; dans les zones plates, 49,76 %.

## Méthode S5 (commande `flux5 N`, firmware 0.3.1)
Exactement S4 (même grille 1/8 et 1 ligne sur 2, mêmes couples disjoints de voisins, pixels utiles, bit = (A_i − B_i) > (A_j − B_j), égalité sautée), plus une seule règle : le couple n'est gardé que si **|(A_i + B_i) − (A_j + B_j)| ≤ 8**, c'est-à-dire si les deux pixels sont éclairés à peu près pareil (écart d'environ 4 niveaux de gris au plus). La somme A + B ne dit rien du signe de la différence entre les deux pixels (la règle est la même si on échange i et j) : ce choix ne biaise pas le tirage. Blocs de 8 192 bits bruts écrits en entier (`{"t":"f","src":"S5",...}`).

## Critère fixé d'avance (le même que le 30/11, `analyse_nuit.py`)
Tirage neuf de 1 024 blocs (8 388 608 bits bruts) avec S5, montage et réglages inchangés depuis le 05/12. **Concluant** seulement si : 1 024 blocs complets ; proportion de 1 |z| < 3 ; séries |z| < 3 ; corrélations aux décalages 1 à 16 toutes |z| < 4 ; χ² des octets entre 187 et 323. Sinon : pas concluant, et Bran passera à un éclairage par la tranche.

## Limites à déclarer
- Le seuil 8 a été choisi après le diagnostic exploratoire, sans être optimisé sur des données : aucun essai hors ligne de S5 n'a été fait.
- La pente d'éclairage résiduelle sous le seuil peut laisser un effet plus petit.
- Le contrôle `controle` et la commande `tirage` restent sur V5.
- Premier contrôle, pas une batterie NIST SP 800-22.
