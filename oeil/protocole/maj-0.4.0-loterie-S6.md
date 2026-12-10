# Œil — firmware 0.4.0 : la loterie passe de V5 à S6 (8 décembre 2026)

Décision de Bran le 08/12/2026 à 21 h 53 (« je valide S6 »).

## Ce qui change (par rapport à la 0.3.3)
- `controle` : le bloc testé est un bloc S6 (avant : V5). La ligne porte `"src":"S6"`.
- `tirage K M` : les bits blanchis viennent de SHA-256 de blocs S6 neufs (avant : V5). La ligne porte `"src":"S6"` ; le champ `blocsV5` devient `blocs`.
- Rien d'autre : `flux` (V5), `flux4`, `flux5`, `flux6`, `flux7`, gain 20 et pose 300 au démarrage, critères du contrôle, inchangés.

## Vérifications faites avant téléversement
- Compilation : cœur esp32 3.3.12, FQBN esp32:esp32:XIAO_ESP32S3:PSRAM=opi, 384 787 octets (11 %). Binaires dans build-0.4.0.
- Simulation hors ligne du test par bloc de `controle` (proportion, séries, corrélation de rang 1, seuils 3 σ) sur les 2 048 blocs S6 des tirages validés :
  07/12 : 5 refus sur 1 024 (0,49 %) ; 08/12 : 3 refus sur 1 024 (0,29 %). Attendu pour une source parfaite : environ 0,8 %. Le contrôle ne refusera donc presque jamais un bon bloc S6.
- Débit attendu : environ 5,5 s par bloc S6 (contre environ 19 s en V5), soit environ 3,5 fois plus rapide.

## Ce qui reste vrai
- S6 est validé en premier contrôle seulement (pas la batterie NIST officielle). Décalages 2 et 6 négatifs dans les deux tirages.
- Le premier contrôle après une pause échoue souvent de peu sur la lumière (R² 0,84 à 0,88) : relancer `controle` une fois.

## Téléversement du 08/12/2026 (accord de Bran à 21 h 56, « oui fais le »)
- flash-id COM13 : ESP32-S3, 8 Mo de flash, 8 Mo de PSRAM. 0.4.0 téléversé.
- `controle` : ok (R² 0,941), puis un second refusé sur la lumière (R² 0,816, défaut connu), bits ok les deux fois.
- `tirage 6 49` : PLANTAGE (Stack canary, loopTask) : tirage (urne de 4 000 octets sur la pile) + controle + printf débordaient les 8 Ko de pile.
- Correctif 0.4.1 : `urne` et `sortis` en static. Compilé (384 643 octets), binaires build-0.4.1, flash revérifiée, téléversé.
- 0.4.1 : `tirage 6 49` OK du premier coup : contrôle S6 ok (R² 0,985), numéros 38, 12, 41, 45, 34, 42 (tirage d'essai, sans valeur), 1 bloc S6, 5 rejets, environ 10 s en tout.
- La carte est en 0.4.1.

## Procédure (pour un prochain téléversement)
1. `esptool flash-id` sur COM13 : 8 Mo attendus (sinon, ce n'est pas l'Œil : arrêter).
2. Téléverser build-0.4.0, puis `i` (version 0.4.0), `controle` (deux fois si besoin), `tirage 6 49`.
