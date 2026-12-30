# Quantum-Detection Eye — level 1 (16-29 November 2026) and follow-up to 13 December 2026

*Reference version (French translation: [README.md](README.md)). A separate section of the data site, unrelated to the country's data.*

Prototype of a physical random-number source: a camera (Seeed XIAO ESP32-S3 Sense, OV3660 sensor, 160 × 120 greyscale) lit by an LED through diffusers inside a black box. The number of photons each pixel receives fluctuates: this is **shot noise**, whose variance grows like the mean. The device **measures** this noise and extracts bits from it; it computes nothing in a quantum way. Stand-alone board, connected by USB to a PC, outside the box of the country's seven boards.

**Short version (10 Dec 2026).** The V5 raw bits confirmed on 29 Nov **fail** at large scale (8.4 Mbit, twice). The cause was found: a global light offset between the two images of each pair. After two more failed methods (S4, S5), method **S6** passed our criterion twice (8.4 Mbit each) and then the **NIST SP 800-22 battery on 100 Mbit of raw bits (188 lines out of 188)**. On those same 100 Mbit, our own correlation test still finds a **small real anticorrelation between nearby bits (about −0.001)**. The Eye's lottery now uses S6, through SHA-256 whitening. **13 Dec:** two more 8.4 Mbit S6 control draws (Eye now online, radio on then off) **fail** our criterion narrowly, most probably because of that same anticorrelation, not the Wi-Fi. First checks only, not a certification.

## Level 1 result (29 Nov 2026; first check, not a certification)

| Question | Criterion set in advance | Result | Record |
|---|---|---|---|
| Is the noise dominated by photons? | variance–mean line, R² ≥ 0.95 and slope > 0, over ≥ 5 exposures on usable pixels (deviation No. 1) | **Met**: R² 0.994 (11 exposures, 27 Nov, gain 20) and **R² 0.986** (9 exposures, 29 Nov, final set-up, gain 20). Not met at gain 8 (R² 0.946 and 0.944). | `releve-2026-11-27-0912`, `releve-2026-11-29-1444`, `-0913`, `-1446` |
| Raw least-significant-bit bits (`b`) | proportion, runs and correlation "OK" | **Fail** on every record (runs z from −9 to −35) | all |
| Bits from image comparison (`d`, V0 to V3) | same | **Fail** (deviations No. 2 and 3) | `-1506`, `-1515` |
| Von Neumann within each image pair (V4, V5, V6) | same; the fastest OK variant is kept | Exploration: only **V5** OK (1 pixel in 8, 1 row in 2) | `-1520` |
| Confirmation of V5 on fresh data | 64 blocks, raw bits OK | **OK**: 32,768 bits, 50.40% ones (z +1.46), runs z +1.17, correlation −0.006, byte χ² 255 (≈ 255 expected); ~460 raw bits/s, ~14 whitened bits/s (corrected on 6 Dec 2026, see COR-001). **Not confirmed at large scale: see below and COR-002.** | `releve-2026-11-29-1534` |
| Whitened bits (SHA-256) and `esp_random` control | OK | OK everywhere | all |

Tests: `code/analyse/releve-v0.4.py analyse <record>` (proportion of ones, runs test, lag-1 correlation, byte χ²).

## Follow-up, 29 November – 10 December 2026: long draws

Long-draw criterion (`protocole/critere-tirage-long-2026-11-30.md`, script `code/analyse/analyse_nuit.py`), applied to **all** raw bits of 1,024 blocks of 8,192 bits (8,388,608 bits): proportion of ones |z| < 3; runs |z| < 3; correlations at lags 1 to 16 each |z| < 4; byte χ² between 187 and 323. Each new method was written down **before** its measurement (deviations No. 5 to 8). Times are Paris time.

