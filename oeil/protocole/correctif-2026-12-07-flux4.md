# Œil — correctif du 7 décembre 2026 (vers 20 h 35) : le tirage « S4 » de la nuit du 6 au 7/12 était en réalité un tirage V5

Rédigé **avant** la fin et l'analyse du tirage S6 en cours (lancé à 20 h 22).

## Ce qui s'est passé
En ajoutant la commande `flux5` au firmware 0.3.1 (06/12 vers 10 h 50), j'ai (Claude) cassé par erreur la ligne de la commande `flux4` : elle s'est retrouvée dans un commentaire. Avec 0.3.1 et 0.3.2, la commande `flux4` ne lance donc plus S4 : elle tombe sur la commande `flux` (V5).

## Preuves
- Les blocs du relevé `nist-s4-montage2-2026-12-06-2130.jsonl` n'ont **pas** de champ `"src"` (S4, S5 et S6 l'écrivent ; V5 non).
- 109,7 paires d'images par bloc en moyenne, comme V5 (108,4 les 29/11 et 05/12), contre 28 pour S4 (06/12 matin, firmware 0.3.0) et 29 pour S6 ce soir sur le même montage.
- Le résultat est celui des deux tirages V5 : décalage 1 à −11,08 σ (−11,79 et −11,77 avant), χ² 381 (381 et 372 avant).
- Le fichier interrompu `nist-s4-montage2-2026-12-06-1942-interrompu.jsonl` est touché de la même façon.

## Conséquences
- Ces deux relevés sont des tirages **V5** sur le montage du 06/12 (LED neuve, 2 diffuseurs) : ils montrent que le défaut de V5 est le même avec ce montage. Leurs noms de fichier (« s4 ») sont trompeurs ; ils ne sont pas renommés, ce correctif fait foi.
- Mon interprétation du 07/12 (« seul le décalage 1 échoue avec S4 sur le nouveau montage ») était **fausse** : S4 n'a pas encore été mesuré sur ce montage.
- L'écart n° 7 (S6 = S4 en ordre mélangé) s'appuyait sur cette mauvaise lecture. S6 reste une mesure valable en soi (les blocs S6 portent bien `"src":"S6"`, 29 paires par bloc), et le critère fixé d'avance ne change pas ; mais si S6 échoue, cela ne dira pas si S4 seul aurait échoué.
- La commande `flux6` (S6) n'est pas touchée. Le firmware sera corrigé (ligne `flux4` rétablie) après le tirage en cours.
