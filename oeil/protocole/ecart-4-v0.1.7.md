# Œil à détection quantique — écart au protocole n° 4 (v0.1.7)

Rédigé le 29 novembre 2026 vers 15 h 30 (heure française), **avant** toute mesure faite avec la v0.1.7.

## Décision
Bran, 29/11/2026 à 15 h 12 : « on continue avec ton idée, tu peux même tester plusieurs hypothèses pour trouver la meilleure solution à garder ». Après l'échec de l'exploration de l'écart n° 3, Claude poursuit dans ce cadre. Hypothèses, règle de choix et rédaction : Claude.

## Constat qui motive l'écart
Exploration de l'écart n° 3 (29/11, 15 h 15, `releve-2026-11-29-1515.jsonl`) : aucune variante OK. Même avec des pixels éloignés (V1), corrélation +0,21 ; proportion de 1 variable d'une série à l'autre (53,5 % en V0 contre 49,9 % à 15 h 06). Hypothèse : une petite variation globale de lumière entre les deux images d'une paire pousse tous les bits de la paire du même côté (le bruit fait moins d'un niveau de gris). V2 et V3 étaient en outre faussées : après la correction de ligne, les pixels de différence nulle n'étaient plus sautés.

## Hypothèses testées (commande `d V N`)
Base commune : comparaison A > B → 1, A < B → 0, égalité ou pixel non utile (0 ou ≥ 250) → sauté, comme dans l'écart n° 2. Puis **débiaisage de von Neumann à l'intérieur de chaque paire d'images** : les bits de comparaison sont pris deux par deux (jamais à cheval sur deux paires d'images) ; 10 → 1, 01 → 0, 00 et 11 jetés. Un biais commun aux deux bits d'un couple s'annule exactement.
- **V4** — couples de bits successifs dans l'ordre de lecture, tous les pixels.
- **V5** — couples de bits successifs, pixels espacés (1 sur 8 dans la ligne, 1 ligne sur 2).
- **V6** — couples formés du pixel i et du pixel i + 9 600 (même colonne, 60 lignes plus bas), pour i dans la moitié haute de l'image.
SHA-256 de 8 192 bits (après von Neumann) par bloc ; `brut64` = 512 premiers bits du bloc, après von Neumann et avant SHA-256. Ces bits « bruts » sont ceux qui sont testés.

## Déroulé et règle de choix (fixés d'avance, comme pour l'écart n° 3)
1. **Exploration** : gain 20, pose 300, montage du 29/11 à 14 h 44 ; 32 blocs pour chaque variante V4, V5, V6, dans cet ordre.
2. **Choix** : parmi les variantes « OK » dans releve.py 0.4 (|z proportion| < 3, |z séries| < 3, |corrélation| < 3/√n), celle qui a le plus fort débit de bits bruts par seconde. Si aucune n'est OK : échec, pas de confirmation.
3. **Confirmation**, sur données neuves : la variante choisie seule, 64 blocs. **Réussite de l'écart n° 4** si ses bits bruts sont « OK ».

## Limites à déclarer
- C'est la deuxième série d'hypothèses de la journée (7 variantes au total depuis l'écart n° 2) : seule la confirmation sur données neuves permet de conclure.
- Von Neumann suppose que les deux bits d'un couple sont indépendants une fois le biais commun retiré ; si ce n'est pas le cas, le test de corrélation doit le montrer.
- Premier contrôle seulement, pas une certification.