| Draw (record) | Method, firmware | Result | Main figures |
|---|---|---|---|
| 29-30 Nov, 22:12 → 03:51 (`nist-v5-2026-11-29-2212`) | V5, 0.2.0 | **Fail** | runs z +11.79, lag 1 −11.79 σ, byte χ² 381 |
| 5-6 Dec, 21:57 → 03:36 (`nist-v5-2026-12-05-2157`) | V5, 0.2.0 | **Fail** (same defect) | lag 1 −11.77 σ, byte χ² 372 |
| 6 Dec, diagnostics (`diag-comp`, `diag-diff`) | 0.2.0-diag1 and diag2 (exploratory) | Cause found: global light offset between images A and B of a pair (SD 0.18 grey level), not a link between neighbouring pixels (+0.01) | `analyses/diag-*` |
| 6 Dec, 08:26 → 09:58 (`nist-s4-2026-12-06-0826`) | S4 (deviation No. 5), 0.3.0 | **Fail** | lag 1 fixed (+2.53) but lags 2 to 8 up to +10.73 σ, byte χ² 338 |
| 6 Dec, 10:55 → 13:23 (`nist-s5-2026-12-06-1055`) | S5 (deviation No. 6), 0.3.1 | **Fail**, worse | runs z −9.51, lag 2 +16.98 σ, byte χ² 828 |
| 6 Dec, 17:28 → 19:35 (`releve-2026-12-06-*`) | set-up changes, 0.3.1 | Side-lit hat v0.4.1 tried then dropped (too dark); hat v0.3 refitted, **LED replaced**, middle diffuser removed; shot-noise criterion still met (R² 0.987) | `protocole/montage-2026-12-06.md` |
| 6-7 Dec, 21:30 → 03:13 (`nist-s4-montage2-2026-12-06-2130`) | **actually V5** (see below), 0.3.1, new set-up | **Fail** (V5 defect again) | lag 1 −11.08 σ, byte χ² 381 |
| 7 Dec, 20:22 → 21:56 (`nist-s6-2026-12-07-2022`) | **S6** (deviation No. 7), 0.3.2 | **Pass** | proportion z +2.24, runs z +1.53, worst lag −3.26, byte χ² 298 |
| 8 Dec, 08:28 → 10:02 (`nist-s6-confirmation-2026-12-08-0828`) | S6, 0.3.2, fresh data | **Pass** | proportion z −0.42, runs z +0.93, worst lag +3.72, byte χ² 289 |

**Method S6** (`flux6` command): 1 row in 2 and 1 pixel in 8 (as V5); 600 disjoint pairs of pixels 8 px apart per image pair; for pair (i, j): bit = (A_i − B_i) > (A_j − B_j), ties skipped, unusable pixels (0 or ≥ 250) skipped. A light offset common to the whole image cancels out. The pairs are visited in the fixed order (k × 347) mod 600 so that two successive bits come from distant places on the image. About 5.47 s per block: **about 1,500 raw bits/s and about 47 whitened bits/s** (calculation: 8,192 / 5.47 and 256 / 5.47, from the 100 Mbit draw), about 3.5 times faster than V5.

**Error found on 7 Dec (declared):** in firmwares 0.3.1 and 0.3.2 the `flux4` command was broken by mistake and fell back to V5. The records named `nist-s4-montage2-…` are therefore **V5** draws (no `src` field, about 110 image pairs per block instead of about 29). Not renamed; `protocole/correctif-2026-12-07-flux4.md` is authoritative. Method S4 was never measured on the 6 Dec set-up.

### NIST SP 800-22 battery on 100 Mbit of raw S6 bits (8-10 Dec)

- Draw of 8 Dec 22:37 → 9 Dec 17:17 (`nist-s6-batterie-2026-12-08-2237.jsonl.gz`), firmware 0.4.1, 12,288 S6 blocks = 100,663,296 raw bits; start and end checks OK. Criterion written **before** the draw (`protocole/critere-batterie-nist-2026-12-08.md`): 100 sequences of 1,000,000 bits, α = 0.01, sts 2.1.2 default parameters.
- **Result: 188 lines out of 188 pass** (no uniformity failure; lowest proportion 96/100, the minimum allowed). The PC's own generator (`os.urandom`) gave 187/188 twice with the same tool (`code/nist/rapport-temoin-urandom*.txt`).
- **Tool:** the official program (`assess.exe` from NIST sts 2.1.2) was compiled but Windows (Smart App Control) refuses to run it on the PC used. A Python rewrite following the official C code was used instead (`code/nist/nist_sts_py.py`), checked against **16 values published by NIST** (worked examples and appendix B on the expansion of e: 16/16, `code/nist/validation-2026-12-08.txt`). It is not `assess.exe` itself. It reads the 148 templates of `templates/template9` from the NIST archive (not redistributed here).
- **Reservation, block frequency test:** it passes, but its uniformity is 0.000216, just above the 0.0001 threshold; its p-values are too often high (blocks of 128 bits slightly *too* balanced).
- **Our own long-draw test on the same 100 Mbit** (analysis not set in advance; `analyses/nist-s6-batterie-2026-12-08-2237.jsonl.analyse.txt`; the "1,024 blocks" line fails only because there are 12,288): proportion OK (z +0.33), runs OK (z −2.16), but **lags 2 to 6 at −10.41, −7.63, −7.38, −9.95, −6.25 σ**, lags 14 to 16 positive (up to +5.89), byte χ² 456. This is a **small real structure: an anticorrelation of about −0.001 between nearby bits** (calculation: 10 / √100,000,000). It was already visible at about −3 σ at lags 2 and 6 in the two 8.4 Mbit S6 draws, which matches (×√12 ≈ 3.5). The NIST battery, which works on 1 Mbit sequences, only sees it through block frequency. Cause not known.
- **What may be written:** raw S6 bits pass the NIST SP 800-22 battery on 100 Mbit, with a weak anticorrelation between nearby bits (about −0.001) measurable on 100 Mbit. **Not**: "flawless raw bits", "certified", or "proven quantum randomness".

