# Indice de vie artificielle : seuils, version 1

*Statut : **FIGÉ le 27 décembre 2026.** Rédigé le 6 décembre 2026, validé par l'auteur le 6 décembre 2026, figé le 27 décembre 2026 (empreinte SHA-256 du fichier anglais inscrite dans `calcul_indice.py` et dans le dépôt Zenodo). Aucune valeur de l'indice n'avait été calculée avant ce jour ; le premier calcul est prévu le dimanche 3 janvier 2027. La version anglaise (`seuils-v1.en.md`) fait référence ; ce fichier en est une traduction fidèle.*

Grille : `documentation/grille-criteres-v2.md` (version 2, 19 octobre 2026). Ce fichier n'ajoute que ce que la version 2 annonçait : le seuil chiffré de chaque test, écrit avant le premier calcul.

## 1. Règles générales

| Règle | Valeur |
|---|---|
| Jour de calcul | Chaque dimanche (date UTC). Premier calcul : dimanche 3 janvier 2027 au plus tôt. |
| Données lues | Uniquement les fichiers quotidiens publics `donnees/ere-001/quotidien/AAAA-MM-JJ.json`. Rien du firmware. |
| Fenêtre | Les 28 jours qui précèdent le jour de calcul (dimanche exclu). Les tests 02 et 06 (événements rares) lisent tous les fichiers quotidiens depuis le 15 octobre 2026. |
| Jour valide | Au moins 20 heures sur 24. Moins de 21 jours valides dans la fenêtre : pas de calcul cette semaine-là (écrit « non calculé », jamais estimé). |
| Statistiques | Témoins par permutation ou par décalage circulaire, 2 000 tirages, graine fixe 20270103, seuil p < 0,05 (unilatéral). |
| Batterie d'entrées | 64 vecteurs de 9 valeurs tirées uniformément dans [0, 1] avec la graine ci-dessus. Un cerveau n'est comparé à lui-même ou aux autres que par ses sorties sur cette batterie (règle 2 de la grille). Sorties : couche cachée tanh, sortie sigmoïde ; « oui » quand une sortie dépasse 0,5. |
| Points | Présent 1, partiel 0,5, absent 0, pas encore mesurable 0 (affiché comme tel, jamais « absent »). Indice = somme ÷ 18, arrondi au pour-cent le plus proche. |
| Publication | `indice/AAAA-MM-JJ.json` (valeur, statut et mesures de chaque critère, versions de la grille, des seuils et du script, SHA-256 de chaque fichier lu) et une copie dans `indice/actuel.json`. Un fichier publié n'est jamais réécrit ; une erreur va au journal des corrections scientifiques. |
| Étude 02 | Les données à partir du 9 janvier 2027 sont la période de test de l'étude 02 (pré-enregistrement 10.5281/zenodo.23418066). Le script refuse de les lire tant que les hypothèses de l'étude 02 ne sont pas inscrites comme figées (avant le 9 janvier 2027). |

## 2. Critère par critère

« Données seules » : la grille demande un témoin que les données publiques ne fournissent pas (simulateur ou constantes programmées). Tant que ce témoin n'est pas publié, le critère vaut au plus 0,5.

