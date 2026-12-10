"""Œil — batterie NIST SP 800-22 (paquet nistrng) sur les bits bruts V5 d'un relevé « flux » (écrit par Claude, 29/11/2026).
Usage : python nist_analyse.py nist-v5-....jsonl   [--temoin]   (--temoin : même taille tirée de os.urandom, pour comparer)
Écrit un rapport texte à côté du relevé. Un test « échoué » à 1 % est attendu environ 1 fois sur 100 par hasard."""
import json, sys, os, time
import numpy as np
from nistrng import SP800_22R1A_BATTERY, check_eligibility_all_battery, run_all_battery

def bits_du_releve(nom):
    blocs = [d for d in (json.loads(l) for l in open(nom, encoding='utf-8') if l.startswith('{')) if d.get('t') == 'f']
    octets = bytes.fromhex(''.join(b['brut'] for b in blocs))
    return np.unpackbits(np.frombuffer(octets, dtype=np.uint8)).astype(np.int8), len(blocs)

def lance(nom_serie, bits, sortie):
    elig = check_eligibility_all_battery(bits, SP800_22R1A_BATTERY)
    ligne = f'{nom_serie} : {len(bits)} bits, {len(elig)} tests éligibles sur {len(SP800_22R1A_BATTERY)}'
    print(ligne); sortie.append(ligne)
    t0 = time.time(); ok = 0
    for res, _ in run_all_battery(bits, elig, False):
        etat = 'réussi' if res.passed else 'ÉCHOUÉ'; ok += res.passed
        l = f'  {res.name:45s} p = {res.score:.4f}  {etat}'; print(l); sortie.append(l)
    l = f'  bilan : {ok}/{len(elig)} réussis ({time.time() - t0:.0f} s)'; print(l); sortie.append(l)

if __name__ == '__main__':
    nom = sys.argv[1]
    bits, nb = bits_du_releve(nom)
    sortie = [f'Relevé : {os.path.basename(nom)} ({nb} blocs V5)']
    lance('bits bruts V5 de l\'Œil', bits, sortie)
    # Témoin TOUJOURS lancé (29/11) : sur 262 144 bits d'os.urandom, nistrng 1.2.3 a « échoué » 4 tests sur 12
    # (DFT, Serial, Approximate Entropy, Random Excursion) : défauts de l'outil. Un test n'est retenu que s'il réussit sur le témoin.
    if True:
        t = np.unpackbits(np.frombuffer(os.urandom(len(bits) // 8), dtype=np.uint8)).astype(np.int8)
        lance('témoin os.urandom (même taille)', t, sortie)
    open(nom + '.nist.txt', 'w', encoding='utf-8').write('\n'.join(sortie) + '\n')