### Lottery (8 Dec)

Firmware 0.4.0 moves the `controle` and `tirage` commands from V5 to S6 (the output lines carry `"src":"S6"`). 0.4.0 crashed during `tirage` (stack overflow); fixed in **0.4.1** the same evening (`protocole/maj-0.4.0-loterie-S6.md`). The draw uses SHA-256 of fresh S6 blocks (8,192 raw bits → 256 bits); a correlation of the size above removes almost nothing from the available entropy. Test draw 6 from 49 successful (numbers without any value).

### Two control draws with the Eye online: not conclusive (13 Dec)

On 13 Dec the Eye was connected to Wi-Fi to feed the satirical "quantum generator" page of the newspaper site: every 5 minutes it pushes one block of 256 whitened bits (SHA-256 of a fresh S6 block) to a web server; nothing ever connects to the Eye. Before writing anything about it here, two control draws were run, each with its criterion written **before** the measurement (`protocole/critere-controle-wifi-2026-12-13.md` and `…-wifi-2-2026-12-13.md`): the 30 Nov criterion, unchanged, on 1,024 S6 blocks (8,388,608 raw bits), Eye on the PC by USB, 6 Dec set-up unchanged.

| Draw (record) | Firmware, radio | Result | Main figures |
|---|---|---|---|
| 13 Dec, 14:10 → 15:49 (`nist-s6-wifi-2026-12-13-1409`) | 0.5.0, Wi-Fi on the whole time | **Fail** | runs z **+3.74**; lag 1 −3.74 σ (limit 4), lags 4 to 7 −1.7 to −2.7; proportion z +1.25; byte χ² 273 |
| 13 Dec, 17:01 → 18:40 (`nist-s6-wifi2-2026-12-13-1701`) | 0.5.1, radio off during every measurement (on for a few seconds only to send, after the block) | **Fail** | lag 6 **−4.30 σ**, lags 1 to 8 all negative (−1.3 to −4.3); runs z +2.91; proportion z +0.69; byte χ² 276 |

- **Probable cause:** not the Wi-Fi, since the second draw fails with the radio off. These are the same negative correlations between nearby bits as on the 100 Mbit draw (about −0.001, see above). On 8.4 Mbit this effect gives about −3 σ per lag (calculation: 0.001 × √8,388,608 ≈ 2.9), right at the edge of the criterion: the 7 and 8 Dec draws passed narrowly, these two fail narrowly. This is an inference from the figures, not a demonstration; the cause of the anticorrelation itself is still unknown.
- **What it does not call into question:** the published records and results (nothing is edited); the whitened bits used by the lottery and shown on the page (SHA-256 of 8,192 raw bits into 256: a correlation of this size removes almost nothing from the available entropy); the shot-noise criterion (start and end checks passed in both draws).
- **What it does change:** the S6 raw bits do **not** pass the 30 Nov criterion reliably on 8.4 Mbit. It must not be written that "S6 passes with Wi-Fi", nor that the S6 raw bits are flawless.
- During the draws the Eye kept sending (16 and 15 blocks, all received): those lines (`"t":"w"`) are in the records; their blocks are not part of the analysed raw bits.

## Declared limitations

