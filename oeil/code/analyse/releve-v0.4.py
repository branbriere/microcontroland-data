#!/usr/bin/env python3
"""Œil à détection quantique — relevé brut et contrôles (v0.4, 29/11/2026 : analyse par variante de « d », écart n° 3 ; v0.3 : + tests des bits « d », écart n° 2 ; v0.2, 27/11/2026 : v0.1 du 16/11 + critère « pixels utiles » de l'écart n° 1).
Enregistrer :  python3 releve.py enregistre COM5 p n b r      (pip install pyserial ; port : COM5 sous Windows)
               -> releve-AAAA-MM-JJ-HHMM.jsonl : chaque ligne envoyée par la carte, telle quelle, + une ligne d'en-tête.
Analyser :     python3 releve.py analyse releve-....jsonl
Le fichier .jsonl est le relevé BRUT : il n'est jamais retouché (une erreur = un nouveau relevé)."""
import json, sys, time, math, datetime

def enregistre(port, cmds):
    import serial
    s = serial.Serial(port, 115200, timeout=5); time.sleep(2); s.reset_input_buffer()
    nom = datetime.datetime.now().strftime('releve-%Y-%m-%d-%H%M.jsonl')
    with open(nom, 'w', encoding='utf-8') as f:
        f.write(json.dumps({'t': 'entete', 'debut': datetime.datetime.now().astimezone().isoformat(), 'commandes': cmds}) + '\n')
        for c in ['i'] + cmds:
            s.write((c + '\n').encode()); vide = 0
            while vide < 2:
                l = s.readline().decode('utf-8', 'replace').strip()
                if not l: vide += 1; continue
                f.write(l + '\n'); print(l[:100])
    print('écrit :', nom)

def bitsde(h): return [(b >> k) & 1 for b in bytes.fromhex(h) for k in range(7, -1, -1)]

def tests(nom, bits):
    n = len(bits)
    if n < 1000: print(f'  {nom} : trop peu de bits ({n})'); return
    un = sum(bits); z = (un - n / 2) / math.sqrt(n / 4)
    runs = 1 + sum(bits[i] != bits[i - 1] for i in range(1, n)); p = un / n
    zr = (runs - 2 * n * p * (1 - p)) / (2 * math.sqrt(n) * p * (1 - p)) if 0 < p < 1 else float('nan')
    m = sum(bits) / n; c = sum((bits[i] - m) * (bits[i + 1] - m) for i in range(n - 1)) / max(1e-9, sum((b - m) ** 2 for b in bits))
    oct_ = [int(''.join(map(str, bits[i:i + 8])), 2) for i in range(0, n - 7, 8)]; e = len(oct_) / 256
    chi = sum((oct_.count(v) - e) ** 2 / e for v in range(256)) if e >= 5 else float('nan')
    ok = abs(z) < 3 and abs(zr) < 3 and abs(c) < 3 / math.sqrt(n)
    print(f'  {nom} : {n} bits · uns {100*p:.2f} % (z {z:+.2f}) · séries z {zr:+.2f} · corrélation {c:+.4f} · chi² octets {chi:.0f} (≈255 attendu, {len(oct_)} octets) → {"OK" if ok else "À REGARDER"}')

def droite(pts):
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts); sxy = sum((x - mx) * (y - my) for x, y in pts)
    a = sxy / sxx if sxx else float('nan'); b = my - a * mx
    ss = sum((y - my) ** 2 for _, y in pts); r2 = 1 - sum((y - a * x - b) ** 2 for x, y in pts) / ss if ss else float('nan')
    return a, b, r2

def analyse(nom):
    L = [json.loads(l) for l in open(nom, encoding='utf-8') if l.strip().startswith('{')]
    for t, titre in (('p', 'LED allumée'), ('n', 'LED éteinte (témoin)')):
        pts = [(d['moyenne'], d['variance']) for d in L if d.get('t') == t and d['satures'] < 100 and (t == 'n' or 10 < d['moyenne'] < 240)]
        if t == 'n' and pts:
            print(f'{titre} : moyenne {sum(x for x, _ in pts)/len(pts):.2f}, variance {min(y for _, y in pts):.3f} à {max(y for _, y in pts):.3f} ({len(pts)} poses)')
        elif len(pts) >= 3:
            a, b, r2 = droite(pts)
            print(f'{titre} : variance = {a:.4f} × moyenne + {b:.3f} (R² {r2:.3f}, {len(pts)} poses)')
    # releve.py 0.2 — écart au protocole n° 1 (27/11/2026, ECART-PROTOCOLE-v0.1.3.md) : critère sur les pixels utiles
    pu = [(d['moyenne_u'], d['variance_u']) for d in L if d.get('t') == 'p' and 'utiles' in d and d['utiles'] >= 9600 and 10 < d['moyenne_u'] < 240]
    if any('utiles' in d for d in L):
        if len(pu) >= 5:
            a, b, r2 = droite(pu)
            ok = r2 >= 0.95 and a > 0
            print(f'LED allumée, pixels utiles (écart n° 1) : variance_u = {a:.4f} × moyenne_u + {b:.3f} (R² {r2:.3f}, {len(pu)} poses) → {"CRITÈRE ATTEINT" if ok else "CRITÈRE NON ATTEINT"}')
        else:
            print(f'LED allumée, pixels utiles (écart n° 1) : {len(pu)} pose(s) conforme(s) sur 5 requises → critère non évaluable')
    print('Lecture : LED allumée, une droite qui monte (R² proche de 1) = bruit de grenaille dominant (variance ∝ moyenne).')
    print('          LED éteinte, une variance basse et plate = bruit de lecture seul.')
    tests('bits bruts (bit faible des pixels)', [b for d in L if d.get('t') == 'b' for b in bitsde(d['brut64'])])
    tests("bits blanchis de l'Œil", [b for d in L if d.get('t') == 'b' for b in bitsde(d['bits'])])
    # releve.py 0.4 — écart n° 3 : une analyse par variante de « d » (champ var absent = V0), avec le débit de bits bruts
    for v in sorted({d.get('var', 0) for d in L if d.get('t') == 'd'}):
        D = [d for d in L if d.get('t') == 'd' and d.get('var', 0) == v]
        debit = 8192 * (len(D) - 1) / ((D[-1]['ms'] - D[0]['ms']) / 1000) if len(D) > 1 and D[-1]['ms'] > D[0]['ms'] else float('nan')
        print(f'  variante V{v} de d : {len(D)} blocs · {debit:.0f} bits bruts par seconde')
        tests(f'bits bruts de d, V{v}', [b for d in D for b in bitsde(d['brut64'])])
        tests(f'bits blanchis de d, V{v}', [b for d in D for b in bitsde(d['bits'])])
    tests('témoin esp_random', [b for d in L if d.get('t') == 'r' for b in bitsde(d['bits'])])
    print('Ces tests sont un premier contrôle, pas une certification (pour cela : batterie NIST SP 800-22 ou dieharder sur plusieurs Mo).')

if __name__ == '__main__':
    if sys.argv[1] == 'enregistre': enregistre(sys.argv[2], sys.argv[3:] or ['p', 'n', 'b', 'r'])
    else: analyse(sys.argv[2])