| N° | Test sur les données | Présent (1) | Partiel (0,5) | Sinon |
|---|---|---|---|---|
| 01 | (a) écart-type médian de la satisfaction des citoyens d'une même région (échelle 0-255) ; (b) corrélation de Spearman médiane des rangs de satisfaction entre le jour J et J+7, dans chaque région ; (c) aucun couple de citoyens aux poids identiques le dernier jour (au moins 100 citoyens avec poids). | a ≥ 15, b ≥ 0,5 et c | 2 sur 3 | absent |
| 02 | Pour chaque tempête ou épidémie régionale (événement `n`, `sous` 0 ou 2) : peur moyenne des 6 h après moins les 6 h avant, dans la région touchée, moins la moyenne des autres régions. Témoin : permutation au hasard de la région touchée. Au moins 3 événements. | différence > 0 et p < 0,05 | — | absent ; moins de 3 événements : pas encore mesurable |
| 03 | Corrélation de Spearman horaire entre colère et rebelles, par région, médiane sur les régions (au moins 3 régions avec 14 jours). Témoin : décalage circulaire de la série des rebelles d'au moins 48 h. La censure est rapportée, pas notée. | ρ ≥ 0,3 et p < 0,05 | ρ > 0 et p < 0,05 | absent |
| 04 | Données seules. Changement des réponses de chaque citoyen à la batterie entre le premier jour de la fenêtre et 7 jours plus tard (changement moyen ≥ 0,02) ; est-il encore là 7 jours après ? Corrélation de Pearson entre le changement à 7 jours et celui à 14 jours, médiane sur les citoyens (au moins 10 citoyens). | demande le témoin « état remis à zéro » du simulateur | médiane ≥ 0,5 | absent |
| 05 | Données seules. Changement des réponses à la batterie entre le premier et le dernier jour de la fenêtre (écart absolu moyen). | demande le témoin « sans apprentissage » du simulateur | au moins la moitié des citoyens a changé de ≥ 0,05 | absent |
| 06 | Données seules. Après chaque tempête ou épidémie régionale : la satisfaction de la région revient-elle dans sa plage habituelle (moyenne ± 2 écarts-types des 48 h d'avant) en 72 h ? Au moins 3 chocs. | demande la comparaison avec les constantes programmées | au moins 2/3 des chocs | absent ; moins de 3 chocs : pas encore mesurable |
| 07 | Lecture du code. | — | — | pas encore mesurable jusqu'à la publication du firmware |
| 08 | Corrélation partielle entre la colère d'une région à t+1 et la colère moyenne des autres régions à t, sa propre colère à t retirée ; médiane sur les régions. Témoin : décalage circulaire de la série des autres d'au moins 48 h. Plafond de la grille 0,5. | — | coefficient > 0 et p < 0,05 | absent |
| 09 | (a) plus longue suite de jours consécutifs où une même idée reste commune (≥ 5 régions) ; accord diffusé moyen (régions d'accord ÷ 6). Plafond de la grille 0,5. | — | suite ≥ 7 jours et accord ≥ 0,6 | absent |
| 10 | (a) Mots apparus dans la fenêtre dans moins de 5 régions : part de ceux qui atteignent au moins 5 lexiques régionaux sur 6 en 7 jours (au moins 3 nouveaux mots). Plafond de la grille 0,5. | — | part ≥ 0,5 | absent ; moins de 3 mots : pas encore mesurable |
| 11-14 | Pas de naissances dans la conception actuelle. | — | — | pas encore mesurable (MAJ 5) |
| 15 | Changement moyen des réponses à la batterie par région sur la fenêtre ; nombre de régions dont le changement va dans le même sens que la moyenne nationale (corrélation positive) ; taille du changement national. Plafond de la grille 0,5. | — | ≥ 4 régions sur 6 et changement moyen ≥ 0,025 | absent |
| 16-17 | Aucun mécanisme dans la conception actuelle. | — | — | pas encore mesurable (phase 3) |
| 18 | Dernier jour : couples de citoyens d'une même région dont les décisions « oui/non » diffèrent sur au moins 10 % des sorties de la batterie. | ≥ 90 % des couples | ≥ 50 % | absent |

## 3. Ce que ces seuils permettent au plus

Calculé à partir du tableau, ce n'est pas un résultat : critères 01, 02, 03, 18 jusqu'à 1 point chacun (4) ; critères 04, 05, 06, 08, 09, 10, 15 jusqu'à 0,5 chacun (3,5) ; les sept autres valent 0. Indice le plus haut possible avec la conception actuelle : **7,5 / 18 = 42 %**.

La grille annonçait 10 / 18 (56 %) avec le firmware 0.8. L'écart de 2,5 points s'explique : 04, 05 et 06 demandent un témoin hors des données publiques (1,5 point) et 07 demande le code du firmware (1 point). Rien n'est supposé en leur faveur.

## 4. Limites connues

- Un seul pays : citoyens et régions ne sont pas des expériences indépendantes.
- Plusieurs effets viennent de règles programmées ; les critères « données seules » le disent et restent à 0,5.
- La batterie est faite d'entrées synthétiques dans [0, 1] ; elle compare les cerveaux entre eux, elle ne rejoue pas les vraies heures du pays.
- L'indice mesure une proximité avec notre grille. Il ne dit pas que les Waïnas sont vivants ou conscients.

## 5. Qui a fait quoi

Idée de l'indice, choix de la grille et décision de figer : Bran Brière. Rédaction des seuils, script et traduction : Claude (Anthropic), déclaré comme outil d'écriture et de code.