- **Seven** extraction variants were tried on 29 Nov (V0 to V6), then **four more methods** from 6 to 8 Dec (S4, S5, S6, and S7 written as a fallback but never measured): eight protocol deviations in all, each written before its measurement. S6 came from a hypothesis drawn from a record later found to be V5 (see the 7 Dec error): it stands only on its own fresh measurements.
- The level-1 V5 confirmation (32,768 bits) did not hold at 8.4 Mbit; this was only published on 10 Dec (COR-002).
- The two 8.4 Mbit S6 draws and the 100 Mbit draw were made on the 6 Dec set-up (new LED, 2 diffusers): not directly comparable with the draws of 29 Nov to 6 Dec.
- The NIST battery was run with a validated Python rewrite, not with NIST's own executable. A check with the official program (under Linux) remains possible.
- The sensor goes through an image signal processor that cannot be fully switched off; the least significant bit also carries thermal and read noise. No claim of "pure quantum" randomness is made: the curve only shows that shot noise dominates over the measured range.
- Two records are kept but carry no conclusion: `…-1942-interrompu` (322 blocks, wrong time limit) and `…-2128-abandonne` (7 blocks, stopped by hand). The first 8.4 Mbit draw has no analysis file from that night; `analyses/nist-v5-2026-11-29-2212.jsonl.analyse.txt` was produced on 10 Dec with the same script (same figures as reported on 30 Nov).
- The 100 Mbit record is published gzip-compressed (lossless, 26.2 MB uncompressed); its `.sha256` file is that of the uncompressed `.jsonl`, and `SHA256SUMS` gives that of the `.gz`.
- Firmwares 0.2.0 to 0.3.1 were not kept separately: their code (V5 `flux`, `controle`, `tirage`, `comp`, `diff`, S4, S5) is included unchanged in 0.3.3, apart from the broken `flux4` line of 0.3.1-0.3.2. Firmware 0.3.3 was never uploaded to the board (no S7 measurement); 0.4.1 is built on it. `code/analyse/sequence_08dec.ps1` is published with one local path replaced (marked in the file).
- The `led` field of the `i` command is fixed text in the program ("10 kOhm"): the resistor actually fitted is 470 Ω since 27 Nov.
- The 21 Nov records have a mis-encoded accent in their header ("Ã©"): left as they are.
- `releve-v0.4.py` prints `chi² octets nan` for 32-block whitened series: known display defect, not fixed in the published code.
- Sketch v0.1.6 was not kept separately: its V0-V3 variants are included unchanged in v0.1.7.
- The 16 Nov protocol is published with half a sentence removed (a reference to a non-public project), marked in the text.
- The source of firmwares 0.5.0 and 0.5.1 (used for the two 13 Dec draws) is not published for now. Their measurement functions (`flux6`, `controle`, S6 block) are those of 0.4.1, published here, unchanged; they only add the sending of whitened blocks over Wi-Fi.
- The protocol texts, analyses and the NIST tool's comments are in French.

## Contents

| Folder | Contents |
|---|---|
| `releves/` | raw `.jsonl` records, **failures included**, never edited: 22 from 21 to 29 Nov 2026, then 22 more from 29 Nov to 9 Dec (long draws, diagnostics, set-up of 6 Dec) and 2 control draws of 13 Dec, with the `.sha256` files written at the end of each long draw. One JSON line per board message plus a header line. |
| `analyses/` | output of `analyse_nuit.py` (long-draw criterion) and of the diagnostic scripts. |
| `protocole/` | 16 Nov protocol, deviations No. 1 to 8, long-draw criterion (30 Nov), set-up change (6 Dec), `flux4` correction (7 Dec), lottery update (8 Dec), NIST criterion (8 Dec) and result (10 Dec), criteria of the two control draws (13 Dec). |
| `code/oeil_solo/` | Arduino sketches v0.1 to v0.1.7 (except v0.1.6), 0.3.2, 0.3.3 and 0.4.1. |
| `code/analyse/` | `releve.py` v0.1 to v0.4; `enregistre.ps1` (and its 6 Dec version); long-draw recorder `nuit_nist.ps1` and its helpers; `analyse_nuit.py`; diagnostic scripts; `nist_analyse.py` (first attempt with the nistrng package, abandoned: that package rejected `os.urandom`). |
| `code/nist/` | `nist_sts_py.py` (NIST SP 800-22 battery, Python rewrite of sts 2.1.2), `valide_sts_py.py` and its output, `jsonl_vers_bin.py`, and the battery reports (Eye and `os.urandom` controls). |
| `boitier/` | printable enclosure: FreeCAD macros v0.1 to v0.3 and v0.4.1 (side-lit hat, dropped), OpenSCAD v0.1, STL files. The current set-up uses enclosure v0.3 with 2 diffusers. |
| `SHA256SUMS` | hashes of every file in the folder. |

Record → sketch: 21 Nov and 22 Nov 21:49 → v0.1.1; 22 Nov 22:01 to 27 Nov 09:03 → v0.1.2; 27 Nov 09:12 to 29 Nov 14:46 → v0.1.3; 29 Nov 14:53 and 14:57 → v0.1.4; 15:06 → v0.1.5; 15:15 → v0.1.6; 15:20 and 15:34 → v0.1.7; from 29 Nov 22:12, the firmware named in each record (field `oeil`, or the header line) (Paris time).

## Who did what

| Role | Who |
|---|---|
| Idea of the Eye, hardware, assembly, printing the enclosure, idea of enclosure v0.3 and of the side-lit hat, decisions at each deviation | Bran Brière (ORCID 0009-0003-0439-8028) |
| Protocol, deviations, sketches, analysis scripts, NIST tool, enclosure drawings, running the measurements on Bran's PC, analysis and writing | Claude (AI, Anthropic), credit only |

## Licence

Data and texts: CC BY 4.0. Code (sketches, scripts, macros): MIT.
