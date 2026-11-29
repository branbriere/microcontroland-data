# Œil à détection quantique — écart au protocole n° 3 (v0.1.6)

Rédigé le 29 novembre 2026 vers 15 h 15 (heure française), **avant** toute mesure faite avec la v0.1.6.

## Décision
Bran, 29/11/2026 à 15 h 12 : « on continue avec ton idée, tu peux même tester plusieurs hypothèses pour trouver la meilleure solution à garder ». Hypothèses, règle de choix et rédaction : Claude.

## Constat qui motive l'écart
Écart n° 2 (29/11, 15 h 06, `releve-2026-11-29-1506.jsonl`) : les bits par comparaison de deux images ne sont plus biaisés (49,91 % de 1) mais les bits voisins sont corrélés (+0,25 ; séries z −45). Hypothèse : un bruit commun à une ligne du capteur, et/ou un mélange de pixels voisins par la réduction d'image.

## Hypothèses testées (commande `d V N` : variante V, N blocs)
- **V0** — témoin : la comparaison de l'écart n° 2, inchangée.
- **V1 — pixels espacés** : seulement 1 pixel sur 8 dans chaque ligne, et 1 ligne sur 2.
- **V2 — correction de ligne** : pour chaque ligne, on retire à chaque différence (A − B) la différence moyenne de la ligne (pixels utiles), puis bit = 1 si le reste > 0, 0 s'il est < 0, sauté s'il est nul.
- **V3 — les deux** : correction de ligne + 1 pixel sur 4 dans chaque ligne, 1 ligne sur 2.
Tout le reste est celui de l'écart n° 2 : pixels utiles (ni 0 ni ≥ 250), égalités sautées, SHA-256 de 8 192 bits bruts par bloc, `brut64` = 512 premiers bits bruts de chaque bloc. Ligne `{"t":"d", "var": V, ...}`.

## Déroulé et règle de choix (fixés d'avance)
1. **Exploration** : gain 20, pose 300, montage du 29/11 à 14 h 44 ; une série de 32 blocs pour chaque variante V0 à V3 (16 384 bits bruts examinés par variante), dans cet ordre.
2. **Choix** : parmi les variantes dont les bits bruts sont « OK » dans releve.py 0.4 (|z proportion| < 3, |z séries| < 3, |corrélation| < 3/√n), on garde celle qui produit le plus de bits bruts par seconde. Si aucune n'est OK, on le dit (échec de l'exploration), aucune confirmation n'est lancée.
3. **Confirmation**, sur données neuves : la variante choisie seule, 64 blocs (32 768 bits bruts examinés), mêmes réglages. **Réussite de l'écart n° 3** si ses bits bruts sont « OK ». Seule la confirmation compte pour conclure ; l'exploration ne sert qu'à choisir.

## Limites à déclarer
- Quatre variantes comparées : sans la confirmation sur données neuves, la meilleure pourrait passer par chance (comparaisons multiples).
- V2 et V3 retirent une moyenne par ligne : les restes d'une même ligne ne sont plus tout à fait indépendants (léger lien négatif attendu), ce que le test de corrélation peut montrer.
- Premier contrôle seulement, pas une certification (NIST SP 800-22 ou dieharder sur plusieurs Mo pour cela).
