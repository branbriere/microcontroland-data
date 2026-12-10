# Batterie NIST SP 800-22 rév. 1a en Python (numpy, scipy), réécrite d'après le code officiel sts 2.1.2
# (mêmes formules, mêmes paramètres par défaut, mêmes arrondis), parce que Smart App Control bloque assess.exe sur BranP.
# Écrit par Claude le 08/12/2026 pour l'Œil quantique. Validation : voir valide_sts_py.py.
#
# Usage :
#   python -I -X utf8 nist_sts_py.py FICHIER.bin [--flux 100] [--n 1000000] [--ascii] [--sortie rapport.txt]
# Paramètres (défauts de sts 2.1.2) : fréquence par bloc M = 128, gabarits non chevauchants m = 9 (148 gabarits),
# gabarit chevauchant m = 9, entropie approchée m = 10, série m = 16, complexité linéaire M = 500, universel L = 7, Q = 1280.
import sys, math, argparse, os
import numpy as np
from scipy.special import gammaincc, erfc, gammaln
from scipy.stats import norm

ALPHA = 0.01
ICI = os.path.dirname(os.path.abspath(__file__))
TEMPLATE9 = os.path.join(ICI, "source", "sts-2.1.2", "sts-2.1.2", "templates", "template9")


def cdiv(a, b):  # division entière du C (troncature vers zéro)
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


def igamc(a, x):
    return float(gammaincc(a, x))


# 1. Fréquence
def frequency(e):
    n = len(e); s = 2 * int(e.sum()) - n
    return [math.erfc(abs(s) / math.sqrt(n) / math.sqrt(2))]


# 2. Fréquence par bloc
def block_frequency(e, M=128):
    n = len(e); N = n // M
    pi = e[:N * M].reshape(N, M).mean(axis=1)
    chi2 = 4.0 * M * float(((pi - 0.5) ** 2).sum())
    return [igamc(N / 2.0, chi2 / 2.0)]


# 3. Sommes cumulées (avant, arrière)
def cusum(e):
    n = len(e); S = np.cumsum(2 * e.astype(np.int64) - 1)
    sup, inf = int(S.max()), int(S.min())
    z = max(sup, -inf); zrev = max(sup - int(S[-1]), int(S[-1]) - inf)
    out = []
    for zz in (z, zrev):
        s1 = 0.0
        for k in range(cdiv(cdiv(-n, zz) + 1, 4), cdiv(cdiv(n, zz) - 1, 4) + 1):
            s1 += norm.cdf((4 * k + 1) * zz / math.sqrt(n)) - norm.cdf((4 * k - 1) * zz / math.sqrt(n))
        s2 = 0.0
        for k in range(cdiv(cdiv(-n, zz) - 3, 4), cdiv(cdiv(n, zz) - 1, 4) + 1):
            s2 += norm.cdf((4 * k + 3) * zz / math.sqrt(n)) - norm.cdf((4 * k + 1) * zz / math.sqrt(n))
        out.append(1.0 - s1 + s2)
    return out


# 4. Séries
def runs(e):
    n = len(e); p = float(e.mean())
    if abs(p - 0.5) > 2.0 / math.sqrt(n):
        return [0.0]
    V = 1 + int((e[1:] != e[:-1]).sum())
    return [math.erfc(abs(V - 2.0 * n * p * (1 - p)) / (2.0 * p * (1 - p) * math.sqrt(2 * n)))]


# 5. Plus longue série de 1 dans un bloc
def longest_run(e):
    n = len(e)
    if n < 128: return [None]
    if n < 6272:
        K, M, V, pi = 3, 8, [1, 2, 3, 4], [0.21484375, 0.3671875, 0.23046875, 0.1875]
    elif n < 750000:
        K, M, V, pi = 5, 128, [4, 5, 6, 7, 8, 9], [0.1174035788, 0.242955959, 0.249363483, 0.17517706, 0.102701071, 0.112398847]
    else:
        K, M, V, pi = 6, 10000, [10, 11, 12, 13, 14, 15, 16], [0.0882, 0.2092, 0.2483, 0.1933, 0.1208, 0.0675, 0.0727]
    N = n // M; nu = [0] * (K + 1)
    for i in range(N):
        b = e[i * M:(i + 1) * M]
        # plus longue série de 1 du bloc
        d = np.diff(np.concatenate(([0], b.astype(np.int8), [0])))
        st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        v = int((en - st).max()) if len(st) else 0
        if v < V[0]: nu[0] += 1
        elif v > V[K]: nu[K] += 1
        else: nu[v - V[0]] += 1
    chi2 = sum((nu[i] - N * pi[i]) ** 2 / (N * pi[i]) for i in range(K + 1))
    return [igamc(K / 2.0, chi2 / 2.0)]


