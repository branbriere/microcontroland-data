"""Œil — critère du tirage long du 30/11/2026 (CRITERE-NUIT-2026-11-30.md), sur TOUS les bits bruts V5 d'un relevé « flux ».
Usage : python analyse_nuit.py releve.jsonl     ou     python analyse_nuit.py --temoin   (8 388 608 bits d'os.urandom)"""
import json, math, os, sys
import numpy as np

if sys.argv[1] == '--temoin':
    octets, blocs = os.urandom(1048576), 1024
else:
    D = [d for d in (json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.startswith('{')) if d.get('t') == 'f']
    octets, blocs = bytes.fromhex(''.join(d['brut'] for d in D)), len(D)
o = np.frombuffer(octets, dtype=np.uint8)
b = np.unpackbits(o).astype(float)
n = len(b)
p = b.mean()
z = (b.sum() - n / 2) / math.sqrt(n / 4)
runs = 1 + int((b[1:] != b[:-1]).sum())
zr = (runs - 2 * n * p * (1 - p)) / (2 * math.sqrt(n) * p * (1 - p))
c = b - p
v = (c * c).sum()
cor = [float((c[:-k] * c[k:]).sum() / v * math.sqrt(n)) for k in range(1, 17)]
e = len(o) / 256
chi = float(((np.bincount(o, minlength=256) - e) ** 2 / e).sum())
tests = [('1 024 blocs complets', blocs == 1024 and n == 8388608, f'{blocs} blocs, {n} bits'),
         ('proportion de 1, |z| < 3', abs(z) < 3, f'{100 * p:.4f} %, z {z:+.2f}'),
         ('séries, |z| < 3', abs(zr) < 3, f'z {zr:+.2f}'),
         ('corrélations, décalages 1 à 16, |z| < 4', max(map(abs, cor)) < 4, ' '.join(f'{x:+.2f}' for x in cor)),
         ('chi² des octets entre 187 et 323', 187 < chi < 323, f'{chi:.0f}')]
for nom, ok, val in tests:
    print(f'{"OK   " if ok else "ÉCHEC"} {nom} : {val}')
print('RÉSULTAT :', 'CONCLUANT' if all(t[1] for t in tests) else 'PAS CONCLUANT')
