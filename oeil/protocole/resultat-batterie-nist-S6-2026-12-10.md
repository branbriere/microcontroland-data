# Résultat de la batterie NIST sur l'Œil, méthode S6 (analyse du 10/12/2026, 21 h 55)

Relevé : nist-s6-batterie-2026-12-08-2237.jsonl (tirage du 08/12 à 22 h 37 au 09/12 à 17 h 17, firmware 0.4.1), 12 288 blocs S6,
100 663 296 bits bruts, SHA-256 d2fc1f4362842efa6a3453f6fb5c27a128797f595884f63ce011054f15c0684a (vérifiée le 10/12).
Contrôles de départ et de fin : ok (R² 0,903 et 0,975).
Outil : nist_sts_py.py (validé 16/16, voir CRITERE-BATTERIE-NIST-2026-12-08.md), 100 flux de 1 000 000 bits. Rapport : rapport-s6-batterie-2026-12-08.txt.

## Résultat : CONCLUANT selon le critère fixé le 08/12
- 188 lignes réussies sur 188 (le hasard du PC en avait 187 sur 188, deux fois).
- Aucune ligne en échec d'uniformité ; proportion la plus basse 96/100 (minimum admis 96) sur 4 des 148 gabarits.
- Excursions aléatoires : 59 flux applicables sur 100 (normal).

## Réserve à garder
- Fréquence par bloc (M = 128) : uniformité 0,000216, juste au-dessus du seuil 0,0001 (le hasard du PC ne descend pas sous 0,0028).
  Les p-valeurs sont trop souvent hautes (40 sur 100 au-dessus de 0,8 au lieu d'environ 20) : les blocs de 128 bits sont un peu TROP
  équilibrés. C'est cohérent avec les décalages 2 et 6 négatifs des tirages du 07 et du 08/12 (légère anticorrélation entre bits proches).
  Pas un échec, mais la même trace vue par un troisième test.
- Les bits blanchis (SHA-256) de la loterie ne sont pas concernés par cette réserve.

## Complément du 10/12/2026, 22 h 30 : notre propre test sur les 100 Mbit (analyse non fixée d'avance)
`analyse_nuit.py` (critère du 30/11, prévu pour 8 Mbit) passé sur les 100 663 296 bits du même relevé
(nist-s6-batterie-2026-12-08-2237.jsonl.analyse.txt) : proportion OK (z +0,33), séries OK (z −2,16), mais
corrélations aux décalages 2 à 6 nettement négatives (−10,41 ; −7,63 ; −7,38 ; −9,95 ; −6,25 σ), décalages 14 à 16
positifs (+2,61 ; +3,42 ; +5,89) et χ² des octets 456. Les bits bruts S6 ont donc une petite structure RÉELLE :
une anticorrélation d'environ −0,001 entre bits proches (calcul : 10 / √100 000 000). Elle était déjà là à −3 σ sur 8 Mbit
(décalages 2 et 6, tirages du 07 et du 08/12), ce qui correspond (×√12 ≈ 3,5). La batterie NIST, qui travaille par séquences
de 1 Mbit, ne la voit que par la fréquence par bloc.
Conséquence : on ne peut pas écrire « bits bruts S6 sans défaut ». On peut écrire : bits bruts S6 conformes à la batterie
NIST sur 100 Mbit, avec une faible anticorrélation entre bits proches (environ −0,001) mesurable sur 100 Mbit.
Pour les bits blanchis (SHA-256 de 8 192 bits bruts → 256 bits), une corrélation de cet ordre ne retire presque rien
à l'entropie disponible : la loterie n'est pas touchée.
- Ce n'est pas assess.exe lui-même (bloqué par Smart App Control).
