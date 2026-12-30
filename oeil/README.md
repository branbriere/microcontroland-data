# Œil à détection quantique — niveau 1 (16-29 novembre 2026) et suite jusqu'au 13 décembre 2026

*Version de référence : [README.en.md](README.en.md) (anglais). Section à part du site des données, sans lien avec les données du pays.*

Prototype d'un générateur de hasard physique : une caméra (Seeed XIAO ESP32-S3 Sense, capteur OV3660, image en niveaux de gris 160 × 120) éclairée par une LED à travers des diffuseurs, dans une boîte noire. Le nombre de photons reçus par chaque pixel fluctue : c'est le **bruit de grenaille**, dont la variance croît comme la moyenne. Le montage **mesure** ce bruit et en tire des bits ; il ne calcule rien de façon quantique. Carte autonome, reliée par USB à un PC, hors de la boîte des sept cartes du pays.

**En bref (10 décembre 2026).** Les bits bruts V5 confirmés le 29/11 **échouent** à grande échelle (8,4 Mbit, deux fois). La cause est trouvée : un décalage de lumière global entre les deux images de chaque paire. Après deux autres méthodes en échec (S4, S5), la méthode **S6** passe deux fois notre critère (8,4 Mbit chaque fois), puis la **batterie NIST SP 800-22 sur 100 Mbit de bits bruts (188 lignes sur 188)**. Sur ces mêmes 100 Mbit, notre propre test des corrélations trouve encore une **petite anticorrélation réelle entre bits proches (environ −0,001)**. La loterie de l'Œil utilise maintenant S6, à travers le blanchiment SHA-256. **13/12 :** deux autres tirages de contrôle S6 de 8,4 Mbit (Œil désormais en ligne, radio allumée puis éteinte) **échouent** de peu à notre critère, très probablement à cause de cette même anticorrélation, pas du Wi-Fi. Premiers contrôles seulement, pas une certification.

## Résultat du niveau 1 (29/11/2026 ; premier contrôle, pas une certification)

| Question | Critère fixé d'avance | Résultat | Relevé |
|---|---|---|---|
| Le bruit est-il dominé par les photons ? | droite variance–moyenne, R² ≥ 0,95 et pente > 0, sur ≥ 5 poses à pixels utiles (écart n° 1) | **Atteint** : R² 0,994 (11 poses, 27/11, gain 20) et **R² 0,986** (9 poses, 29/11, montage retenu, gain 20). Non atteint au gain 8 (R² 0,946 et 0,944). | `releve-2026-11-27-0912`, `releve-2026-11-29-1444`, `-0913`, `-1446` |
| Bits bruts du bit faible (`b`) | proportion, séries et corrélation « OK » | **Échec** sur tous les relevés (séries z de −9 à −35) | tous |
| Bits par comparaison d'images (`d`, V0 à V3) | idem | **Échec** (écarts n° 2 et 3) | `-1506`, `-1515` |
| Von Neumann dans chaque paire d'images (V4, V5, V6) | idem ; la variante OK la plus rapide est retenue | Exploration : seule **V5** OK (pixel 1 sur 8, ligne 1 sur 2) | `-1520` |
| Confirmation de V5 sur données neuves | 64 blocs, bits bruts OK | **OK** : 32 768 bits, 50,40 % de 1 (z +1,46), séries z +1,17, corrélation −0,006, χ² des octets 255 (≈ 255 attendu) ; ~460 bits bruts/s, ~14 bits blanchis/s (corrigé le 6/12/2026, voir COR-001). **Pas confirmé à grande échelle : voir plus bas et COR-002.** | `releve-2026-11-29-1534` |
| Bits blanchis (SHA-256) et témoin `esp_random` | OK | OK partout | tous |

