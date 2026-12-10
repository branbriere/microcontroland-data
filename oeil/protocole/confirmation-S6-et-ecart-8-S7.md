# Œil — confirmation de S6, et hypothèse de secours S7 (écart n° 8), fixées d'avance

Rédigé le 8 décembre 2026 vers 8 h 35 (heure française), **avant** le tirage de confirmation et avant toute mesure S7.

## Décision
Bran, 08/12/2026 à 8 h 26 : « fais le tirage et éteins l'ordinateur 30 minutes après […] si jamais le résultat ne donne pas la solution attendue, n'éteins pas et relance et teste une autre hypothèse, puis éteins le PC ». Choix de l'hypothèse de secours et rédaction : Claude.

## 1. Tirage de confirmation S6
- Même méthode que le tirage concluant du 07/12 (`nist-s6-2026-12-07-2022.jsonl`) : S6 (écart n° 7), même firmware 0.3.2 déjà sur la carte (pas de nouveau téléversement), même montage (06/12), gain 20, pose 300.
- Tirage neuf de 1 024 blocs ; même critère que le 30/11 (`analyse_nuit.py`).
- **S6 sera dit « validé » (premier contrôle) seulement si ce tirage est lui aussi concluant.** S'il ne l'est pas, S6 n'est pas validé (1 réussite sur 2), et on passe au plan B.

## 2. Plan B, seulement si la confirmation n'est pas concluante : S7 (écart n° 8)
- Hypothèse : les liens restants viennent du léger lien de bruit entre les deux pixels d'un même couple et entre couples proches (pixels à 8 px). S7 éloigne les deux pixels de chaque couple à **16 px** (couples disjoints sur la grille 1 ligne sur 2, colonnes 0-16, 32-48, …, 128-144 : 5 couples par ligne, 300 par paire d'images) et parcourt ces 300 couples dans l'ordre (k × 283) mod 300 (deux couples séparés de 1 à 32 rangs : au moins 16 px). Bit = (A_i − B_i) > (A_j − B_j), égalité sautée, pixels utiles. Débit environ 2 fois plus faible que S6.
- Firmware 0.3.3 (commande `flux7` ; il rétablit aussi `flux4`), téléversé automatiquement sur la XIAO seulement après vérification de son adresse MAC.
- Tirage neuf de 1 024 blocs, même critère du 30/11. Concluant ou non, le résultat est rapporté tel quel ; aucune autre hypothèse n'est lancée ensuite.

## 3. Arrêt du PC
Après le dernier tirage et son analyse : arrêt programmé 30 minutes plus tard (annulable par `shutdown /a`), le PC étant gardé éveillé jusque-là.

## Limites
- Le plan B est choisi sans données nouvelles, d'après les diagnostics du 06/12 ; il porte le nombre de méthodes essayées à 8.
- Premier contrôle seulement, pas une batterie NIST SP 800-22.
