"""Barèmes 2027, source unique des générateurs. Même logique que assets/paie.js (tests/test_paie.py compare les deux).

Sources : décret n° 2026-1082 (SMIC 12,51 €), arrêté du 18/11/2026 (plafond 4 075 €), circulaire Agirc-Arrco du 19/11/2026,
loi de finances pour 2027 adoptée le 18/12/2026 (barème de l'impôt, promulgation à vérifier).
"""
ANNEE = 2027
MAJ = "2026-12-25"
MAJ_TXT = "25 décembre 2026"
SMIC_H = 12.51
H35 = 35 * 52 / 12          # 151,67 h
SMIC_M = round(SMIC_H * H35, 2)   # 1 897,35 €
PMSS = 4075.0
VP, VD = 0.069, 0.004       # vieillesse plafonnée, déplafonnée
AA1, CEG1, AA2, CEG2, CET = 0.0315, 0.0086, 0.0864, 0.0108, 0.0014
CSG_D, CSG_ND = 0.068, 0.029      # CSG déductible ; CSG non déductible 2,4 % + CRDS 0,5 %
APEC = 0.00024
PENSION, RAFP = 0.111, 0.05
RED_HS = 0.1131

TRANCHES = [(11855, 0.0), (30230, 0.11), (86438, 0.30), (185919, 0.41), (float("inf"), 0.45)]
DECOTE = {1: 915, 2: 1513}
DECOTE_T = 0.4525
QF_DEMI, QF_ISOLE = 1847, 4356


def assiette_csg(b):
    plaf = 4 * PMSS
    return min(b, plaf) * 0.9825 + max(0, b - plaf)


def prive(b, cadre=False):
    """Cotisations salariales légales d'un salarié du privé, sans mutuelle ni prévoyance."""
    t1, t2 = min(b, PMSS), max(0, min(b, 8 * PMSS) - PMSS)
    retraite = t1 * VP + b * VD
    compl = t1 * (AA1 + CEG1) + t2 * (AA2 + CEG2) + (min(b, 8 * PMSS) * CET if b > PMSS else 0)
    apec = min(b, 4 * PMSS) * APEC if cadre else 0
    csg = assiette_csg(b)
    d, nd = csg * CSG_D, csg * CSG_ND
    total = retraite + compl + apec + d + nd
    return dict(retraite=retraite, compl=compl, apec=apec, csg=d + nd, total=total, net=b - total, imposable=b - total + nd)


def titulaire(b, primes=0.20):
    """Fonctionnaire titulaire : pension sur le traitement, RAFP sur les primes (plafond 20 % du traitement)."""
    tr, pr = b * (1 - primes), b * primes
    pension, rafp = tr * PENSION, min(pr, tr * 0.2) * RAFP
    csg = assiette_csg(b)
    d, nd = csg * CSG_D, csg * CSG_ND
    total = pension + rafp + d + nd
    return dict(retraite=pension, compl=rafp, apec=0, csg=d + nd, total=total, net=b - total, imposable=b - total + nd)


def heures_sup(taux, h25=0, h50=0):
    """Net des heures supplémentaires d'un salarié sous le plafond : seule la CSG-CRDS reste due."""
    brut = taux * (h25 * 1.25 + h50 * 1.5)
    return brut, brut * (1 - 0.9825 * (CSG_D + CSG_ND))


def bareme(rni, parts):
    q, bas, tot = rni / parts, 0, 0
    for haut, t in TRANCHES:
        if q > bas:
            tot += (min(q, haut) - bas) * t
        bas = haut
    return tot * parts


def impot(rni, couple=False, enfants=0, isole=False):
    base = 2 if couple else 1
    demi = min(enfants, 2) + max(0, enfants - 2) * 2       # nombre de demi-parts pour enfants
    iso = isole and enfants > 0 and not couple
    parts = base + demi * 0.5 + (0.5 if iso else 0)
    plein = bareme(rni, base)
    plafond = QF_ISOLE + (demi - 1) * QF_DEMI if iso else demi * QF_DEMI
    brut = max(bareme(rni, parts), plein - plafond) if demi else plein
    dec = max(0, DECOTE[base] - DECOTE_T * brut)
    net = max(0, brut - dec)
    if net < 61:
        net = 0
    return dict(parts=parts, brut=brut, decote=min(dec, brut), net=net)
