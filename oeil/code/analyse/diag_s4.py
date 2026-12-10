"""Œil — diagnostic exploratoire n° 3 (06/12/2026) : cause des corrélations de rang 2 à 8 de S4.
Hypothèse : la lumière varie d'une image à l'autre de façon PROPORTIONNELLE (gain, pose, LED), pas seulement additive.
Avec la tache centrale (éclairage non uniforme), d = A − B contient alors β_p × I(pixel) : pour deux voisins i, j,
d_i − d_j garde un terme β_p × (I_i − I_j) commun à tout un secteur de l'image -> bits proches liés positivement.
Données : diag-diff-2026-12-06.jsonl (différences A − B) et la carte de lumière du 29/11 à 14 h 53 (même montage, pose 300).
Usage : python diag_s4.py diag-diff-2026-12-06.jsonl releve-2026-11-29-1453.jsonl"""
import json, math, sys
import numpy as np

L = [d for d in (json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.startswith('{')) if d.get('t') == 'dif']
D = np.array([[np.nan if ch == '.' else ord(ch) - ord('j') for ch in d['s']] for d in L], float).reshape(len(L), 60, 20)
C = [d for d in (json.loads(l) for l in open(sys.argv[2], encoding='utf-8') if l.startswith('{')) if d.get('t') == 'c' and d['pose'] == 300][0]
M = np.array(C['moy'], float).reshape(30, 40)                      # cases de 4 x 4 pixels
I = np.array([[M[yy // 4, xx // 4] for xx in range(0, 160, 8)] for yy in range(0, 120, 2)])   # éclairage sur la grille de S4
g = np.nanmean(D.reshape(len(L), -1), axis=1)
print(f'{len(L)} paires d\'images ; éclairage sur la grille : min {I.min():.0f}, max {I.max():.0f}, moyenne {I.mean():.1f}')

# 1) Pente β_p de d en fonction de I, paire par paire (après retrait du décalage additif)
Ic = I - I.mean()
beta = np.array([np.nansum((d - np.nanmean(d)) * Ic) / np.nansum(np.where(np.isfinite(d), Ic, 0) ** 2) for d in D])
se = math.sqrt(np.nanmean([np.nanvar(d) for d in D]) / (Ic ** 2).sum())
print(f'pente β (par niveau d\'éclairage) : écart-type entre paires {beta.std():.5f}, attendu par le seul bruit ≈ {se:.5f}')
print(f'corrélation entre β et le décalage moyen g : {np.corrcoef(beta, g)[0, 1]:+.3f}')

# 2) Les bits S4 suivent-ils le signe de β_p × (I_i − I_j) ?
acc = tot = 0; accF = totF = 0
for k, d in enumerate(D):
    for r in range(60):
        for c in range(0, 20, 2):
            di, dj = d[r, c], d[r, c + 1]
            if not (np.isfinite(di) and np.isfinite(dj)) or di == dj: continue
            dI = I[r, c] - I[r, c + 1]
            if dI == 0: continue
            ok = int((di > dj) == (beta[k] * dI > 0))
            if abs(dI) >= 8: acc += ok; tot += 1
            else: accF += ok; totF += 1
for nom, a, t in (('pente forte (|ΔI| ≥ 8)', acc, tot), ('pente faible (|ΔI| < 8)', accF, totF)):
    print(f'bits S4 dans le sens prédit, {nom} : {100 * a / t:.2f} % sur {t} (z {(a - t / 2) / math.sqrt(t / 4):+.1f})')
