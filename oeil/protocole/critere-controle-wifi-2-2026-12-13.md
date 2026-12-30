# Critère du 2e tirage de contrôle « S6, radio éteinte pendant la mesure » — écrit le 13/12/2026 vers 17 h, AVANT la mesure

**Contexte.** Le 1er tirage de contrôle (13/12, 14 h 10 → 15 h 49, firmware 0.5.0, radio Wi-Fi allumée en permanence, `nist-s6-wifi-2026-12-13-1409.jsonl`) n'est PAS CONCLUANT : séries z +3,74 (décalage 1 à −3,74 σ), le reste OK. Choix de Bran (13/12, « on choisi 1 ») : firmware 0.5.1, radio éteinte en permanence, allumée seulement pour l'envoi, après le contrôle et la prise du bloc.

**Mesure.** 1 024 blocs S6 complets (commande `flux6`, 8 388 608 bits bruts), firmware 0.5.1, gain 20, pose 300, montage du 6/12 inchangé, Œil relié au PC par USB, envois automatiques laissés actifs (radio allumée quelques secondes entre deux lots, jamais pendant un bloc). Enregistreur `nuit_nist.ps1`, préfixe `nist-s6-wifi2`, contrôle avant et après.

**Critère (celui du 30/11, inchangé, `analyse_nuit.py`).** Proportion de 1 |z| < 3 ; séries |z| < 3 ; corrélations aux décalages 1 à 16 chacune |z| < 4 ; χ² des octets entre 187 et 323.

**Décision fixée d'avance.**
- Concluant : la 0.5.1 reste en service ; on peut écrire que S6 reste conforme avec l'Œil connecté, radio éteinte pendant les mesures (premier contrôle, 8,4 Mbit). L'échec du 1er tirage reste publié tel quel, avec la radio allumée comme cause probable (non démontrée).
- Pas concluant : la radio n'explique pas tout ; on ne l'écrit pas ; Bran décide.

Rédigé par Claude, à la demande de Bran.
