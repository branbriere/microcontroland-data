# Exposé Hinton 1 sur le site des données (9 décembre 2026)

Exposé de sciences « Hinton 1 : la borne qui apprend… et pourquoi il ne faut pas tout croire » (21 diapos + texte à lire), **prénom retiré**, métadonnées nettoyées.

## Ce qui a été retiré ou changé
- Diapos : « Un exposé de … » → « Un exposé d'un élève de CM2 » ; écran du score « … 7 » → « TOI 7 » ; légende « vert = … gagne » → « vert = le joueur gagne » ; « La vérité : c'est … et son papa » → « c'est un élève de CM2 et son papa » ; « Hinton a joué 200 fois contre … » → « contre moi » (+ « mes habitudes »).
- Notes sous la diapo 1 et texte : la phrase « Je m'appelle … » est supprimée.
- Sous-titre du texte : « Le texte à lire ensemble pour préparer la présentation ».
- Métadonnées : auteur, « modifié par », sujet et société vidés (pptx) ; PDF refait (A4), sans auteur ni flux XMP. Noms de fichiers neutres.
- Vérifié : aucune occurrence du prénom dans les 147 fichiers internes du pptx ni dans le PDF ; images = 44 petites icônes, aucune photo, aucun visage ; texte du PDF identique mot pour mot à l'original hors changements ci-dessus.

## À pousser dans `microcontroland-data` (contenu de `pour-microcontroland-data/`)
- `expose-hinton1/Hinton1-expose-texte.pdf` et `expose-hinton1/Hinton1-expose-diapos.pptx` (nouveaux).
- `index.html` : seule la 1re phrase de la note de l'auteur change (FR + EN), elle reçoit les deux liens, avec la mention « le texte · les diapositives, refaits avec une IA » / « Script · slides, remade with an AI » (Bran 9/12 : texte et diapos refaits avec une IA). Voir `modification.diff`.
  Bâti sur l'index.html du 2/12 (paquet note-auteur, empreinte `1c5298c6…07e4a4`). Si ton index.html en ligne a changé depuis, n'écrase pas : recopie juste les deux phrases du diff.
- Rien sur le site principal (il reste « family hobby project »).

Vérifier : `sha256sum -c SHA256SUMS`. Fermer l'onglet secrets.h avant toute capture d'écran.

## Mise à jour 9/12 15 h 10
Les deux fichiers ont été poussés à la RACINE du dépôt (commit 14:08, empreintes vérifiées identiques). On les laisse là : `index.html` pointe maintenant vers `Hinton1-expose-texte.pdf` et `Hinton1-expose-diapos.pptx` à la racine. Reste à pousser `a-pousser-maintenant/index.html` (même fichier que `pour-microcontroland-data/index.html`). Le dossier `expose-hinton1/` du paquet n'est plus utilisé.
