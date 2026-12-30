# Autres projets

*[English](README.en.md)*

Ce répertoire présente trois projets de Bran Brière qui **ne font pas partie de la simulation Microcontrôland** : ils n'utilisent aucune donnée du pays et ne modifient rien dans ses sept cartes.

## Shannon : une IA sous pression

Shannon est née d'une question d'enfants : une IA à qui l'on met la pression finit-elle par céder, ou par inventer une réponse (ce qu'on appelle une « hallucination ») ?

[Shannon](https://www.microcontroland.org/shannon/) est un petit chat en texte, un compagnon pour les modèles d'IA. L'étude qui l'accompagne teste si une courte visite au chat aide un modèle d'IA à garder une bonne réponse quand son interlocuteur insiste. Elle mesure un comportement, la capitulation, et pas un ressenti. Les hallucinations restent une question voisine, que cette étude ne mesure pas directement.

**État :** lancement prévu en janvier 2027. Le protocole, les scénarios et les scripts sont publiés ; aucune donnée n'a encore été collectée. Tout est dans le dossier [`shannon/`](../shannon/README.md).

## Underconstruction : une IA familiale souveraine de garage

> Et si l'intelligence artificielle n'avait pas besoin d'être démesurée ?

**Underconstruction n'est pas un LLM.** C'est une IA familiale souveraine de garage, sans LLM ni datacenter : une « intelligence conceptuelle procédurale » qui tourne à la maison sur des ESP32-S3 (16 Mo de PSRAM), même sans Internet. Le cœur est écrit à la main, avec les poids d'un **Waïna** (un citoyen neuronal de Microcontrôland) en son centre. Sa spécialité : les problèmes spatio-temporels.

La règle : **chaque limite et chaque octet doivent être mérités.** Le but : une IA sobre, curieuse et scientifique, qui fonctionne avec quelques watts.

**Où elle en est :** version 1 en cours. Des résultats préliminaires obtenus sur PC sont publiés ; un benchmark est prévu, avec des critères fixés avant les tests. Le code restera privé jusqu'à la version 1, qui aura son propre dépôt GitHub.

### Prévu pour la version 1

| Outil | Fonction |
|---|---|
| Dialogue textuel | Communiquer en français, en anglais et en waïna, grâce à la traduction bidirectionnelle avec le waïna. |
| Générateur de texte | Produire des documents, des rapports et des fichiers TXT. |
| Générateur de tableaux | Organiser et restituer des données scientifiques. |
| Dessin vectoriel | Produire des dessins, des schémas et des représentations géométriques. |
| 3D filaire | Représenter des objets tridimensionnels par projection. |
| Programmation | Concevoir et produire du code source sous forme de texte. |
| Composition musicale | Produire des partitions. |
| Œil dédié | Disposer d'une source d'aléa physique indépendante. |

Ses outils de recherche cognitive :

- simulation de mondes expérimentaux ;
- modification des lois physiques de ces mondes ;
- construction d'hypothèses et d'expériences ;
- création de grandeurs, d'unités et d'invariants ;
- mémoire expérimentale réversible ;
- apprentissage et désapprentissage ;
- recherche autonome de contre-exemples ;
- questionnement spontané auprès d'un humain consentant.

Prépublications : [10.5281/zenodo.25238188](https://doi.org/10.5281/zenodo.25238188) (15 décembre 2026) · [10.5281/zenodo.25326666](https://doi.org/10.5281/zenodo.25326666) (17 décembre 2026).

## The Doll House : un jeu d'horreur en direct

> Une lumière passe sous la porte. Vous attendez ?

**The Doll House est un jeu d'horreur en projet.** Une maison filmée en direct par des caméras ESP32 et pilotée par une IA conceptuelle procédurale. Depuis son navigateur, le joueur explore les pièces, écoute et résout une énigme pour sortir vivant. Une porte bouge, une lumière vacille, les battements de cœur s'accélèrent. La cause du danger reste hors champ.

![Le couloir de la maison, modèle 3D de travail](the-doll-house-couloir.jpg)

*Le couloir : modèle 3D de travail, pour régler le rendu, le contraste, les couleurs et la lumière.*

### L'étude principale : la maison peut-elle apprendre à anticiper nos choix ?

Une IA locale, fondée sur l'intelligence conceptuelle procédurale, part d'une hypothèse simple : si le joueur attend le retour de la lumière avant d'ouvrir, il attendra à nouveau. Si ce réflexe change, elle doit réviser sa prédiction.

Premier test, dans le couloir. À chaque apparition de la lueur, deux modèles prédisent en parallèle le choix « ouvrir » ou « attendre ». L'un applique une règle fixe, l'autre apprend des choix précédents. Les deux voient les mêmes scènes sans les modifier. On compare leur taux de bonnes prédictions par partie.

### Treize études envisagées

1. **Prédiction des choix :** avant chaque décision « ouvrir ou attendre », comparer le taux de réussite de l'IA conceptuelle à celui d'une règle fixe et d'une simple répétition du dernier choix.
2. **Changement de stratégie :** le joueur change de tactique à un moment que l'IA ignore ; on compte les essais nécessaires pour qu'elle retrouve son niveau de prédiction.
3. **Révision d'une hypothèse :** un seul choix inhabituel, puis un changement durable ; l'IA abandonne-t-elle sa règle aussi souvent dans les deux cas ?
4. **Transfert entre pièces :** dans la chambre, comparer les premières prédictions de deux IA identiques, l'une ayant appris dans le couloir, l'autre sans expérience.
5. **Personnalisation :** le suspense déclaré est-il plus fort avec une séquence adaptée à ses propres choix qu'avec la même séquence conçue pour un autre joueur ?
6. **Habituation :** la lueur revient sans danger, puis après une pause ; comment évolue le délai avant d'ouvrir ?
7. **Rôle du son :** la même scène en silence, avec une respiration ou avec des battements de cœur simulés ; quelle tension déclarée après chaque version ?
8. **Effet du silence :** le même craquement, précédé de deux durées de silence tirées au sort ; combien de joueurs choisissent de se cacher ?
9. **Mémoire visuelle :** une chaise déplacée ou laissée en place pendant un changement de caméra ; détections correctes et fausses alertes.
10. **Couleur ou noir et blanc :** le même plan en couleur ou en niveaux de gris ; la scène est-elle perçue autrement ?
11. **Présence sociale :** le même mouvement de porte en solo et en équipe ; les joueurs l'attribuent-ils aussi souvent à la maison ?
12. **Adaptation réciproque :** des manches où l'IA adapte ses réactions, d'autres à scénario fixe ; le joueur change-t-il plus souvent de stratégie ?
13. **Mise en scène :** à effets identiques, le suspense ressenti est-il plus fort si l'IA choisit le moment de la panne ou si celui-ci est fixé à l'avance ?

### Participation volontaire et anonymat

Pilote local avec des adultes informés, libres de jouer hors étude et d'arrêter à tout moment. Les choix restent en mémoire le temps de la partie. Seuls des résultats de groupe sont conservés, sans nom, compte, voix ni vidéo des joueurs. Avant tout essai en ligne, les journaux réseau et le risque de réidentification seront vérifiés. Une limite assumée : un clic seul ne mesure pas la peur.

**État :** projet. Ouverture prévue le 31 octobre 2027. Les études sont des protocoles proposés ; aucun résultat n'est publié.

Bran Brière
