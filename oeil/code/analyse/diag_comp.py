"""Œil — diagnostic exploratoire (06/12/2026) sur les comparaisons AVANT von Neumann (commande « comp » de 0.2.0-diag1).
Usage : python diag_comp.py diag-comp-2026-12-06.jsonl"""
import json, math, sys
import numpy as np

L = [d for d in (json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.startswith('{')) if d.get('t') == 'cmp']
G = np.array([[{'1': 1, '0': 0, '.': -1}[ch] for ch in d['s']] for d in L]).reshape(len(L), 60, 20)   # paire, ligne, colonne
print(f'{len(L)} paires d\'images, {G.size} comparaisons, {100 * (G < 0).mean():.1f} % sautées')

def corr(a, b):
    m = (a >= 0) & (b >= 0); a, b = a[m].astype(float), b[m].astype(float)
    r = np.corrcoef(a, b)[0, 1]; return r, r * math.sqrt(len(a)), len(a)

for nom, a, b in [('voisins dans la ligne (8 px)', G[:, :, :-1], G[:, :, 1:]),
                  ('voisins à 16 px', G[:, :, :-2], G[:, :, 2:]),
                  ('voisins à 32 px', G[:, :, :-4], G[:, :, 4:]),
                  ('ligne suivante (2 px plus bas)', G[:, :-1, :], G[:, 1:, :]),
                  ('60 px plus bas', G[:, :-30, :], G[:, 30:, :]),
                  ('même pixel, paire d\'images suivante', G[:-1], G[1:])]:
    r, z, n = corr(a, b); print(f'  corrélation, {nom:38s} : {r:+.4f} (z {z:+.1f}, n {n})')
f1 = np.array([(g[g >= 0] == 1).mean() for g in G]); n1 = np.array([(g >= 0).sum() for g in G])
print(f'  part de 1 par paire d\'images : écart-type {f1.std():.4f} (attendu au hasard {np.mean(np.sqrt(0.25 / n1)):.4f})')

def von_neumann(seq):
    out = []; att = -1
    for c in seq:
        if c < 0: continue
        if att < 0: att = c; continue
        if att != c: out.append(att)
        att = -1
    return out

def lag1(bits):
    b = np.array(bits, float); c = b - b.mean(); return float((c[:-1] * c[1:]).sum() / (c * c).sum() * math.sqrt(len(b))), len(b)

schemas = {
    'V5 (ordre de lecture, couples successifs)': lambda g: von_neumann(g.ravel()),
    'A : couple (ligne r, ligne r+30), même colonne': lambda g: [x for r in range(30) for c in range(20) for x in von_neumann([g[r, c], g[r + 30, c]])],
    'B : comme A, colonnes paires puis impaires': lambda g: [x for par in (0, 1) for r in range(30) for c in range(par, 20, 2) for x in von_neumann([g[r, c], g[r + 30, c]])],
    'C : comme A, une ligne sur deux (r pair)': lambda g: [x for r in range(0, 30, 2) for c in range(20) for x in von_neumann([g[r, c], g[r + 30, c]])],
}
for nom, f in schemas.items():
    bits = [x for g in G for x in f(g)]
    z, n = lag1(bits); p = np.mean(bits)
    print(f'  {nom:48s} : {n} bits, {100 * p:.2f} % de 1, corrélation de rang 1 z {z:+.2f}')
