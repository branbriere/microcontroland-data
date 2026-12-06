#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Microcontroland - weekly artificial-life index (grid v2, thresholds v1).
Indice de vie artificielle hebdomadaire (grille v2, seuils v1).

Reads only the public daily raw files of microcontroland-data
(donnees/ere-001/quotidien/AAAA-MM-JJ.json). No firmware, no network.
Writes indice/AAAA-MM-JJ.json (never overwritten) and indice/actuel.json.

The thresholds below are a copy of indice/seuils-v1.en.md (the reference).
The script refuses a real computation until that file is frozen: its
SHA-256 must equal SEUILS_SHA256 below.

Usage:
  python3 -I indice/calcul_indice.py --depot . --date 2027-01-03
  python3 -I indice/calcul_indice.py --depot . --lecture        (checks the files can be read; prints no result)
  python3 -I indice/calcul_indice.py --synthetique              (self-test on generated data; touches no real file)

Licence: MIT. Script written by Claude (Anthropic) at the author's request.
"""
import argparse, datetime as dt, hashlib, json, math, os, random, sys, tempfile

VERSION_SCRIPT = "1.0.0"
VERSION_GRILLE = "v2 (2026-10-19)"
VERSION_SEUILS = "v1"
SEUILS_FICHIER = "indice/seuils-v1.en.md"
SEUILS_SHA256 = None            # filled in on the day the thresholds are frozen
SEUILS_FIGES_LE = None          # "AAAA-MM-JJ", same day
# Study 02 (pre-registration 10.5281/zenodo.23418066): data from 2027-01-09 on are its
# test period. The index may read them only once the study-02 hypotheses are frozen.
ETUDE02_DEBUT_TEST = dt.date(2027, 1, 9)
ETUDE02_HYPOTHESES_FIGEES = None  # "AAAA-MM-JJ" date of the frozen hypotheses file, before 2027-01-09

# ---------------------------------------------------------------- thresholds (copy of seuils-v1.en.md)
S = {
    "graine": 20270103, "permutations": 2000, "alpha": 0.05,
    "fenetre_jours": 28, "jours_valides_min": 21, "heures_valides_min": 20,
    "batterie_n": 64,
    "c01_ecart_type_min": 15.0, "c01_rho7_min": 0.5,
    "c02_evenements_min": 3, "c02_heures": 6,
    "c03_rho_min": 0.3, "c03_decalage_min": 48,
    "c04_ecart_min": 0.02, "c04_persistance_min": 0.5,
    "c05_ecart_min": 0.05, "c05_part_min": 0.5,
    "c06_evenements_min": 3, "c06_retour_h": 72, "c06_part_min": 2 / 3,
    "c08_decalage_min": 48,
    "c09_jours_communs": 7, "c09_accord_min": 0.6,
    "c10_mots_min": 3, "c10_jours_max": 7,
    "c15_regions_min": 4,
    "c18_part_paires_min": 0.9, "c18_part_entrees_min": 0.1,
}
REGIONS = ["Mines", "Champs", "Raffineries", "Barrage", "Port", "Ville"]
NOMS = {
    1: ("Individualité", "Individuality"), 2: ("Perception", "Perception"), 3: ("Réactivité", "Reactivity"),
    4: ("Mémoire", "Memory"), 5: ("Apprentissage", "Learning"), 6: ("Régulation interne", "Internal regulation"),
    7: ("Autonomie décisionnelle", "Decisional autonomy"), 8: ("Interactions sociales", "Social interactions"),
    9: ("Communication", "Communication"), 10: ("Transmission culturelle", "Cultural transmission"),
    11: ("Reproduction", "Reproduction"), 12: ("Hérédité", "Heredity"), 13: ("Variation héritable", "Heritable variation"),
    14: ("Sélection", "Selection"), 15: ("Adaptation collective", "Collective adaptation"),
    16: ("Évolution ouverte", "Open-ended evolution"), 17: ("Maintien de soi", "Self-maintenance"),
    18: ("Individualité causale", "Causal individuality"),
}
POINTS = {"present": 1.0, "partiel": 0.5, "absent": 0.0, "non-mesurable": 0.0}


# ---------------------------------------------------------------- small statistics (no dependency)
def moyenne(v):
    return sum(v) / len(v) if v else float("nan")


def ecart_type(v):
    if len(v) < 2:
        return 0.0
    m = moyenne(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def mediane(v):
    v = sorted(v)
    n = len(v)
    if not n:
        return float("nan")
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def rangs(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def pearson(a, b):
    n = len(a)
    if n < 3:
        return float("nan")
    ma, mb = moyenne(a), moyenne(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    if sa == 0 or sb == 0:
        return float("nan")
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def spearman(a, b):
    return pearson(rangs(a), rangs(b))


def ok(x):
    return x is not None and not (isinstance(x, float) and math.isnan(x))


def r4(x):
    return None if not ok(x) else round(float(x), 4)


# ---------------------------------------------------------------- reading the raw files
def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 16), b""):
            h.update(bloc)
    return h.hexdigest()


def lire_jours(dossier, debut, fin):
    """Daily files with debut <= date <= fin, sorted. Returns (days, {file: sha256})."""
    jours, empreintes = [], {}
    d = debut
    while d <= fin:
        p = os.path.join(dossier, d.isoformat() + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                j = json.load(f)
            j["_date"] = d
            jours.append(j)
            empreintes[os.path.basename(p)] = sha256(p)
        d += dt.timedelta(days=1)
    return jours, empreintes


def jour_valide(j):
    return len([h for h in j.get("heures") or [] if h]) >= S["heures_valides_min"]


def series_horaires(jours):
    """Per region, a list ordered by tick: (tick, dict or None). Duplicated ticks keep the first."""
    vus, lignes = set(), []
    for j in jours:
        for h in j.get("heures") or []:
            if not h or h.get("tick") in vus:
                continue
            vus.add(h["tick"])
            lignes.append(h)
    lignes.sort(key=lambda h: h["tick"])
    ticks = [h["tick"] for h in lignes]
    par_region = []
    for r in range(6):
        par_region.append([(h.get("regions") or [None] * 6)[r] if len(h.get("regions") or []) > r else None for h in lignes])
    return ticks, par_region


def evenements(jours, types):
    out = []
    for j in jours:
        for e in j.get("evenements") or []:
            if e.get("type") in types:
                out.append(e)
    return out


# ---------------------------------------------------------------- brains and battery of inputs
def cerveau(poids):
    w = [x * 5.0 / 127.0 for x in poids]
    return [w[i * 10:(i + 1) * 10] for i in range(6)], [w[60 + k * 7:60 + (k + 1) * 7] for k in range(3)]


def reponses(poids, batterie):
    """Outputs (support, candidacy, rebellion) for each input of the battery, flattened."""
    w1, w2 = cerveau(poids)
    out = []
    for x in batterie:
        h = [math.tanh(r[9] + sum(r[j] * x[j] for j in range(9))) for r in w1]
        for r in w2:
            z = r[6] + sum(r[j] * h[j] for j in range(6))
            out.append(1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, z)))))
    return out


def batterie():
    g = random.Random(S["graine"])
    return [[g.random() for _ in range(9)] for _ in range(S["batterie_n"])]


def poids_du_jour(j):
    """{citizen index 0..119: 81 ints} for regions with a complete record that day."""
    out = {}
    regs = ((j.get("poids") or {}).get("regions")) or []
    for r, reg in enumerate(regs[:6]):
        if not reg or not reg.get("citoyens") or len(reg["citoyens"]) != 20:
            continue
        for k, p in enumerate(reg["citoyens"]):
            if p and len(p) == 81:
                out[r * 20 + k] = p
    return out


def distance(a, b):
    return moyenne([abs(x - y) for x, y in zip(a, b)])


# ---------------------------------------------------------------- the 18 tests
def res(n, statut, raison, **mesures):
    return {"critere": n, "id": "apt%02d" % n, "nom_fr": NOMS[n][0], "nom_en": NOMS[n][1],
            "statut": statut, "points": POINTS[statut], "raison": raison,
            "mesures": {k: (r4(v) if isinstance(v, float) else v) for k, v in mesures.items()}}


def t01(fen, bat):
    sds, rhos = [], []
    for j in fen:
        cit = j.get("citoyens") or []
        for r in range(6):
            v = [c["satisfaction"] for c in cit if c and c.get("region") == REGIONS[r]]
            if len(v) >= 10:
                sds.append(ecart_type(v))
    par_date = {j["_date"]: j for j in fen}
    for d, j in par_date.items():
        j7 = par_date.get(d + dt.timedelta(days=7))
        if not j7:
            continue
        a = {c["id"]: c for c in j.get("citoyens") or [] if c}
        b = {c["id"]: c for c in j7.get("citoyens") or [] if c}
        for r in range(6):
            ids = [i for i in a if a[i].get("region") == REGIONS[r] and i in b and b[i].get("region") == REGIONS[r]]
            if len(ids) >= 10:
                rho = spearman([a[i]["satisfaction"] for i in ids], [b[i]["satisfaction"] for i in ids])
                if ok(rho):
                    rhos.append(rho)
    p = poids_du_jour(fen[-1]) if fen else {}
    distincts = len(set(tuple(v) for v in p.values())) == len(p) and len(p) >= 100
    sd, rho = mediane(sds), mediane(rhos)
    if not sds or not rhos:
        return res(1, "non-mesurable", "not enough citizen records", ecart_type_median=sd, rho7_median=rho)
    a, b = sd >= S["c01_ecart_type_min"], rho >= S["c01_rho7_min"]
    n = a + b + distincts
    statut = "present" if n == 3 else "partiel" if n == 2 else "absent"
    return res(1, statut, "%d of 3 conditions met" % n, ecart_type_median=sd, rho7_median=rho,
               poids_distincts=distincts, citoyens_avec_poids=len(p))


def t02(tous_jours, g):
    ticks, reg = series_horaires(tous_jours)
    idx = {t: i for i, t in enumerate(ticks)}
    H = S["c02_heures"]

    def delta(r, i):
        av = [reg[r][k]["peur"] for k in range(i - H, i) if 0 <= k < len(ticks) and reg[r][k]]
        ap = [reg[r][k]["peur"] for k in range(i + 1, i + 1 + H) if k < len(ticks) and reg[r][k]]
        return moyenne(ap) - moyenne(av) if av and ap else None

    evs = []
    for e in evenements(tous_jours, {"n"}):
        if e.get("sous") in (0, 2) and 0 <= (e.get("a") or 0) < 6 and e.get("tick") in idx:
            i = idx[e["tick"]]
            d = [delta(r, i) for r in range(6)]
            if all(x is not None for x in d):
                evs.append((e["a"], d))
    if len(evs) < S["c02_evenements_min"]:
        return res(2, "non-mesurable", "fewer than %d regional storms/epidemics so far" % S["c02_evenements_min"],
                   evenements=len(evs))

    def stat(lbl):
        return moyenne([d[r] - moyenne([d[k] for k in range(6) if k != r]) for r, (_, d) in zip(lbl, evs)])

    obs = stat([r for r, _ in evs])
    ge = sum(1 for _ in range(S["permutations"]) if stat([g.randrange(6) for _ in evs]) >= obs)
    p = (ge + 1) / (S["permutations"] + 1)
    statut = "present" if obs > 0 and p < S["alpha"] else "absent"
    return res(2, statut, "fear rise in the struck region vs the others, permutation of the struck region",
               evenements=len(evs), difference_peur=obs, p=p)


def decalage_circulaire(v, k):
    return v[k:] + v[:k]


def t03(fen, g):
    ticks, reg = series_horaires(fen)
    rhos, nuls = [], [[] for _ in range(S["permutations"])]
    for r in range(6):
        pts = [(x["colere"], x["rebelles"]) for x in reg[r] if x]
        if len(pts) < 24 * 14:
            continue
        a, b = rangs([p[0] for p in pts]), rangs([p[1] for p in pts])
        rhos.append(pearson(a, b))
        for k in range(S["permutations"]):
            s = g.randrange(S["c03_decalage_min"], len(b) - S["c03_decalage_min"])
            nuls[k].append(pearson(a, decalage_circulaire(b, s)))
    rhos = [x for x in rhos if ok(x)]
    if len(rhos) < 3:
        return res(3, "non-mesurable", "fewer than 3 regions with 14 days of varying data", regions=len(rhos))
    obs = mediane(rhos)
    nul = [mediane([x for x in n if ok(x)] or [0.0]) for n in nuls]
    p = (sum(1 for x in nul if x >= obs) + 1) / (len(nul) + 1)
    if p < S["alpha"] and obs >= S["c03_rho_min"]:
        statut = "present"
    elif p < S["alpha"] and obs > 0:
        statut = "partiel"
    else:
        statut = "absent"
    return res(3, statut, "anger vs rebels, median Spearman over regions, circular-shift control",
               rho_median=obs, p=p, regions=len(rhos))


def reponses_citoyens(j, bat):
    return {i: reponses(p, bat) for i, p in poids_du_jour(j).items()}


def t04_05_15_18(fen, bat):
    """Tests based on the weights: one pass over the brains."""
    par_date = {j["_date"]: j for j in fen}
    dates = sorted(par_date)
    out = {}
    if len(dates) < 15:
        for n in (4, 5, 15, 18):
            out[n] = res(n, "non-mesurable", "fewer than 15 days with weights in the window")
        return out
    d0, dN = dates[0], dates[-1]
    R = {}

    def rep(d):
        if d not in R:
            R[d] = reponses_citoyens(par_date[d], bat) if d in par_date else {}
        return R[d]

    # 04 memory: a change over 7 days still there 7 days later (same direction), on the battery
    pers = []
    for d in dates:
        d7, d14 = d + dt.timedelta(days=7), d + dt.timedelta(days=14)
        if d14 > dN or d7 not in par_date or d14 not in par_date:
            continue
        a, b, c = rep(d), rep(d7), rep(d14)
        for i in a:
            if i in b and i in c:
                u = [y - x for x, y in zip(a[i], b[i])]
                if moyenne([abs(x) for x in u]) >= S["c04_ecart_min"]:
                    v = [z - x for x, z in zip(a[i], c[i])]
                    rho = pearson(u, v)
                    if ok(rho):
                        pers.append(rho)
        break  # first usable day only: one change, one check (keeps it simple and pre-specified)
    if len(pers) < 10:
        out[4] = res(4, "absent", "fewer than 10 citizens changed their responses over the first 7 days", citoyens=len(pers))
    else:
        m = mediane(pers)
        out[4] = res(4, "partiel" if m >= S["c04_persistance_min"] else "absent",
                     "persistent change of responses (data only; 1 point needs the simulator reset control)",
                     persistance_mediane=m, citoyens=len(pers))
    # 05 learning: durable change of responses between start and end of the window
    a, b = rep(d0), rep(dN)
    ds = [distance(a[i], b[i]) for i in a if i in b]
    if len(ds) < 60:
        out[5] = res(5, "non-mesurable", "fewer than 60 citizens with weights at both ends", citoyens=len(ds))
    else:
        part = sum(1 for x in ds if x >= S["c05_ecart_min"]) / len(ds)
        out[5] = res(5, "partiel" if part >= S["c05_part_min"] else "absent",
                     "share of citizens whose responses changed (data only; 1 point needs the simulator no-learning control)",
                     part_citoyens=part, ecart_median=mediane(ds), citoyens=len(ds))
    # 15 collective adaptation: same direction of mean change in at least 4 of 6 regions
    sens = []
    for r in range(6):
        ids = [i for i in range(r * 20, r * 20 + 20) if i in a and i in b]
        if len(ids) >= 10:
            sens.append([moyenne([b[i][k] - a[i][k] for i in ids]) for k in range(len(a[ids[0]]))])
    if len(sens) < 5:
        out[15] = res(15, "non-mesurable", "fewer than 5 regions with weights at both ends", regions=len(sens))
    else:
        moy = [moyenne([s[k] for s in sens]) for k in range(len(sens[0]))]
        accord = sum(1 for s in sens if ok(pearson(s, moy)) and pearson(s, moy) > 0)
        changement = moyenne([abs(x) for x in moy])
        statut = "partiel" if accord >= S["c15_regions_min"] and changement >= S["c05_ecart_min"] / 2 else "absent"
        out[15] = res(15, statut, "population-wide change shared by regions (ceiling 0.5 by the grid)",
                      regions_dans_le_meme_sens=accord, changement_moyen=changement)
    # 18 causal individuality: same inputs, different decisions (output > 0.5), within each region
    decis = {i: [x > 0.5 for x in v] for i, v in b.items()}
    paires = diff = 0
    for r in range(6):
        ids = [i for i in range(r * 20, r * 20 + 20) if i in decis]
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                paires += 1
                u, v = decis[ids[x]], decis[ids[y]]
                if sum(1 for p, q in zip(u, v) if p != q) / len(u) >= S["c18_part_entrees_min"]:
                    diff += 1
    if paires < 500:
        out[18] = res(18, "non-mesurable", "not enough citizen pairs with weights", paires=paires)
    else:
        part = diff / paires
        out[18] = res(18, "present" if part >= S["c18_part_paires_min"] else "partiel" if part >= 0.5 else "absent",
                      "pairs of citizens of the same region deciding differently on the same battery",
                      part_paires=part, paires=paires)
    return out


def t06(tous_jours):
    ticks, reg = series_horaires(tous_jours)
    idx = {t: i for i, t in enumerate(ticks)}
    retours, n = 0, 0
    for e in evenements(tous_jours, {"n"}):
        if e.get("sous") not in (0, 2) or not 0 <= (e.get("a") or 0) < 6 or e.get("tick") not in idx:
            continue
        r, i = e["a"], idx[e["tick"]]
        av = [reg[r][k]["satisfaction"] for k in range(i - 48, i) if 0 <= k and reg[r][k]]
        if len(av) < 36:
            continue
        m, s = moyenne(av), max(ecart_type(av), 1.0)
        n += 1
        sorti = False
        for k in range(i + 1, min(len(ticks), i + 1 + S["c06_retour_h"])):
            x = reg[r][k]
            if not x:
                continue
            dedans = abs(x["satisfaction"] - m) <= 2 * s
            if not dedans:
                sorti = True
            elif sorti:
                retours += 1
                break
        else:
            if not sorti:
                retours += 1  # never left the usual range: counted as regulated
    if n < S["c06_evenements_min"]:
        return res(6, "non-mesurable", "fewer than %d regional shocks so far" % S["c06_evenements_min"], chocs=n)
    part = retours / n
    return res(6, "partiel" if part >= S["c06_part_min"] else "absent",
               "return to the usual range within 72 h (data only; 1 point needs the programmed-constants comparison)",
               chocs=n, part_retours=part)


def t08(fen, g):
    ticks, reg = series_horaires(fen)
    coefs, nuls = [], [[] for _ in range(S["permutations"])]

    def coef(y, own, oth):
        # partial correlation of y(t+1) with others(t), own(t) removed
        def resid(v):
            m1, m2 = moyenne(own), moyenne(v)
            vv = sum((a - m1) ** 2 for a in own) or 1.0
            b = sum((a - m1) * (c - m2) for a, c in zip(own, v)) / vv
            return [c - m2 - b * (a - m1) for a, c in zip(own, v)]
        return pearson(resid(y), resid(oth))

    for r in range(6):
        y, own, oth = [], [], []
        for t in range(len(ticks) - 1):
            a, b = reg[r][t], reg[r][t + 1]
            autres = [reg[k][t]["colere"] for k in range(6) if k != r and reg[k][t]]
            if a and b and len(autres) >= 4:
                y.append(b["colere"]); own.append(a["colere"]); oth.append(moyenne(autres))
        if len(y) < 24 * 14:
            continue
        c = coef(y, own, oth)
        if not ok(c):
            continue
        coefs.append(c)
        for k in range(S["permutations"]):
            s = g.randrange(S["c08_decalage_min"], len(oth) - S["c08_decalage_min"])
            nuls[k].append(coef(y, own, decalage_circulaire(oth, s)))
    if len(coefs) < 3:
        return res(8, "non-mesurable", "fewer than 3 regions with 14 days of varying data", regions=len(coefs))
    obs = mediane(coefs)
    nul = [mediane([x for x in n if ok(x)] or [0.0]) for n in nuls]
    p = (sum(1 for x in nul if x >= obs) + 1) / (len(nul) + 1)
    return res(8, "partiel" if p < S["alpha"] and obs > 0 else "absent",
               "others' anger at t predicts a region's anger at t+1 beyond its own (ceiling 0.5 by the grid)",
               coefficient_median=obs, p=p, regions=len(coefs))


def t09(fen):
    accords = [h["porteVoix"]["accordDiffuse"] / 6.0 for j in fen for h in j.get("heures") or []
               if h and h.get("porteVoix")]
    tenue = {}
    for j in fen:
        for i in (j.get("langue") or {}).get("idees") or []:
            tenue.setdefault(i["id"], []).append(bool(i.get("commun")))
    plus_long = 0
    for v in tenue.values():
        c = 0
        for x in v:
            c = c + 1 if x else 0
            plus_long = max(plus_long, c)
    if not accords:
        return res(9, "non-mesurable", "no broadcast agreement in the window")
    ok9 = plus_long >= S["c09_jours_communs"] and moyenne(accords) >= S["c09_accord_min"]
    return res(9, "partiel" if ok9 else "absent",
               "shared convention held and broadcast agreement (ceiling 0.5: words do not enter decisions)",
               jours_mot_commun_max=plus_long, accord_moyen=moyenne(accords))


def t10(fen):
    """New word for an idea in one region; days until it is in at least 5 of 6 lexicons."""
    temps, suivis = [], 0
    vus = {}
    for j in fen:
        lex = j.get("lexiques") or []
        if len(lex) != 6 or any(x is None for x in lex):
            continue
        for idee in range(48):
            mots = [lex[r][idee]["ecrit"] for r in range(6)]
            for m in set(mots):
                c = mots.count(m)
                cle = (idee, m)
                if cle not in vus:
                    vus[cle] = [j["_date"], None, c]
                elif vus[cle][1] is None and c >= 5:
                    vus[cle][1] = j["_date"]
    premier = fen[0]["_date"] if fen else None
    for (idee, m), (d, d5, c0) in vus.items():
        if d == premier or c0 >= 5:
            continue  # present before the window, or already widespread on first sight
        suivis += 1
        if d5:
            temps.append((d5 - d).days)
    if suivis < S["c10_mots_min"]:
        return res(10, "non-mesurable", "fewer than %d new words in the window" % S["c10_mots_min"], nouveaux_mots=suivis)
    rapides = sum(1 for x in temps if x <= S["c10_jours_max"])
    return res(10, "partiel" if rapides / suivis >= 0.5 else "absent",
               "share of new words reaching 5 regions within 7 days (ceiling 0.5: no generations yet)",
               nouveaux_mots=suivis, part_diffuses_7j=rapides / suivis, delai_median_jours=mediane(temps) if temps else None)


def fixes():
    out = {7: res(7, "non-mesurable", "requires reading the firmware code, public when the firmware is released")}
    for n in (11, 12, 13, 14):
        out[n] = res(n, "non-mesurable", "no births in the current design (generations: update 5)")
    out[16] = res(16, "non-mesurable", "fixed concepts and architecture (phase 3)")
    out[17] = res(17, "non-mesurable", "no self-maintenance mechanism (phase 3)")
    return out


# ---------------------------------------------------------------- main computation
def calcul(depot, date_calcul, verifier_seuils=True, debut_ere=dt.date(2026, 10, 15)):
    qdir = os.path.join(depot, "donnees", "ere-001", "quotidien")
    fin = date_calcul - dt.timedelta(days=1)
    debut = date_calcul - dt.timedelta(days=S["fenetre_jours"])
    if fin >= ETUDE02_DEBUT_TEST:
        if not ETUDE02_HYPOTHESES_FIGEES or dt.date.fromisoformat(ETUDE02_HYPOTHESES_FIGEES) >= ETUDE02_DEBUT_TEST:
            sys.exit("STOP: the window reaches the study-02 test period (from 2027-01-09) and the study-02 "
                     "hypotheses are not recorded as frozen. Set ETUDE02_HYPOTHESES_FIGEES first.")
    if verifier_seuils:
        p = os.path.join(depot, SEUILS_FICHIER)
        if not SEUILS_SHA256 or not os.path.exists(p) or sha256(p) != SEUILS_SHA256:
            sys.exit("STOP: thresholds not frozen (SEUILS_SHA256 missing or different from %s)." % SEUILS_FICHIER)
    fen, emp = lire_jours(qdir, debut, fin)
    fen = [j for j in fen if jour_valide(j)]
    if len(fen) < S["jours_valides_min"]:
        sys.exit("STOP: %d valid days in the window, %d needed." % (len(fen), S["jours_valides_min"]))
    tous, emp_tous = lire_jours(qdir, debut_ere, fin)
    emp.update(emp_tous)
    g = random.Random(S["graine"])
    bat = batterie()
    r = {}
    r[1] = t01(fen, bat)
    r[2] = t02(tous, g)
    r[3] = t03(fen, g)
    r.update(t04_05_15_18(fen, bat))
    r[6] = t06(tous)
    r[8] = t08(fen, g)
    r[9] = t09(fen)
    r[10] = t10(fen)
    r.update(fixes())
    criteres = [r[n] for n in range(1, 19)]
    total = sum(c["points"] for c in criteres)
    return {
        "date_calcul": date_calcul.isoformat(),
        "fenetre": {"debut": debut.isoformat(), "fin": fin.isoformat(), "jours_valides": len(fen)},
        "indice_pct": round(100 * total / 18),
        "points": total, "sur": 18,
        "grille": VERSION_GRILLE, "seuils": VERSION_SEUILS, "seuils_sha256": SEUILS_SHA256,
        "seuils_figes_le": SEUILS_FIGES_LE, "script": VERSION_SCRIPT,
        "mention_fr": "Mesure une proximité avec notre grille de 18 critères ; ne dit pas que les Waïnas sont vivants ou conscients.",
        "mention_en": "Measures closeness to our 18-criterion grid; it does not say the Waïnas are alive or conscious.",
        "criteres": criteres,
        "fichiers_lus_sha256": dict(sorted(emp.items())),
    }


def ecrire(depot, resultat):
    d = os.path.join(depot, "indice")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, resultat["date_calcul"] + ".json")
    if os.path.exists(p):
        sys.exit("STOP: %s already exists; published results are never rewritten." % p)
    txt = json.dumps(resultat, ensure_ascii=False, indent=1) + "\n"
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)
    with open(os.path.join(d, "actuel.json"), "w", encoding="utf-8") as f:
        f.write(txt)
    return p


# ---------------------------------------------------------------- checks without results
def lecture(depot):
    qdir = os.path.join(depot, "donnees", "ere-001", "quotidien")
    noms = sorted(x for x in os.listdir(qdir) if x.endswith(".json"))
    champs = ["heures", "citoyens", "evenements", "langue", "poids", "lexiques"]
    manques = {c: 0 for c in champs}
    for n in noms:
        with open(os.path.join(qdir, n), encoding="utf-8") as f:
            j = json.load(f)
        for c in champs:
            if not j.get(c):
                manques[c] += 1
    print("files: %d (%s to %s)" % (len(noms), noms[0][:10], noms[-1][:10]))
    print("files missing a field:", manques)
    print("No test was run: this mode only checks that the files can be read.")


def synthetique():
    """Generated country with known properties: checks the code runs end to end."""
    g = random.Random(7)
    tmp = tempfile.mkdtemp()
    q = os.path.join(tmp, "donnees", "ere-001", "quotidien")
    os.makedirs(q)
    base = [[g.randint(-60, 60) for _ in range(81)] for _ in range(120)]
    perso = [g.uniform(60, 200) for _ in range(120)]
    tick = 0
    d0 = dt.date(2026, 12, 1)
    lex = [[{"ecrit": "m%d" % i} for i in range(48)] for _ in range(6)]
    for k in range(40):
        d = d0 + dt.timedelta(days=k)
        heures, evs = [], []
        storm = (k % 9 == 4)
        sr = k % 6
        for h in range(24):
            regs = []
            for r in range(6):
                col = 50 + 30 * math.sin((tick + r * 3) / 17.0) + g.uniform(-5, 5)
                peur = 20 + (60 if storm and r == sr and 10 <= h <= 16 else 0) + g.uniform(-3, 3)
                regs.append({"satisfaction": 150 + g.uniform(-5, 5) - (40 if storm and r == sr and 10 <= h <= 14 else 0),
                             "peur": peur, "colere": col, "rebelles": max(0, int((col - 40) / 5)), "censures": 0})
            heures.append({"tick": tick, "regions": regs, "porteVoix": {"accordDiffuse": g.choice([4, 5, 6])}})
            if storm and h == 10:
                evs.append({"tick": tick, "type": "n", "sous": 0, "a": sr})
            tick += 1
        for c in base:
            j_ = g.randrange(60, 81)
            c[j_] = max(-127, min(127, c[j_] + g.choice([-2, -1, 1, 2, 2])))
        r_new, i_new = k % 6, k % 48
        lex[r_new][i_new] = {"ecrit": "n%d" % k}
        if k >= 2:
            for r in range(6):
                lex[r][(k - 2) % 48] = {"ecrit": "n%d" % (k - 2)}
        jour = {"format": 6, "date": d.isoformat(), "heures": heures, "evenements": evs,
                "citoyens": [{"id": i + 1, "region": REGIONS[i // 20], "satisfaction": perso[i] + g.uniform(-8, 8)} for i in range(120)],
                "langue": {"idees": [{"id": i, "commun": i < 30} for i in range(40)]},
                "poids": {"regions": [{"citoyens": [list(base[r * 20 + k2]) for k2 in range(20)]} for r in range(6)]},
                "lexiques": [[dict(x) for x in lex[r]] for r in range(6)]}
        with open(os.path.join(q, d.isoformat() + ".json"), "w") as f:
            json.dump(jour, f)
    out = calcul(tmp, dt.date(2027, 1, 6), verifier_seuils=False, debut_ere=d0)
    for c in out["criteres"]:
        print("%02d %-24s %-14s %s" % (c["critere"], c["nom_en"], c["statut"], json.dumps(c["mesures"])))
    print("SYNTHETIC index: %d %% (%s / 18) - generated data, meaningless for the country" % (out["indice_pct"], out["points"]))
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--depot", default=".")
    a.add_argument("--date", help="calculation date (a Sunday), AAAA-MM-JJ; default: today (UTC)")
    a.add_argument("--lecture", action="store_true")
    a.add_argument("--synthetique", action="store_true")
    o = a.parse_args()
    if o.synthetique:
        synthetique()
        return
    if o.lecture:
        lecture(o.depot)
        return
    d = dt.date.fromisoformat(o.date) if o.date else dt.datetime.now(dt.timezone.utc).date()
    if d.weekday() != 6:
        sys.exit("STOP: the index is computed on Sundays only.")
    p = ecrire(o.depot, calcul(o.depot, d))
    print("written:", p)


if __name__ == "__main__":
    main()
