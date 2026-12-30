# Critère du tirage de contrôle « S6 avec Wi-Fi » — écrit le 13/12/2026 vers 14 h 10, AVANT la mesure

**Question.** La méthode S6 garde-t-elle ses bits bruts conformes quand l'Œil tourne avec le Wi-Fi (firmware 0.5.0, connecté à la box, envois au Worker toutes les 5 min) ? Toutes les mesures publiées jusqu'ici (S6 du 7 et du 8/12, batterie NIST du 8-9/12) ont été faites sans Wi-Fi (firmwares 0.3.2 et 0.4.1).

**Mesure.** 1 024 blocs S6 complets (commande `flux6`, 8 388 608 bits bruts), firmware 0.5.0, gain 20, pose 300, montage du 6/12 inchangé, Œil relié au PC par USB, Wi-Fi connecté, envois automatiques laissés actifs (ils peuvent s'intercaler entre deux lots de 16 blocs ; leurs blocs ne sont pas dans le relevé). Enregistreur `nuit_nist.ps1`, préfixe `nist-s6-wifi`, contrôle avant et après. Durée attendue : environ 1 h 35.

**Critère (celui du 30/11, inchangé, `analyse_nuit.py`).** Sur tous les bits bruts : proportion de 1 |z| < 3 ; séries |z| < 3 ; corrélations aux décalages 1 à 16 chacune |z| < 4 ; χ² des octets entre 187 et 323.

**Décision fixée d'avance.**
- Concluant : on peut écrire que S6 reste conforme avec le Wi-Fi (premier contrôle, 8,4 Mbit).
- Pas concluant : on ne l'écrit pas ; Bran décide (Wi-Fi coupé pendant les mesures, ou autre piste). Les blocs blanchis de la page ne sont pas en cause (SHA-256).
- Attendu, sans être un échec : les décalages 2 à 6 un peu négatifs (environ −3 σ sur 8,4 Mbit), déjà vus le 7 et le 8/12 (anticorrélation d'environ −0,001 mesurée sur 100 Mbit).

Rédigé par Claude, à la demande de Bran (« je vais relier l'Œil sur le PC pour le test de 1 h 35 », 13/12/2026).
