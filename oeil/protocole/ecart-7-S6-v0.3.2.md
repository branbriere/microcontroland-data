# Œil à détection quantique — écart au protocole n° 7 (méthode S6 : S4 en ordre mélangé)

Rédigé le 7 décembre 2026 vers 20 h 25 (heure française), **avant** toute mesure faite avec la méthode S6.

## Décision
Proposition de Claude (07/12, vers 20 h 17). Bran, 07/12/2026 à 20 h 19 : « oui vas y et éteins le pc ensuite ».

## Constat qui motive l'écart
Tirage long S4 sur le montage du 06/12 (`MONTAGE-2026-12-06.md` ; `nist-s4-montage2-2026-12-06-2130.jsonl`, SHA-256 7c931127…e6f6e2f1) : pas concluant au critère du 30/11, mais seul le décalage 1 échoue (−11,08 σ) ; décalages 2 à 16 tous sous 4 ; séries z +11,08 et χ² 381 suivent ce même défaut. Hypothèse (non démontrée) : deux bits successifs viennent de couples voisins sur l'image (8 pixels) ; le bruit de pixels voisins garde un faible lien (+0,01, diagnostic du 06/12), ce qui donne une corrélation de rang 1 attendue d'environ −0,004 (observée −0,0038).

## Méthode S6 (commande `flux6 N`, firmware 0.3.2)
Exactement S4 (même grille 1/8, 1 ligne sur 2, mêmes 600 couples disjoints de voisins par paire d'images, mêmes règles : pixels utiles, bit = (A_i − B_i) > (A_j − B_j), égalité sautée), mais les couples sont **parcourus dans un ordre mélangé fixe** : le k-ième couple traité est le couple n° (k × 347) mod 600 (numérotation ligne par ligne, 10 couples par ligne). Le pas 347 a été choisi par calcul (sans regarder de données) pour que deux couples séparés de 1 à 32 rangs soient toujours éloignés d'au moins 25 pixels sur l'image. Blocs de 8 192 bits bruts écrits en entier (`{"t":"f","src":"S6",...}`).

## Critère fixé d'avance (le même que le 30/11, `analyse_nuit.py`)
Tirage neuf de 1 024 blocs (8 388 608 bits bruts) avec S6, montage du 06/12 inchangé (LED neuve, 2 diffuseurs, gain 20, pose 300). **Concluant** seulement si : 1 024 blocs complets ; proportion de 1 |z| < 3 ; séries |z| < 3 ; corrélations aux décalages 1 à 16 toutes |z| < 4 ; χ² des octets entre 187 et 323. Sinon : pas concluant.

## Déroulé
Tirage lancé ce soir ; à la fin, analyse automatique puis arrêt du PC (demandé par Bran). Relevé, empreinte et analyse déposés ensuite dans le projet.

## Limites à déclarer
- C'est le 7e écart au protocole ; S6 vient d'une hypothèse tirée du relevé précédent : seule cette mesure neuve compte.
- Le lien entre pixels à 25 pixels et plus n'a pas été mesuré précisément (nul à 60 pixels le 06/12).
- `controle` et `tirage` restent sur V5. Premier contrôle, pas une batterie NIST SP 800-22.
