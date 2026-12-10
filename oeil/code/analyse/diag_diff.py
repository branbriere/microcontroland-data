"""Œil — diagnostic exploratoire n° 2 (06/12/2026) sur les différences A − B (commande « diff » de 0.2.0-diag2).
Mesure le mode commun de chaque paire d'images, puis essaie des façons de tirer les bits, hors ligne.
Usage : python diag_diff.py diag-diff-2026-12-06.jsonl"""
import json, math, sys
import numpy as np

L = [d for d in (json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.startswith('{')) if d.get('t') == 'dif']
D = np.array([[np.nan if ch == '.' else ord(ch) - ord('j') for ch in d['s']] for d in L], float).reshape(len(L), 60, 20)
mA = np.array([d['mA'] for d in L]); mB = np.array([d['mB'] for d in L])
print(f'{len(L)} paires d\'images ; pixels utiles {100 * np.isfinite(D).mean():.1f} % ; différences nulles {100 * np.nanmean(D == 0):.1f} %')
g = np.nanmean(D.reshape(len(L), -1), axis=1)
print(f'mode commun (moyenne de A − B par paire) : écart-type {g.std():.3f} niveaux de gris ; '
      f'corrélation avec mA − mB {np.corrcoef(g, mA - mB)[0, 1]:+.3f} ; écart-type de mA − mB {np.std(mA - mB):.3f}')
v = np.nanvar(D - g[:, None, None]); print(f'variance d\'une différence, mode commun retiré : {v:.3f} (bruit par pixel)')

R = D - g[:, None, None]   # mode commun retiré
def corr(a, b):
    m = np.isfinite(a) & np.isfinite(b); return np.corrcoef(a[m], b[m])[0, 1], m.sum()
for nom, a, b in [('8 px dans la ligne', R[:, :, :-1], R[:, :, 1:]), ('2 px plus bas', R[:, :-1, :], R[:, 1:, :]),
                  ('60 px plus bas', R[:, :-30, :], R[:, 30:, :])]:
    r, n = corr(a, b); print(f'  après retrait du mode commun, corrélation {nom:20s} : {r:+.4f} (z {r * math.sqrt(n):+.1f})')

def bilan(nom, bits, paires):
    b = np.array(bits, float); n = len(b); p = b.mean(); c = b - p
    z1 = (b.sum() - n / 2) / math.sqrt(n / 4); zc = (c[:-1] * c[1:]).sum() / (c * c).sum() * math.sqrt(n)
    zc2 = (c[:-2] * c[2:]).sum() / (c * c).sum() * math.sqrt(n)
    print(f'  {nom:58s} : {n:7d} bits ({n / paires:5.1f}/paire) · 1 : z {z1:+6.2f} · rang 1 : z {zc:+6.2f} · rang 2 : z {zc2:+6.2f}')

def vn(seq):
    out = []; att = None
    for c in seq:
        if c is None: continue
        if att is None: att = c; continue
        if att != c: out.append(att)
        att = None
    return out
sgn = lambda x: None if not np.isfinite(x) or x == 0 else int(x > 0)
P = len(L)
print('Tirages essayés (exploratoire, mêmes données) :')
bilan('V5 actuel : signe de A − B, von Neumann successif', [x for d in D for x in vn([sgn(v) for v in d.ravel()])], P)
bilan('S1 : signe de (d_i − d_j), i ligne r / j ligne r+30', [s for d in D for r in range(30) for c in range(20) for s in [sgn(d[r, c] - d[r + 30, c])] if s is not None], P)
bilan('S2 : comme S1, puis von Neumann', [x for d in D for x in vn([sgn(d[r, c] - d[r + 30, c]) for r in range(30) for c in range(20)])], P)
bilan('S3 : signe de (d − mode commun de la paire)', [s for k, d in enumerate(D) for v in d.ravel() for s in [sgn(v - g[k])] if s is not None], P)
bilan('S4 : signe de (d_i − d_j), i et j voisins (8 px), couples disjoints', [s for d in D for row in d for c in range(0, 20, 2) for s in [sgn(row[c] - row[c + 1])] if s is not None], P)