# 6. Rang des matrices binaires 32 x 32
def _rank_prob(r, M=32, Q=32):
    prod = 1.0
    for i in range(r):
        prod *= ((1 - 2.0 ** (i - Q)) * (1 - 2.0 ** (i - M))) / (1 - 2.0 ** (i - r))
    return 2.0 ** (r * (Q + M - r) - M * Q) * prod


def rank(e):
    n = len(e); N = n // 1024
    if N == 0: return [None]
    bits = e[:N * 1024].reshape(N, 32, 32)
    rows = (bits.astype(np.uint64) << np.arange(31, -1, -1, dtype=np.uint64)).sum(axis=2).astype(np.uint64)  # (N, 32)
    rk = np.zeros(N, dtype=np.int64); idx = np.arange(32); ar = np.arange(N)
    for col in range(32):
        mask = np.uint64(1 << (31 - col))
        has = (rows & mask) != 0
        cand = has & (idx[None, :] >= rk[:, None])
        anyp = cand.any(axis=1)
        piv = np.argmax(cand, axis=1)
        sel = ar[anyp]; r0 = rk[anyp]; pv = piv[anyp]
        a = rows[sel, r0].copy(); b = rows[sel, pv].copy()
        rows[sel, r0] = b; rows[sel, pv] = a                                     # échange : pivot à la ligne rk
        prow = rows[sel, r0]
        hit = ((rows[sel] & mask) != 0) & (idx[None, :] != r0[:, None])
        rows[sel] = np.where(hit, rows[sel] ^ prow[:, None], rows[sel])          # élimination
        rk[anyp] += 1
    p32, p31 = _rank_prob(32), _rank_prob(31); p30 = 1 - (p32 + p31)
    F32 = int((rk == 32).sum()); F31 = int((rk == 31).sum()); F30 = N - F32 - F31
    chi2 = (F32 - N * p32) ** 2 / (N * p32) + (F31 - N * p31) ** 2 / (N * p31) + (F30 - N * p30) ** 2 / (N * p30)
    return [math.exp(-chi2 / 2.0)]