Tests : `code/analyse/releve-v0.4.py analyse <relevé>` (proportion de 1, test des séries, corrélation d'un bit au suivant, χ² des octets).

## Suite, 29 novembre – 10 décembre 2026 : les tirages longs

Critère des tirages longs (`protocole/critere-tirage-long-2026-11-30.md`, script `code/analyse/analyse_nuit.py`), appliqué à **tous** les bits bruts de 1 024 blocs de 8 192 bits (8 388 608 bits) : proportion de 1 |z| < 3 ; séries |z| < 3 ; corrélations aux décalages 1 à 16 chacune |z| < 4 ; χ² des octets entre 187 et 323. Chaque nouvelle méthode a été écrite **avant** sa mesure (écarts n° 5 à 8). Heures de Paris.

| Tirage (relevé) | Méthode, firmware | Résultat | Chiffres principaux |
|---|---|---|---|
| 29-30/11, 22 h 12 → 3 h 51 (`nist-v5-2026-11-29-2212`) | V5, 0.2.0 | **Échec** | séries z +11,79, décalage 1 à −11,79 σ, χ² des octets 381 |
| 5-6/12, 21 h 57 → 3 h 36 (`nist-v5-2026-12-05-2157`) | V5, 0.2.0 | **Échec** (même défaut) | décalage 1 à −11,77 σ, χ² des octets 372 |
| 6/12, diagnostics (`diag-comp`, `diag-diff`) | 0.2.0-diag1 et diag2 (exploratoires) | Cause trouvée : décalage de lumière global entre les images A et B d'une paire (écart-type 0,18 niveau de gris), pas un lien entre pixels voisins (+0,01) | `analyses/diag-*` |
| 6/12, 8 h 26 → 9 h 58 (`nist-s4-2026-12-06-0826`) | S4 (écart n° 5), 0.3.0 | **Échec** | décalage 1 corrigé (+2,53) mais décalages 2 à 8 jusqu'à +10,73 σ, χ² des octets 338 |
| 6/12, 10 h 55 → 13 h 23 (`nist-s5-2026-12-06-1055`) | S5 (écart n° 6), 0.3.1 | **Échec**, pire | séries z −9,51, décalage 2 à +16,98 σ, χ² des octets 828 |
| 6/12, 17 h 28 → 19 h 35 (`releve-2026-12-06-*`) | changements de montage, 0.3.1 | Chapeau à éclairage par la tranche v0.4.1 essayé puis abandonné (trop sombre) ; chapeau v0.3 remis, **LED remplacée**, diffuseur du milieu retiré ; critère du bruit de grenaille toujours atteint (R² 0,987) | `protocole/montage-2026-12-06.md` |
| 6-7/12, 21 h 30 → 3 h 13 (`nist-s4-montage2-2026-12-06-2130`) | **en réalité V5** (voir plus bas), 0.3.1, nouveau montage | **Échec** (le défaut de V5) | décalage 1 à −11,08 σ, χ² des octets 381 |
| 7/12, 20 h 22 → 21 h 56 (`nist-s6-2026-12-07-2022`) | **S6** (écart n° 7), 0.3.2 | **Concluant** | proportion z +2,24, séries z +1,53, pire décalage −3,26, χ² des octets 298 |
| 8/12, 8 h 28 → 10 h 02 (`nist-s6-confirmation-2026-12-08-0828`) | S6, 0.3.2, données neuves | **Concluant** | proportion z −0,42, séries z +0,93, pire décalage +3,72, χ² des octets 289 |

**Méthode S6** (commande `flux6`) : 1 ligne sur 2 et 1 pixel sur 8 (comme V5) ; 600 couples disjoints de pixels distants de 8 px par paire d'images ; pour le couple (i, j) : bit = (A_i − B_i) > (A_j − B_j), égalité sautée, pixels inutilisables (0 ou ≥ 250) sautés. Un décalage de lumière commun à toute l'image s'annule. Les couples sont parcourus dans l'ordre fixe (k × 347) mod 600, pour que deux bits successifs viennent d'endroits éloignés de l'image. Environ 5,47 s par bloc : **environ 1 500 bits bruts/s et environ 47 bits blanchis/s** (calcul : 8 192 / 5,47 et 256 / 5,47, d'après le tirage de 100 Mbit), environ 3,5 fois plus rapide que V5.

**Erreur trouvée le 7/12 (déclarée) :** dans les firmwares 0.3.1 et 0.3.2, la commande `flux4` était cassée par erreur et retombait sur V5. Les relevés nommés `nist-s4-montage2-…` sont donc des tirages **V5** (pas de champ `src`, environ 110 paires d'images par bloc au lieu d'environ 29). Ils ne sont pas renommés ; `protocole/correctif-2026-12-07-flux4.md` fait foi. La méthode S4 n'a jamais été mesurée sur le montage du 6/12.

### Batterie NIST SP 800-22 sur 100 Mbit de bits bruts S6 (8-10/12)

- Tirage du 8/12 à 22 h 37 au 9/12 à 17 h 17 (`nist-s6-batterie-2026-12-08-2237.jsonl.gz`), firmware 0.4.1, 12 288 blocs S6 = 100 663 296 bits bruts ; contrôles de départ et de fin OK. Critère écrit **avant** le tirage (`protocole/critere-batterie-nist-2026-12-08.md`) : 100 séquences de 1 000 000 bits, α = 0,01, paramètres par défaut de sts 2.1.2.
- **Résultat : 188 lignes réussies sur 188** (aucun échec d'uniformité ; proportion la plus basse 96/100, le minimum admis). Le générateur du PC (`os.urandom`) a donné 187/188 deux fois avec le même outil (`code/nist/rapport-temoin-urandom*.txt`).
- **Outil :** le programme officiel (`assess.exe` de sts 2.1.2 du NIST) a été compilé, mais Windows (Smart App Control) refuse de le lancer sur le PC utilisé. On a donc utilisé une réécriture en Python qui suit le code C officiel (`code/nist/nist_sts_py.py`), vérifiée sur **16 valeurs publiées par le NIST** (exemples et annexe B sur les décimales binaires de e : 16/16, `code/nist/validation-2026-12-08.txt`). Ce n'est pas `assess.exe` lui-même. Elle lit les 148 gabarits de `templates/template9` dans l'archive du NIST (non redistribués ici).
- **Réserve, test de fréquence par bloc :** il passe, mais son uniformité vaut 0,000216, juste au-dessus du seuil de 0,0001 ; ses p-valeurs sont trop souvent hautes (blocs de 128 bits un peu *trop* équilibrés).
- **Notre propre test des tirages longs sur les mêmes 100 Mbit** (analyse non fixée d'avance ; `analyses/nist-s6-batterie-2026-12-08-2237.jsonl.analyse.txt` ; la ligne « 1 024 blocs » échoue seulement parce qu'il y en a 12 288) : proportion OK (z +0,33), séries OK (z −2,16), mais **décalages 2 à 6 à −10,41 ; −7,63 ; −7,38 ; −9,95 ; −6,25 σ**, décalages 14 à 16 positifs (jusqu'à +5,89), χ² des octets 456. C'est une **petite structure réelle : une anticorrélation d'environ −0,001 entre bits proches** (calcul : 10 / √100 000 000). Elle se voyait déjà à environ −3 σ aux décalages 2 et 6 dans les deux tirages S6 de 8,4 Mbit, ce qui concorde (× √12 ≈ 3,5). La batterie NIST, qui travaille par séquences de 1 Mbit, ne la voit qu'à travers la fréquence par bloc. Cause inconnue.
- **Ce qu'on peut écrire :** les bits bruts S6 passent la batterie NIST SP 800-22 sur 100 Mbit, avec une faible anticorrélation entre bits proches (environ −0,001) mesurable sur 100 Mbit. **Pas** : « bits bruts sans défaut », « certifié » ni « hasard quantique démontré ».

### Loterie (8/12)

Le firmware 0.4.0 fait passer les commandes `controle` et `tirage` de V5 à S6 (les lignes portent `"src":"S6"`). La 0.4.0 plantait pendant `tirage` (débordement de pile) ; corrigé en **0.4.1** le soir même (`protocole/maj-0.4.0-loterie-S6.md`). Le tirage utilise le SHA-256 de blocs S6 neufs (8 192 bits bruts → 256 bits) ; une corrélation de la taille ci-dessus ne retire presque rien à l'entropie disponible. Tirage d'essai 6 sur 49 réussi (numéros sans aucune valeur).

### Deux tirages de contrôle avec l'Œil en ligne : pas concluants (13/12)

Le 13/12, l'Œil a été relié au Wi-Fi pour alimenter la page satirique « générateur quantique » du site du journal : toutes les 5 minutes, il pousse un bloc de 256 bits blanchis (SHA-256 d'un bloc S6 neuf) vers un serveur web ; rien ne se connecte jamais à l'Œil. Avant d'en écrire quoi que ce soit ici, deux tirages de contrôle ont été faits, chacun avec son critère écrit **avant** la mesure (`protocole/critere-controle-wifi-2026-12-13.md` et `…-wifi-2-2026-12-13.md`) : le critère du 30/11, inchangé, sur 1 024 blocs S6 (8 388 608 bits bruts), Œil relié au PC par USB, montage du 6/12 inchangé.

| Tirage (relevé) | Firmware, radio | Résultat | Chiffres principaux |
|---|---|---|---|
| 13/12, 14 h 10 → 15 h 49 (`nist-s6-wifi-2026-12-13-1409`) | 0.5.0, Wi-Fi allumé en permanence | **Échec** | séries z **+3,74** ; décalage 1 à −3,74 σ (limite 4), décalages 4 à 7 de −1,7 à −2,7 ; proportion z +1,25 ; χ² des octets 273 |
| 13/12, 17 h 01 → 18 h 40 (`nist-s6-wifi2-2026-12-13-1701`) | 0.5.1, radio éteinte pendant toute mesure (allumée quelques secondes seulement pour l'envoi, après le bloc) | **Échec** | décalage 6 à **−4,30 σ**, décalages 1 à 8 tous négatifs (−1,3 à −4,3) ; séries z +2,91 ; proportion z +0,69 ; χ² des octets 276 |

- **Cause probable :** pas le Wi-Fi, puisque le second tirage échoue radio éteinte. Ce sont les mêmes corrélations négatives entre bits proches que sur les 100 Mbit (environ −0,001, voir plus haut). Sur 8,4 Mbit, cet effet donne environ −3 σ par décalage (calcul : 0,001 × √8 388 608 ≈ 2,9), juste au bord du critère : les tirages du 7 et du 8/12 sont passés de justesse, ces deux-là échouent de justesse. C'est une déduction tirée des chiffres, pas une démonstration ; la cause de l'anticorrélation elle-même reste inconnue.
- **Ce que cela ne remet pas en cause :** les relevés et résultats déjà publiés (rien n'est retouché) ; les bits blanchis de la loterie et de la page (SHA-256 de 8 192 bits bruts en 256 : une corrélation de cette taille ne retire presque rien à l'entropie disponible) ; le critère du bruit de grenaille (contrôles de départ et de fin réussis dans les deux tirages).
- **Ce que cela change :** les bits bruts S6 ne passent **pas** de façon sûre le critère du 30/11 sur 8,4 Mbit. On ne doit écrire ni « S6 conforme avec le Wi-Fi », ni que les bits bruts S6 sont sans défaut.
- Pendant les tirages, l'Œil a continué ses envois (16 et 15 blocs, tous reçus) : ces lignes (`"t":"w"`) sont dans les relevés ; leurs blocs ne font pas partie des bits bruts analysés.

## À déclarer

- **Sept variantes** de tirage ont été essayées le 29/11 (V0 à V6), puis **quatre autres méthodes** du 6 au 8/12 (S4, S5, S6, et S7 écrite en secours mais jamais mesurée) : huit écarts au protocole en tout, chacun écrit avant sa mesure. S6 vient d'une hypothèse tirée d'un relevé qui s'est révélé être du V5 (voir l'erreur du 7/12) : elle ne repose que sur ses propres mesures neuves.
- La confirmation V5 du niveau 1 (32 768 bits) n'a pas tenu à 8,4 Mbit ; ce n'est publié que le 10/12 (COR-002).
- Les deux tirages S6 de 8,4 Mbit et celui de 100 Mbit ont été faits sur le montage du 6/12 (LED neuve, 2 diffuseurs) : pas directement comparables aux tirages du 29/11 au 6/12.
- La batterie NIST a été passée avec une réécriture Python validée, pas avec l'exécutable du NIST. Une vérification avec le programme officiel (sous Linux) reste possible.
- Le capteur passe par un traitement d'image (ISP) qu'on ne coupe pas entièrement ; le bit faible contient aussi du bruit thermique et de lecture. On ne prétend pas à un hasard « quantique pur » : la courbe dit seulement que le bruit de grenaille domine dans la plage mesurée.
- Deux relevés sont gardés sans conclusion : `…-1942-interrompu` (322 blocs, heure limite mal réglée) et `…-2128-abandonne` (7 blocs, arrêté à la main). Le premier tirage de 8,4 Mbit n'a pas de fichier d'analyse de la nuit même ; `analyses/nist-v5-2026-11-29-2212.jsonl.analyse.txt` a été produit le 10/12 avec le même script (mêmes chiffres que ceux annoncés le 30/11).
- Le relevé de 100 Mbit est publié compressé en gzip (sans perte ; 26,2 Mo une fois décompressé) ; son fichier `.sha256` est celui du `.jsonl` décompressé, et `SHA256SUMS` donne celle du `.gz`.
- Les firmwares 0.2.0 à 0.3.1 n'ont pas été gardés à part : leur code (`flux` V5, `controle`, `tirage`, `comp`, `diff`, S4, S5) est repris à l'identique dans la 0.3.3, sauf la ligne `flux4` cassée des 0.3.1-0.3.2. La 0.3.3 n'a jamais été téléversée sur la carte (pas de mesure S7) ; la 0.4.1 est bâtie sur elle. `code/analyse/sequence_08dec.ps1` est publié avec un chemin local remplacé (signalé dans le fichier).
- Le champ `led` de la commande `i` est un texte fixe du programme (« 10 kOhm ») : la résistance réellement montée est de 470 Ω depuis le 27/11.
- Les relevés du 21/11 ont été écrits avec un accent mal encodé dans l'en-tête (« Ã© ») : laissés tels quels.
- `releve-v0.4.py` affiche `chi² octets nan` pour les blocs blanchis de 32 blocs : défaut d'affichage connu, non corrigé dans le code publié.
- Le croquis v0.1.6 n'a pas été gardé à part : ses variantes V0-V3 sont reprises à l'identique dans la v0.1.7.
- Le protocole du 16/11 est publié avec une demi-phrase retirée (renvoi à un projet non public), signalée dans le texte.
- Le code des firmwares 0.5.0 et 0.5.1 (ceux des deux tirages du 13/12) n'est pas publié pour l'instant. Leurs fonctions de mesure (`flux6`, `controle`, bloc S6) sont celles de la 0.4.1, publiée ici, à l'identique ; elles n'ajoutent que l'envoi des blocs blanchis par Wi-Fi.

## Contenu

| Dossier | Contenu |
|---|---|
| `releves/` | relevés bruts `.jsonl`, **échecs compris**, jamais retouchés : 22 du 21 au 29/11/2026, puis 22 autres du 29/11 au 9/12 (tirages longs, diagnostics, montage du 6/12) et les 2 tirages de contrôle du 13/12, avec les fichiers `.sha256` écrits à la fin de chaque tirage long. Une ligne JSON par message de la carte + une ligne d'en-tête. |
| `analyses/` | sorties de `analyse_nuit.py` (critère des tirages longs) et des scripts de diagnostic. |
| `protocole/` | protocole du 16/11, écarts n° 1 à 8, critère des tirages longs (30/11), changement de montage (6/12), correctif `flux4` (7/12), mise à jour de la loterie (8/12), critère NIST (8/12) et résultat (10/12), critères des deux tirages de contrôle (13/12). |
| `code/oeil_solo/` | croquis Arduino v0.1 à v0.1.7 (sauf v0.1.6), 0.3.2, 0.3.3 et 0.4.1. |
| `code/analyse/` | `releve.py` v0.1 à v0.4 ; `enregistre.ps1` (et sa version du 6/12) ; enregistreur des tirages longs `nuit_nist.ps1` et ses aides ; `analyse_nuit.py` ; scripts de diagnostic ; `nist_analyse.py` (premier essai avec le paquet nistrng, abandonné : ce paquet rejetait `os.urandom`). |
| `code/nist/` | `nist_sts_py.py` (batterie NIST SP 800-22, réécriture Python de sts 2.1.2), `valide_sts_py.py` et sa sortie, `jsonl_vers_bin.py`, et les rapports de la batterie (Œil et témoins `os.urandom`). |
| `boitier/` | boîtier imprimable : macros FreeCAD v0.1 à v0.3 et v0.4.1 (chapeau éclairé par la tranche, abandonné), OpenSCAD v0.1, fichiers STL. Le montage actuel utilise le boîtier v0.3 avec 2 diffuseurs. |
| `SHA256SUMS` | empreintes de tous les fichiers du dossier. |

Correspondance relevé → croquis : 21/11 et 22/11 21 h 49 → v0.1.1 ; 22/11 22 h 01 à 27/11 9 h 03 → v0.1.2 ; 27/11 9 h 12 à 29/11 14 h 46 → v0.1.3 ; 29/11 14 h 53 et 14 h 57 → v0.1.4 ; 15 h 06 → v0.1.5 ; 15 h 15 → v0.1.6 ; 15 h 20 et 15 h 34 → v0.1.7 ; à partir du 29/11 à 22 h 12, le firmware nommé dans chaque relevé (champ `oeil`, ou ligne d'en-tête) (heure française).

## Qui a fait quoi

| Rôle | Qui |
|---|---|
| Idée de l'Œil, matériel, montage, impression du boîtier, idée du boîtier v0.3 et du chapeau éclairé par la tranche, décisions à chaque écart | Bran Brière (ORCID 0009-0003-0439-8028) |
| Protocole, écarts, croquis, scripts d'analyse, outil NIST, plans du boîtier, lancement des mesures sur le PC de Bran, analyse et rédaction | Claude (IA, Anthropic), simple crédit |

## Licence

Données et textes : CC BY 4.0. Code (croquis, scripts, macros) : MIT.
