# Œil à détection quantique — critère du second tirage long

Rédigé le 30 novembre 2026 vers 19 h 47 (heure française), **avant** le second tirage long.

## Décision
Bran, 30/11/2026 à 8 h 09 : on refait le test ce soir ; si ce n'est pas concluant, nouveau chapeau (LED en transversal, plaque acrylique transparente éclairée par la tranche, diffuseurs gardés, base inchangée). Critère et rédaction : Claude.

## Constat
Premier tirage long (29-30/11, `nist-v5-2026-11-29-2212.jsonl`, 8 388 608 bits bruts V5) : séries z +11,79, corrélation entre bits voisins −11,79 σ, décalage 4 à −3,85 σ, χ² des octets 381. Échec, cause inconnue. Ce relevé reste publié dans le bilan, quel que soit le second résultat.

## Réglages
Rien ne change dans la méthode : firmware v0.2.0, gain 20, pose 300, 470 Ω, boîtier v0.3 avec 3 diffuseurs, variante V5, 1 024 blocs complets par `flux`, un contrôle avant et un après. L'Œil a été débranché vers 7 h 50 le 30/11 puis sera rebranché. Tout autre changement devra être noté ici avant le départ.

## Critère (`analyse_nuit.py`, sur tous les bits bruts)
**Concluant** seulement si tout est vrai :
1. 1 024 blocs complets (8 388 608 bits) ;
2. proportion de 1 : |z| < 3 ;
3. séries : |z| < 3 ;
4. corrélations aux décalages 1 à 16 : |z| < 4 pour chacune ;
5. χ² des octets entre 187 et 323 (255 ± 3 écarts-types).

Sinon : **pas concluant**. Un tirage interrompu est incomplet : il est déclaré et gardé, sans conclusion.

## Limites à déclarer
- Les points 4 (décalages 2 à 16) et 5 ont été fixés après avoir vu le premier relevé.
- C'est un second essai : même concluant, il n'efface pas l'échec du premier. Les deux seraient en désaccord, et il faudrait comprendre pourquoi avant de dire les bits bruts validés.
- Ce n'est pas la batterie NIST SP 800-22. Les bits blanchis ne sont pas testés ici.