# 7. Transformée de Fourier discrète (spectrale)
def dft(e):
    n = len(e); X = 2.0 * e - 1.0
    m = np.abs(np.fft.rfft(X))[: n // 2]
    T = math.sqrt(2.995732274 * n)
    N0 = 0.95 * n / 2.0; N1 = float((m < T).sum())
    d = (N1 - N0) / math.sqrt(n / 4.0 * 0.95 * 0.05)
    return [math.erfc(abs(d) / math.sqrt(2.0))]


# Fenêtres de m bits (valeur entière, bit de tête = poids fort)
def _windows(e, m, wrap=False):
    x = np.concatenate((e, e[:m - 1])) if wrap else e
    L = len(x) - m + 1
    w = np.zeros(L, dtype=np.int64)
    for j in range(m):
        w = (w << 1) | x[j:j + L].astype(np.int64)
    return w


# 8. Gabarits non chevauchants (m = 9, 148 gabarits apériodiques, N = 8 blocs)
_TPL = None
def nonoverlapping(e, m=9):
    global _TPL
    if _TPL is None:
        _TPL = [int("".join(l.split()), 2) for l in open(TEMPLATE9) if l.strip()]
    n = len(e); N = 8; M = n // N
    lam = (M - m + 1) / 2.0 ** m
    var = M * (1.0 / 2.0 ** m - (2.0 * m - 1.0) / 2.0 ** (2.0 * m))
    out = []
    wins = [_windows(e[j * M:(j + 1) * M], m) for j in range(N)]
    for t in _TPL:
        # un gabarit apériodique ne peut pas se chevaucher lui-même : le comptage glouton de sts = nombre de positions
        W = np.array([int((w == t).sum()) for w in wins], dtype=float)
        chi2 = float(((W - lam) ** 2).sum() / var)
        out.append(igamc(N / 2.0, chi2 / 2.0))
    return out


# 9. Gabarit chevauchant (m = 9, B = 111111111, M = 1032)
def _Pr(u, eta):
    if u == 0: return math.exp(-eta)
    return sum(math.exp(-eta - u * math.log(2) + l * math.log(eta) - gammaln(l + 1) + gammaln(u) - gammaln(l) - gammaln(u - l + 1))
               for l in range(1, u + 1))


def overlapping(e, m=9):
    n = len(e); M = 1032; N = n // M; K = 5
    lam = (M - m + 1) / 2.0 ** m; eta = lam / 2.0
    pi = [_Pr(i, eta) for i in range(K)]; pi.append(1 - sum(pi))
    nu = [0] * (K + 1)
    full = (1 << m) - 1
    for i in range(N):
        W = int((_windows(e[i * M:(i + 1) * M], m) == full).sum())
        nu[W if W <= 4 else K] += 1
    chi2 = sum((nu[i] - N * pi[i]) ** 2 / (N * pi[i]) for i in range(K + 1))
    return [igamc(K / 2.0, chi2 / 2.0)]


# 10. Universel de Maurer
def universal(e):
    n = len(e)
    expected = [0, 0, 0, 0, 0, 0, 5.2177052, 6.1962507, 7.1836656, 8.1764248, 9.1723243, 10.170032, 11.168765, 12.168070, 13.167693, 14.167488, 15.167379]
    variance = [0, 0, 0, 0, 0, 0, 2.954, 3.125, 3.238, 3.311, 3.356, 3.384, 3.401, 3.410, 3.416, 3.419, 3.421]
    L = 5
    for lim, l in ((387840, 6), (904960, 7), (2068480, 8), (4654080, 9), (10342400, 10), (22753280, 11), (49643520, 12),
                   (107560960, 13), (231669760, 14), (496435200, 15), (1059061760, 16)):
        if n >= lim: L = l
    if L < 6: return [None]
    Q = 10 * 2 ** L; K = int(math.floor(n / L) - Q)
    c = 0.7 - 0.8 / L + (4 + 32.0 / L) * pow(K, -3.0 / L) / 15.0     # comme universal.c
    sigma = c * math.sqrt(variance[L] / K)
    blocks = e[:(Q + K) * L].reshape(Q + K, L).astype(np.int64)
    dec = (blocks << np.arange(L - 1, -1, -1)).sum(axis=1)
    T = np.zeros(2 ** L, dtype=np.int64)
    for i in range(1, Q + 1): T[dec[i - 1]] = i
    s = 0.0
    dd = dec[Q:Q + K].tolist(); Tl = T.tolist(); lg = math.log
    for i, v in enumerate(dd, start=Q + 1):
        s += lg(i - Tl[v]); Tl[v] = i
    phi = s / math.log(2) / K
    return [math.erfc(abs(phi - expected[L]) / (math.sqrt(2) * sigma))]


# 11. Entropie approchée (m = 10)
def _phi(e, m):
    if m == 0: return 0.0
    n = len(e)
    c = np.bincount(_windows(e, m, wrap=True), minlength=2 ** m).astype(float)
    c = c[c > 0] / n
    return float((c * np.log(c)).sum())


def approximate_entropy(e, m=10):
    n = len(e)
    apen = _phi(e, m) - _phi(e, m + 1)
    chi2 = 2.0 * n * (math.log(2) - apen)
    return [igamc(2 ** (m - 1), chi2 / 2.0)]


# 12-13. Excursions aléatoires et variante
_PI_RE = {1: [0.5000000000, 0.25000000000, 0.12500000000, 0.06250000000, 0.03125000000, 0.0312500000],   # randomExcursions.c
          2: [0.7500000000, 0.06250000000, 0.04687500000, 0.03515625000, 0.02636718750, 0.0791015625],
          3: [0.8333333333, 0.02777777778, 0.02314814815, 0.01929012346, 0.01607510288, 0.0803755143],
          4: [0.8750000000, 0.01562500000, 0.01367187500, 0.01196289063, 0.01046752930, 0.0732727051]}


def _cycles(e):
    Sk = np.cumsum(2 * e.astype(np.int64) - 1)
    S = np.concatenate((np.zeros(1, np.int64), Sk, np.zeros(1 if Sk[-1] != 0 else 0, np.int64)))   # comme sts : J = zéros de S_k, + 1 si S_n != 0
    zeros = np.flatnonzero(S == 0)
    J = len(zeros) - 1
    return S, zeros, J


def random_excursions(e, cyc=None):
    n = len(e); S, zeros, J = cyc or _cycles(e)
    if J < max(0.005 * math.sqrt(n), 500): return [None] * 8
    # pour chaque cycle (entre deux zéros), nombre de visites à chaque état x
    cid = np.searchsorted(zeros, np.arange(len(S)), side="right") - 1   # cycle de chaque position
    cid = np.minimum(cid, J - 1)
    out = []
    for x in (-4, -3, -2, -1, 1, 2, 3, 4):
        visits = np.bincount(cid[S == x], minlength=J)
        k = np.minimum(visits, 5)
        nu = np.bincount(k, minlength=6)
        pi = _PI_RE[abs(x)]
        chi2 = sum((nu[i] - J * pi[i]) ** 2 / (J * pi[i]) for i in range(6))
        out.append(igamc(2.5, chi2 / 2.0))
    return out


def random_excursions_variant(e, cyc=None):
    n = len(e); S, zeros, J = cyc or _cycles(e)
    if J < max(0.005 * math.sqrt(n), 500): return [None] * 18
    out = []
    for x in list(range(-9, 0)) + list(range(1, 10)):
        xi = int((S == x).sum())
        out.append(math.erfc(abs(xi - J) / math.sqrt(2.0 * J * (4.0 * abs(x) - 2))))
    return out


# 14. Complexité linéaire (M = 500), Berlekamp-Massey avec entiers Python comme ensembles de bits
def _bm(bits):
    # Berlekamp-Massey sur GF(2). C : bit j = coefficient c_j (c_0 = 1). sr : bit j = s_{i-j} (bits lus, le plus récent en bit 0).
    C = 1; B = 1; L = 0; m = -1; sr = 0
    for i, b in enumerate(bits):
        sr = (sr << 1) | b
        if (C & sr).bit_count() & 1:      # discordance d = somme c_j s_{i-j}
            T = C
            C ^= B << (i - m)
            if 2 * L <= i:
                L = i + 1 - L; m = i; B = T
    return L


def linear_complexity(e, M=500):
    n = len(e); N = n // M; K = 6
    pi = [0.01047, 0.03125, 0.125, 0.5, 0.25, 0.0625, 0.020833]   # valeurs exactes du code sts 2.1.2
    nu = [0] * 7
    sign = -1.0 if M % 2 else 1.0
    mu = M / 2.0 + (9.0 + (-1.0) ** (M + 1)) / 36.0 - 1.0 / 2.0 ** M * (M / 3.0 + 2.0 / 9.0)
    for i in range(N):
        L = _bm(e[i * M:(i + 1) * M].tolist())
        T = sign * (L - mu) + 2.0 / 9.0
        if T <= -2.5: nu[0] += 1
        elif T <= -1.5: nu[1] += 1
        elif T <= -0.5: nu[2] += 1
        elif T <= 0.5: nu[3] += 1
        elif T <= 1.5: nu[4] += 1
        elif T <= 2.5: nu[5] += 1
        else: nu[6] += 1
    chi2 = sum((nu[i] - N * pi[i]) ** 2 / (N * pi[i]) for i in range(K + 1))
    return [igamc(K / 2.0, chi2 / 2.0)]


# 15. Série (m = 16)
def _psi2(e, m):
    if m <= 0: return 0.0
    n = len(e)
    c = np.bincount(_windows(e, m, wrap=True), minlength=2 ** m).astype(float)
    return float((c ** 2).sum() * 2 ** m / n - n)


def serial(e, m=16):
    p0, p1, p2 = _psi2(e, m), _psi2(e, m - 1), _psi2(e, m - 2)
    d1 = p0 - p1; d2 = p0 - 2.0 * p1 + p2
    return [igamc(2 ** (m - 1) / 2.0, d1 / 2.0), igamc(2 ** (m - 2) / 2.0, d2 / 2.0)]


TESTS = [("Frequency", frequency), ("BlockFrequency", block_frequency), ("CumulativeSums", cusum), ("Runs", runs),
         ("LongestRun", longest_run), ("Rank", rank), ("FFT", dft), ("NonOverlappingTemplate", nonoverlapping),
         ("OverlappingTemplate", overlapping), ("Universal", universal), ("ApproximateEntropy", approximate_entropy),
         ("RandomExcursions", None), ("RandomExcursionsVariant", None), ("LinearComplexity", linear_complexity),
         ("Serial", serial)]


def tous_les_tests(e):
    res = {}
    cyc = _cycles(e)
    for nom, f in TESTS:
        if nom == "RandomExcursions": res[nom] = random_excursions(e, cyc)
        elif nom == "RandomExcursionsVariant": res[nom] = random_excursions_variant(e, cyc)
        else: res[nom] = f(e)
    return res


def lire(fichier, n, flux, ascii_):
    if ascii_:
        txt = open(fichier, "rb").read()
        d = np.frombuffer(txt, dtype=np.uint8)
        d = d[(d == 48) | (d == 49)] - 48
        bits = d.astype(np.uint8)
    else:
        bits = np.unpackbits(np.fromfile(fichier, dtype=np.uint8))
    if len(bits) < n * flux:
        raise SystemExit(f"Pas assez de bits : {len(bits)} pour {flux} flux de {n}")
    return [bits[i * n:(i + 1) * n] for i in range(flux)]


def rapport(resultats, n, sortie):
    # resultats : liste (un par flux) de dict nom -> liste de p-valeurs
    lignes = []
    lignes.append(f"Batterie NIST SP 800-22 (réécriture Python de sts 2.1.2) : {len(resultats)} flux de {n} bits, alpha = {ALPHA}")
    lignes.append("   C1  C2  C3  C4  C5  C6  C7  C8  C9 C10   P-VALUE(unif.)  PROPORTION  TEST")
    echecs = 0; total = 0; detail = []
    for nom, _ in TESTS:
        k = len(resultats[0][nom])
        for j in range(k):
            # comme computeMetrics (assess.c) : p-valeurs arrondies à 6 décimales ; pour les excursions, seuls les flux
            # applicables (p > 0) comptent ; seuils de proportion tronqués à l'entier ; échec aussi au-dessus du maximum.
            ps = [round(r[nom][j], 6) for r in resultats if r[nom][j] is not None]
            if nom.startswith("RandomExcursions"): ps = [p for p in ps if p > 0]
            s = len(ps)
            if s == 0:
                lignes.append(f"   (non applicable)                                          {nom}"); continue
            hist = [0] * 10
            for p in ps: hist[min(int(math.floor(p * 10)), 9)] += 1
            hist = np.array(hist)
            exp = s // 10
            if exp:
                chi2 = float(((hist - exp) ** 2 / exp).sum()); punif = igamc(9 / 2.0, chi2 / 2.0)
            else:
                punif = 0.0
            ok = sum(1 for p in ps if p >= ALPHA)
            phat = 1 - ALPHA
            mini = int((phat - 3 * math.sqrt(phat * ALPHA / s)) * s)
            maxi = int((phat + 3 * math.sqrt(phat * ALPHA / s)) * s)
            prop_ok = mini <= ok <= maxi
            unif_ok = (punif >= 0.0001) if exp else True
            total += 1
            marque = ""
            if not prop_ok or not unif_ok:
                echecs += 1; marque = "  *" + (" proportion" if not prop_ok else "") + (" uniformité" if not unif_ok else "")
            lignes.append("  " + " ".join(f"{h:3d}" for h in hist) + f"   {punif:.6f}       {ok:4d}/{s:<4d}  {nom}{marque}")
            detail.append((nom, j, ok, s, mini, punif))
    lignes.append("")
    lignes.append(f"Proportion minimale admise : environ {math.floor((1 - ALPHA - 3 * math.sqrt(ALPHA * (1 - ALPHA) / len(resultats))) * len(resultats))}/{len(resultats)} "
                  f"(excursions : selon le nombre de flux applicables). Uniformité : P-value(unif.) >= 0,0001.")
    lignes.append(f"Résultat : {total - echecs} lignes sur {total} réussies, {echecs} en échec.")
    txt = "\n".join(lignes)
    open(sortie, "w", encoding="utf-8").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("fichier"); ap.add_argument("--flux", type=int, default=100); ap.add_argument("--n", type=int, default=1000000)
    ap.add_argument("--ascii", action="store_true"); ap.add_argument("--sortie", default=None)
    a = ap.parse_args()
    flux = lire(a.fichier, a.n, a.flux, a.ascii)
    res = []
    for i, e in enumerate(flux):
        res.append(tous_les_tests(e))
        print(f"flux {i + 1}/{len(flux)} fait", file=sys.stderr, flush=True)
    rapport(res, a.n, a.sortie or (a.fichier + ".rapport-nist.txt"))
