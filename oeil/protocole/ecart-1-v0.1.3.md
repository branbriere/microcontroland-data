# Œil à détection quantique — écart au protocole n° 1 (v0.1.3)

Rédigé le 27 novembre 2026 vers 9 h 15 (heure française), **avant** toute mesure faite avec la v0.1.3.

## Décision
Bran, 27/11/2026 à 9 h 08, à la question « veux-tu que je prépare la v0.1.3 ? » : « la meilleure solution ». Choix de la solution et rédaction : Claude.

## Constat qui motive l'écart
Relevés du 27/11 à 9 h (boîtier v0.2, 2 diffuseurs, LED surélevée, 470 Ω, v0.1.2) : le critère fixé d'avance (droite variance-moyenne, R² ≥ 0,95, sur les poses à moins de 100 pixels saturés et de moyenne entre 10 et 240) ne peut pas être évalué : 2 poses conformes seulement aux gains 20 et 8. Une zone de l'image sature dès une moyenne d'environ 17, malgré deux diffuseurs.

## Ce qui change
1. **Calcul hors pixels saturés.** Pour chaque pose, la carte calcule en plus la moyenne et la variance sur les seuls pixels « utiles » : ceux qui ne valent ni 0 ni plus de 249 sur les deux images. Nouveaux champs : `moyenne_u`, `variance_u`, `utiles` (nombre de pixels utiles sur 19 200).
2. **Poses intermédiaires.** Liste des poses : 20, 30, 40, 60, 80, 100, 120, 160, 200, 250, 300, 450, 650, 900, 1200 (au lieu de 10 poses).
3. **Analyse (releve.py 0.2).** Nouveau critère, en plus de l'ancien : droite `variance_u` en fonction de `moyenne_u`, sur les poses où `utiles` ≥ 9 600 (la moitié de l'image) et 10 < `moyenne_u` < 240, avec au moins 5 poses ; réussite si R² ≥ 0,95 **et** pente > 0.

## Ce qui ne change pas
- Les champs d'origine (`moyenne`, `variance`, `satures`) restent calculés comme avant : l'ancien critère reste lisible et comparable.
- Les commandes `b` et `r`, le blanchiment, le format .jsonl brut.
- Les relevés déjà faits (16 au 27/11) : jamais retouchés.

## Limites à déclarer
- La pente positive est ajoutée au critère après que des données exploratoires ont été vues (R² 0,94 à 0,99 sur les relevés du 22 et du 27/11) : ce n'est pas une prédiction aveugle.
- Écarter les pixels saturés ou noirs choisit les pixels sur leur valeur : les pixels proches des seuils restent, ce qui peut tasser un peu la variance aux fortes moyennes.
