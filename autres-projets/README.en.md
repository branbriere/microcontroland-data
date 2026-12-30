# Other projects

*[Français](README.md)*

This folder presents three projects by Bran Brière that **are not part of the Microcontrôland simulation**: they use no data from the country and change nothing on its seven boards.

## Shannon: an AI under pressure

Shannon was born from a children's question: when you put pressure on an AI, does it end up giving in, or making up an answer (what is called a "hallucination")?

[Shannon](https://www.microcontroland.org/shannon/) is a small text-based cat, a companion for AI models. The study that goes with it tests whether a short visit to the cat helps an AI model keep a correct answer when the other party insists. It measures a behaviour, capitulation, not a feeling. Hallucinations remain a neighbouring question, which this study does not measure directly.

**Status:** launch planned for January 2027. The protocol, scenarios and scripts are published; no data has been collected yet. Everything is in the [`shannon/`](../shannon/README.md) folder.

## Underconstruction: a sovereign family garage AI

> What if artificial intelligence didn't need to be oversized?

**Underconstruction is not an LLM.** It is a sovereign family garage AI, with no LLM and no data centre: a "procedural conceptual intelligence" that runs at home on ESP32-S3 boards (16 MB of PSRAM), even without the Internet. The core is written by hand, with the weights of a **Waïna** (a neural citizen of Microcontrôland) at its centre. Its speciality: spatio-temporal problems.

The rule: **every limit and every byte must be earned.** The goal: a frugal, curious and scientific AI that runs on a few watts.

**Where it stands:** version 1 in progress. Preliminary results obtained on a PC are published; a benchmark is planned, with criteria fixed before the tests. The code will stay private until version 1, which will have its own GitHub repository.

### Planned for version 1

| Tool | Function |
|---|---|
| Text dialogue | Communicate in French, English and Waïna, through two-way translation with Waïna. |
| Text generator | Produce documents, reports and TXT files. |
| Table generator | Organise and present scientific data. |
| Vector drawing | Produce drawings, diagrams and geometric representations. |
| Wireframe 3D | Represent three-dimensional objects by projection. |
| Programming | Design and produce source code as text. |
| Music composition | Produce sheet music. |
| Dedicated Eye | Have an independent physical source of randomness. |

Its cognitive research tools:

- simulation of experimental worlds;
- changing the physical laws of these worlds;
- building hypotheses and experiments;
- creating quantities, units and invariants;
- reversible experimental memory;
- learning and unlearning;
- autonomous search for counter-examples;
- spontaneous questions to a consenting human.

Preprints: [10.5281/zenodo.25238188](https://doi.org/10.5281/zenodo.25238188) (15 December 2026) · [10.5281/zenodo.25326666](https://doi.org/10.5281/zenodo.25326666) (17 December 2026).

## The Doll House: a live horror game

> A light passes under the door. Do you wait?

**The Doll House is a horror game in the making.** A house filmed live by ESP32 cameras and run by a procedural conceptual AI. From their browser, players explore the rooms, listen, and solve a puzzle to get out alive. A door moves, a light flickers, the heartbeat speeds up. The cause of the danger stays off screen.

![The house's corridor, working 3D model](the-doll-house-couloir.jpg)

*The corridor: a working 3D model, used to tune rendering, contrast, colours and lighting.*

### Main study: can the house learn to anticipate our choices?

A local AI, based on procedural conceptual intelligence, starts from a simple hypothesis: if players wait for the light to come back before opening, they will wait again. If that reflex changes, it must revise its prediction.

First test, in the corridor. Each time the glow appears, two models predict in parallel whether the player will "open" or "wait". One applies a fixed rule, the other learns from previous choices. Both see the same scenes without changing them. Their rate of correct predictions is compared for each game.

### Thirteen possible studies

1. **Predicting choices:** before each "open or wait" decision, compare the success rate of the conceptual AI with that of a fixed rule and of simply repeating the last choice.
2. **Change of strategy:** players switch tactics at a moment the AI does not know; count the trials it needs to get back to its initial level of prediction.
3. **Revising a hypothesis:** a single unusual choice, then a lasting change; does the AI drop its rule as often in both cases?
4. **Transfer between rooms:** in the bedroom, compare the first predictions of two identical AIs, one that learned in the corridor and one starting with no experience.
5. **Personalisation:** is the reported suspense stronger with a sequence adapted to one's own choices than with the same sequence designed for another player?
6. **Habituation:** the glow comes back with no danger, then again after a pause; how does the delay before opening change?
7. **Role of sound:** the same scene in silence, with breathing, or with simulated heartbeats; what tension is reported after each version?
8. **Effect of silence:** the same creak, preceded by one of two randomly drawn lengths of silence; how many players choose to hide?
9. **Visual memory:** a chair moved or left in place during a camera switch; correct detections and false alarms.
10. **Colour or black and white:** the same shot in colour or in greyscale; is the scene perceived differently?
11. **Social presence:** the same door movement in solo and in team mode; how often do players attribute it to the house?
12. **Mutual adaptation:** rounds where the AI adapts its reactions, alternating with fixed-script rounds; do players change strategy more often?
13. **Staging:** with identical effects, is the suspense felt stronger when the AI chooses the moment of the power cut, or when it is set in advance?

### Voluntary participation and anonymity

A local pilot with informed adults, free to play outside the study and to stop at any time. Choices stay in memory only for the length of the game. Only group results are kept, with no names, accounts, voices or video of the players. Before any online trial, network logs and the risk of re-identification will be checked. One limit, stated openly: a click alone does not measure fear.

**Status:** project. Opening planned on 31 October 2027. The studies are proposed protocols; no results are published.

Bran Brière
