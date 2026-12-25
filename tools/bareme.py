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


# ------------------------------------------------ salaire annuel, primes, intérim
def annuel(brut_an, statut="nc"):
    """Année complète : les plafonds sont régularisés sur 12 mois, quel que soit le nombre de versements."""
    b = brut_an / 12
    r = titulaire(b) if statut == "fp" else prive(b, statut == "ca")
    return {k: v * 12 for k, v in r.items()}


def prime(salaire, montant, statut="nc"):
    """Net d'une prime versée en plus d'un salaire mensuel (calcul sur l'année)."""
    if statut == "fp":      # prime d'un titulaire : RAFP dans la limite de 20 % du traitement, pas de pension civile
        csg = 0.9825 * (CSG_D + CSG_ND)
        return montant * (1 - RAFP - csg)
    a, b = annuel(salaire * 12, statut), annuel(salaire * 12 + montant, statut)
    return b["net"] - a["net"]


def precarite(base, taux=0.10, conges=0.10):
    """Intérim ou CDD : indemnité de fin de contrat puis congés payés, calculés sur le total."""
    ind = base * taux
    cp = (base + ind) * conges
    return ind, cp, base + ind + cp


# ------------------------------------------------ prime d'activité (depuis le 1er avril 2026, seuils au SMIC du 1er décembre 2026)
PA_BASE = 638.28
PA_TAUX = 0.5985
PA_BONUS = 240.63
PA_MIN = 15


def pa_forfait(couple=False, enfants=0, isole=False):
    if isole and enfants and not couple:
        return PA_BASE * (1.28412 + 0.42804 * enfants)
    k = 1 + (0.5 if couple else 0)
    for i in range(1, enfants + 1):
        if i >= 3:
            k += 0.4
        elif i == 1 and not couple:
            k += 0.5
        else:
            k += 0.3
    return PA_BASE * k


def pa_bonus(net, smic_h=SMIC_H):
    bas, haut = 59 * smic_h, 138 * smic_h
    return PA_BONUS * min(1, max(0, (net - bas) / (haut - bas)))


def pa_logement(personnes):
    """Forfait logement, retiré si le foyer touche une aide au logement ou n'a pas de charge de logement."""
    return {1: 0.12, 2: 0.16 * 1.5}.get(personnes, 0.165 * 1.8) * PA_BASE


def prime_activite(revenus, couple=False, enfants=0, isole=False, autres=0, logement=False, smic_h=SMIC_H):
    """revenus = liste des montants nets sociaux mensuels de chaque personne qui travaille."""
    pro = sum(revenus)
    if pro <= 0:
        return 0
    forfait = pa_forfait(couple, enfants, isole)
    ressources = pro + autres + (pa_logement(1 + couple + enfants) if logement else 0)
    m = forfait + PA_TAUX * pro + sum(pa_bonus(r, smic_h) for r in revenus) - max(ressources, forfait)
    return m if m >= PA_MIN else 0


# ------------------------------------------------ revenu disponible et augmentation
def disponible(brut, cadre=False, couple=False, enfants=0, brut_conjoint=0, autres=0, logement=False):
    """Ce qui reste au foyer chaque mois : nets + prime d'activité − impôt (abattement de 10 %). Un parent seul est compté comme parent isolé pour l'impôt."""
    fiches = [prive(b, c) for b, c in ((brut, cadre), (brut_conjoint if couple else 0, False)) if b > 0]
    nets = [f["net"] for f in fiches]
    imp = impot(sum(f["imposable"] for f in fiches) * 12 * 0.9, couple, enfants, not couple and enfants > 0)["net"] / 12
    pa = prime_activite(nets, couple, enfants, False, autres, logement)
    return dict(net=sum(nets), impot=imp, prime=pa, reste=sum(nets) - imp + pa)


def augmentation(brut, hausse=100, **k):
    """Ce que le foyer garde d'une hausse de salaire brut mensuel."""
    return disponible(brut + hausse, **k)["reste"] - disponible(brut, **k)["reste"]


# ------------------------------------------------ allocation chômage (ARE)
ARE_FIXE, ARE_MIN, ARE_SEUIL_CSG, ARE_DEGR = 13.18, 32.13, 61.0, 92.57
SJR_MAX = 4 * PMSS * 12 / 365


def are(salaire, primes_an=0):
    """Allocation journalière et mensuelle (30 jours) pour un salaire stable à temps plein sur toute la période."""
    sjr = round(min((salaire * 12 + primes_an) / 365, SJR_MAX), 2)
    aj = max(0.404 * sjr + ARE_FIXE, 0.57 * sjr, ARE_MIN)
    aj = round(min(aj, 0.75 * sjr), 2)
    ret = min(0.03 * sjr, max(0, aj - ARE_MIN))
    apres = aj - ret
    csg = min(apres * 0.9825 * 0.067, max(0, apres - ARE_SEUIL_CSG))
    return dict(sjr=sjr, brut_jour=aj, net_jour=apres - csg, brut=aj * 30, net=(apres - csg) * 30, retraite=ret * 30, csg=csg * 30)


def are_duree(jours_travailles, age, rupture_conv=False):
    d = max(182, -(-jours_travailles * 75 // 100))
    if rupture_conv:
        return min(d, 456 if age < 55 else 624)
    return min(d, 548 if age < 55 else 685 if age < 57 else 822)
