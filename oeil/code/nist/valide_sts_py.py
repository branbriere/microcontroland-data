# Validation de nist_sts_py.py contre les valeurs publiées par le NIST (SP 800-22 : exemples de la section 2 et annexe B,
# lues dans la copie govinfo du document, version 2001 dont les formules de ces tests n'ont pas changé dans sts 2.1.2).
# Écrit par Claude, 08/12/2026. Usage : python -I -X utf8 valide_sts_py.py
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nist_sts_py as T

ICI = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ICI, "source", "sts-2.1.2", "sts-2.1.2", "data")
b = lambda s: np.array([int(c) for c in s if c in "01"], dtype=np.uint8)

E100 = b("1100100100001111110110101010001000100001011010001100001000110100110001001100011001100010100010111000")
R128 = b("11001100000101010110110001001100111000000000001001001101010100010001001111010110100000001101011111001100111001101101100010110010")
e = T.lire(os.path.join(DATA, "data.e"), 1000000, 1, True)[0]
print("data.e : 1 000 000 premiers bits lus ; 1 =", int(e.sum()))

cas = [
    ("Fréquence, 100 bits (2.1.8)", T.frequency(E100)[0], 0.109599),
    ("Séries, 100 bits (2.3.8)", T.runs(E100)[0], 0.500798),
    ("Plus longue série, 128 bits (2.4.8)", T.longest_run(R128)[0], 0.180609),
    ("Entropie approchée m = 2, 100 bits (2.12.8)", T.approximate_entropy(E100, 2)[0], 0.235301),
    ("Rang, 100 000 bits de e (2.5.8)", T.rank(e[:100000])[0], 0.532069),
    ("Complexité linéaire M = 1000, e (2.10.8)", T.linear_complexity(e, 1000)[0], 0.845406),
    ("Gabarit chevauchant m = 9, e (2.8.8)", T.overlapping(e)[0], 0.110434),
    ("Fréquence, e (annexe B)", T.frequency(e)[0], 0.953749),
    ("Fréquence par bloc M = 100, e (annexe B, M = 100 dans la version 2001)", T.block_frequency(e, 100)[0], 0.619340),
    ("Sommes cumulées avant, e (annexe B)", T.cusum(e)[0], 0.669887),
    ("Séries, e (annexe B)", T.runs(e)[0], 0.561917),
    ("Plus longue série M = 10000, e (annexe B)", T.longest_run(e)[0], 0.718945),
    ("Rang, e (annexe B)", T.rank(e)[0], 0.306156),
    ("Gabarit non chevauchant 000000001, e (annexe B)", T.nonoverlapping(e)[0], 0.078790),
    ("Universel L = 7, Q = 1280, e (annexe B)", T.universal(e)[0], 0.282568),
    ("Complexité linéaire M = 500, e (annexe B)", T.linear_complexity(e, 500)[0], 0.826335),
]
ok = 0
for nom, p, ref in cas:
    bon = abs(p - ref) < 2e-6 * max(1, 1 / max(ref, 1e-9)) or abs(p - ref) < 1e-5
    ok += bon
    print(f"{'OK ' if bon else 'ÉCART'}  {nom:52s} calculé {p:.6f}  publié {ref:.6f}")
print(f"\n{ok}/{len(cas)} valeurs publiées retrouvées.")
print("\nPour information (valeurs de la version 2001 dont la formule a changé depuis, ou paramètres différents) :")
print(f"  Sommes cumulées arrière e : {T.cusum(e)[1]:.6f}")
print(f"  FFT e : {T.dft(e)[0]:.6f}   (2001 : 0.443864, ancienne formule)")
print(f"  Entropie approchée m = 5, e : {T.approximate_entropy(e, 5)[0]:.6f}   (2001 : 0.361688)")
print(f"  Série m = 5, e : {T.serial(e, 5)}   (2001 : 0.225783)")
print(f"  Série m = 16, e : {T.serial(e, 16)}")
print(f"  Excursions x = +1, e : {T.random_excursions(e)[4]:.6f}   (2001 : 0.778616)")
print(f"  Variante x = -1, e : {T.random_excursions_variant(e)[8]:.6f}   (2001 : 0.826009)")
print(f"  Entropie approchée m = 10, e : {T.approximate_entropy(e, 10)[0]:.6f}")
