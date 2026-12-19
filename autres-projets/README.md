# Autres projets

*[English](README.en.md)*

Ce répertoire présente deux projets de Bran Brière qui **ne font pas partie de la simulation Microcontrôland** : ils n'utilisent aucune donnée du pays et ne modifient rien dans ses sept cartes.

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

Bran Brière
