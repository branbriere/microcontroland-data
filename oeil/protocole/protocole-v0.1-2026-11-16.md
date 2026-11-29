# Œil à détection quantique — mode solo, v0.1 (16/11/2026)

Prototype de niveau 1, HORS de la boîte du pays. Il détecte un hasard d'origine quantique (le bruit de grenaille des photons) ; il ne calcule pas de façon quantique.

## Matériel (déjà chez Bran)
- XIAO ESP32-S3 Sense (caméra branchée), câble USB-C.
- 1 LED (la rouge de 5 mm convient) + 1 résistance de 1 kΩ (garder 2,2 kΩ et 4,7 kΩ pour moins de lumière).
- Le diffuseur circulaire (œil d'Open Duck Mini).
- Boîte noire : boîtier OpenSCAD fait dans un autre fil (version du programme à jour là-bas : v0.1.1). Diffuseur : disque acrylique 30 × 2 mm, film blanc gardé.
- Le laser et le miroir ne servent pas ici.

## Branchement
```
XIAO  D1 (GPIO2) ──[ 1 kΩ ]──►|── GND
                         LED : patte longue (anode) côté résistance, patte courte (cathode) vers GND
```
La LED est commandée par le programme : allumée pour mesurer, éteinte pour le témoin « noir ».

## Disposition dans la boîte (coupe)
```
 [ LED ] ── 1 à 2 cm ── [ diffuseur ] ── 1 à 2 cm ── [ objectif de la caméra ]  ← XIAO
 tout fermé, noir mat à l'intérieur, aucun jour (scotch noir sur les joints si besoin)
```
On ne cherche pas une image nette : seulement une lumière douce et uniforme sur le capteur.

## Programme
1. Arduino IDE : carte « XIAO_ESP32S3 », PSRAM « OPI PSRAM ». Ouvrir `Oeil_Solo/Oeil_Solo.ino`, téléverser.
   Les broches de la caméra sont celles de l'exemple Seeed : à vérifier avec `camera_pins.h` (CAMERA_MODEL_XIAO_ESP32S3) si la caméra ne démarre pas.
   Non compilé de mon côté (pas de cœur ESP32 ici) : la 1re compilation est la tienne.
2. Moniteur série 115200 : `i` doit afficher la version et le numéro du capteur.
3. PC : `pip install pyserial`, puis `python3 releve.py enregistre COM5` (ton port) : enchaîne `p`, `n`, `b`, `r` et écrit `releve-AAAA-MM-JJ-HHMM.jsonl`.
4. `python3 releve.py analyse releve-....jsonl`.

## Ce qu'on attend (critères fixés AVANT l'essai)
- LED allumée : variance = a × moyenne + b, droite qui monte, R² ≥ 0,95. C'est la signature du bruit de grenaille.
- LED éteinte : variance basse et à peu près plate (bruit de lecture seul).
- Bits blanchis et témoin `esp_random` : tous les tests « OK ».
- Bits bruts : ils peuvent échouer, c'est normal (le blanchiment sert à ça). On publie le résultat tel quel.
- Échec = publié comme tel (règle des études). Prochaine étape si OK : plusieurs Mo de bits et la batterie NIST.

## Réglages à faire au premier essai
- Si l'image sature (`satures` élevé) : résistance plus forte (2,2 ou 4,7 kΩ) ou poses plus courtes.
- `pose 300` (par ex.) choisit la pose du mode bits : prendre une pose où la moyenne est entre 80 et 160.

## Relevé brut
Une ligne JSON par mesure, jamais retouchée : `p` et `n` (pose, moyenne, variance, pixels saturés), `b` (256 bits blanchis + 512 bits bruts d'échantillon), `r` (témoin). Prévu plus tard sur le site des données, dans une section à part (CC BY 4.0), échecs compris. [Une demi-phrase retirée le 29/11/2026 avant publication : renvoi à un projet non public.]

## Limites honnêtes
- Le capteur passe par un traitement d'image (ISP) qu'on ne peut pas couper entièrement : la courbe photon dira si le bruit reste dominé par les photons.
- Le bit faible contient aussi du bruit thermique et de lecture. Le blanchiment SHA-256 (32 bits bruts pour 1 bit gardé) est volontairement prudent.
