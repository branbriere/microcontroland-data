# Œil à détection quantique — écart au protocole n° 2 (v0.1.5)

Rédigé le 29 novembre 2026 vers 15 h 05 (heure française), **avant** toute mesure faite avec la v0.1.5.

## Décision
Proposition de Claude (29/11, 14 h 54) : tirer les bits par comparaison de deux images. Bran, 29/11/2026 à 15 h 04 : « ok on lance ».

## Constat qui motive l'écart
Montage retenu le 29/11 à 14 h 44 (boîtier v0.3, 3 diffuseurs, LED rouge + 470 Ω, gain 20) : le critère du bruit de grenaille (écart n° 1) est atteint (R² 0,986), mais les bits bruts de la commande `b` (bit de poids faible de chaque pixel) restent corrélés (séries z −13,8). Cause probable : le bruit fait moins d'un niveau de gris (écart-type ≈ 0,45), donc le bit faible dépend surtout de la luminosité du pixel, pas du bruit.

## Ce qui change
1. **Nouvelle commande `d`** (la commande `b` reste inchangée, pour comparer) : LED allumée, pose `poseBits` ; on prend deux images successives A et B ; pour chaque pixel utile (ni 0 ni ≥ 250 sur les deux images), dans l'ordre de lecture : A > B → bit 1, A < B → bit 0, égalité → pixel sauté. Puis une nouvelle paire d'images, et ainsi de suite.
2. Comme pour `b` : 64 blocs ; chaque bloc = 8 192 bits bruts → SHA-256 → 256 bits ; ligne `{"t":"d", ...}` avec `bits` (blanchis) et `brut64` (512 premiers bits bruts du bloc). Champ en plus : `paires` (nombre de paires d'images utilisées pour le bloc).
3. **Analyse (releve.py 0.3)** : mêmes tests que pour `b` (proportion de 1, séries, corrélation entre bits voisins, χ² des octets) appliqués aux bits bruts de `d`.

## Critère fixé d'avance
- Réglage : gain 20, pose 300 (`poseBits` par défaut), montage de 14 h 44, une série `d` de 64 blocs.
- **Réussite** si releve.py 0.3 affiche « OK » pour les bits bruts de `d` : |z proportion| < 3, |z séries| < 3 et |corrélation| < 3/√n (n = 32 768 bits bruts examinés).
- Échec sinon. Un échec n'efface rien : la commande `b` et les relevés précédents restent.

## Limites à déclarer
- Une variation globale de lumière entre A et B (LED, alimentation) pousserait tous les bits d'une paire du même côté : ce biais est justement ce que le test de proportion et de séries doit révéler.
- Des pixels voisins peuvent avoir un bruit corrélé (traitement du capteur) : le test de corrélation entre bits voisins doit le révéler.
- Ces tests sont un premier contrôle, pas une certification (NIST SP 800-22 ou dieharder sur plusieurs Mo pour cela).
