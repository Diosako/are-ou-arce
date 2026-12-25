"""Pages salariés à forte demande : salaire annuel (/brut-annuel/), SMIC par nombre d'heures (/smic-net/XX-heures/), primes, intérim,
prime de précarité CDD, prime d'activité et allocation chômage.  À relancer avant tools/seo.py."""
import bareme as B
from build_brut_net_pages import HEURES, MONTANTS, SMIC_H, SMIC_M, SMIC_NET, eur, num, pct
from build_outils_2027 import SP, UR, check, field, make, select, sitemap, tool

ANNUELS = list(range(23000, 60001, 1000)) + [65000, 70000, 75000, 80000, 85000, 90000, 95000, 100000, 120000]
SMIC_HEURES = [20, 24, 25, 28, 30, 32, 37, 39]
INSEE = '<a href="https://www.insee.fr/fr/statistiques/9087193" target="_blank" rel="noopener">Insee</a>'
DECILES = [(10, 1519), (20, 1702), (30, 1861), (40, 2034), (50, 2238), (60, 2497), (70, 2850), (80, 3386), (90, 4441), (95, 5730), (99, 10552)]
FOYERS = [("s", "Seul, sans enfant"), ("p1", "Parent isolé, 1 enfant"), ("p2", "Parent isolé, 2 enfants"), ("c", "Couple, un seul salaire"),
          ("c2", "Couple, un seul salaire, 2 enfants"), ("d", "Couple, deux salaires égaux"), ("d2", "Couple, deux salaires égaux, 2 enfants")]


def table(caption, tetes, lignes):
    return ('  <div class="table-wrap">\n  <table class="answer-table">\n' + (f"    <caption>{caption}</caption>\n" if caption else "")
            + "    <thead><tr>" + "".join(f"<th>{t}</th>" for t in tetes) + "</tr></thead>\n    <tbody>\n"
            + "\n".join("      <tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in lignes) + "\n    </tbody>\n  </table>\n  </div>")


def rows(lignes):
    return '  <div class="rows">\n' + "\n".join(f'    <div class="row"><span>{a}</span><span>{b}</span></div>' for a, b in lignes) + "\n  </div>"


def section(titre, *blocs):
    return f"\n<section>\n  <h2>{titre}</h2>\n" + "\n".join(b if b.lstrip().startswith("<div") or b.startswith("  <") else f"  <p>{b}</p>" for b in blocs) + "\n</section>\n"


def rang(net):
    """Part des salariés du privé qui gagnaient moins en 2025 (interpolation entre les déciles de l'Insee)."""
    p0, v0 = 0, 1000
    for p, v in DECILES:
        if net < v:
            return p0 + (p - p0) * (net - v0) / (v - v0)
        p0, v0 = p, v
    return 99


def impot_part(imposable, couple=False, enfants=0, isole=False, salaires=1):
    return B.impot(imposable * 0.9 * salaires, couple, enfants, isole)["net"] / salaires


def tmi(imposable):
    r = imposable * 0.9
    return next(t for haut, t in ((11855, 0), (30230, 11), (86438, 30), (185919, 41), (9e9, 45)) if r <= haut)


# ------------------------------------------------------------------ salaire annuel
def outil_annuel(a, titre="Votre salaire annuel"):
    return tool(titre, [
        field("annuel", "Salaire brut annuel (€)", a),
        select("mois", "Nombre de salaires dans l'année", [("12", "12 mois"), ("13", "13 mois"), ("14", "14 mois"), ("15", "15 mois"), ("16", "16 mois")]),
        select("statut", "Statut", [("nc", "Salarié non-cadre du privé"), ("ca", "Cadre du privé"), ("fp", "Fonctionnaire titulaire")]),
        select("foyer", "Votre foyer, pour l'impôt", FOYERS),
        field("mut", "Votre part de mutuelle (€ par mois)", 0, hint="Elle figure sur votre fiche de paie."),
    ], ("Net par versement", "netM", "netMs"), ("Net après impôt", "apres", "apresS"), [
        ("Brut annuel", "rB", 0), ("Brut par versement", "rBm", 0), ("Cotisations et mutuelle", "rC", 0), ("Net annuel avant impôt", "rN", 0), ("Impôt sur le revenu estimé", "rI", 0), ("Net annuel après impôt", "rA", 1)],
        "Cotisations légales et barème de l'impôt 2027, sans autre revenu ni réduction d'impôt. Fonctionnaire : 20 % de primes.")


def niveau(a, r, net, imp):
    """Ce que change ce niveau de salaire en particulier."""
    plus, moins = B.annuel(a + 1000), impot_part(B.annuel(a + 1000)["imposable"])
    g1 = (plus["net"] - r["net"]) / 12
    g2 = g1 - (moins - imp) / 12
    t = tmi(r["imposable"])
    txt = [f"Négocier {eur(1000)} brut de plus par an, soit {eur(a + 1000)}, rapporte {eur(g1, True)} net de plus par mois avant impôt"
           + (f" et environ {eur(g2, True)} après impôt pour une personne seule." if abs(g1 - g2) > 0.01 else ". À ce niveau, une personne seule ne paie pas encore d'impôt dessus.")]
    if imp == 0:
        txt.append("Seul et sans enfant, vous ne payez pas d'impôt sur le revenu à ce niveau : la décote l'efface.")
    elif t == 11:
        reste = (30230 / 0.9 - r["imposable"]) / (r["imposable"] / a)
        txt.append("Seul et sans enfant, votre tranche d'imposition est de 11 %." + (f" Celle de 30 % ne commence qu'à environ {eur(round(a + reste, -2))} brut par an." if reste < 12000 else ""))
    elif t == 30:
        txt.append("Seul et sans enfant, la dernière partie de votre revenu est taxée à 30 %. Le reste l'est à 0 % et 11 % : votre taux moyen est de " + pct(round(imp / r["imposable"], 3)) + ".")
    else:
        txt.append(f"Seul et sans enfant, la dernière partie de votre revenu est taxée à {t} %, pour un taux moyen de " + pct(round(imp / r["imposable"], 3)) + ".")
    pa = B.prime_activite([net / 12])
    pa1 = B.prime_activite([net / 12], enfants=1)
    if pa:
        txt.append(f"Vous pouvez aussi demander la prime d'activité : environ {eur(pa)} par mois pour une personne seule sans aide au logement. <a href=\"../../prime-activite/\">Vérifier votre montant</a>.")
    elif pa1:
        txt.append(f"Seul, vous dépassez le plafond de la prime d'activité. Un parent seul avec un enfant peut encore toucher environ {eur(pa1)} par mois. <a href=\"../../prime-activite/\">Vérifier votre situation</a>.")
    pass_an = B.PMSS * 12
    if a > pass_an:
        txt.append(f"Votre salaire dépasse le plafond annuel de la Sécurité sociale ({eur(pass_an)} en 2027) de {eur(a - pass_an)}. Au-delà, la retraite complémentaire remplace la retraite de base : les cotisations sur cette partie sont un peu plus basses.")
    elif a > 45000:
        txt.append(f"Il vous manque {eur(pass_an - a)} brut par an pour atteindre le plafond de la Sécurité sociale ({eur(pass_an)} en 2027).")
    return txt


def page_annuelle(a):
    r, ca, fp = B.annuel(a), B.annuel(a, "ca"), B.annuel(a, "fp")
    net, imp = r["net"], impot_part(r["imposable"])
    m12, m13, m14 = net / 12, net / 13, net / 14
    p = rang(net / 12)
    k = eur(a)
    foyers = [("Personne seule", impot_part(r["imposable"])), ("Parent isolé, 1 enfant", impot_part(r["imposable"], False, 1, True)),
              ("Couple, un seul salaire", impot_part(r["imposable"], True)), ("Couple, un seul salaire, 2 enfants", impot_part(r["imposable"], True, 2)),
              ("Couple, deux salaires identiques", impot_part(r["imposable"], True, 0, False, 2))]
    i = ANNUELS.index(a)
    voisins = ANNUELS[max(0, i - 4):i] + ANNUELS[i + 1:i + 5]
    mens = min(MONTANTS, key=lambda m: abs(m - a / 12))
    ca_free = net / 12 / 0.77
    body = outil_annuel(a) + section(f"{k} brut par an, selon le nombre de mois",
        table("Montants avant impôt, hors mutuelle", ["Versements", "Brut à chaque versement", "Net à chaque versement"],
              [[f"{n} mois", eur(a / n, True), f"<strong>{eur(net / n)}</strong>"] for n in (12, 13, 14)]),
        f"Le total de l'année ne change pas : {eur(net)} net. Sur 13 mois, chaque paie ordinaire est plus basse de {eur(m12 - m13)}, et vous récupérez la différence avec le 13e mois. Pour comparer deux offres, regardez toujours le brut annuel.")
    body += section("Après impôt, selon votre foyer",
        table("Net par mois en moyenne sur l'année, sans autre revenu", ["Foyer", "Impôt par an", "Net par mois après impôt"], [[f, eur(x), eur((net - x) / 12)] for f, x in foyers]),
        *niveau(a, r, net, imp))
    body += section("Cadre, non-cadre, fonctionnaire",
        rows([("Non-cadre du privé, net par mois", eur(m12)), ("Cadre du privé, net par mois", eur(ca["net"] / 12)), ("Fonctionnaire titulaire (20 % de primes), net par mois", eur(fp["net"] / 12))]),
        f"Pour le même brut, le statut cadre change très peu le net légal : {eur((net - ca['net']) / 12, True)} de moins par mois. La mutuelle et la prévoyance de l'entreprise pèsent plus lourd.")
    ref = "la moitié des salariés gagnaient moins de 2 238 € net".replace("2 238 €", eur(2238))
    body += section(f"{k} brut, est-ce un bon salaire ?",
        rows([("Par rapport au SMIC", f"{num(a / 12 / SMIC_M, 2)} fois"), ("Taux horaire brut (35 h)", eur(a / 12 / HEURES, True)), ("Taux horaire net (35 h)", eur(m12 / HEURES, True)), ("Brut par jour travaillé (218 jours)", eur(a / 218))]),
        f"D'après les chiffres 2025 de l'{INSEE}, environ <strong>{round(p)} % des salariés du privé</strong> gagnaient moins de {eur(m12)} net par mois à temps plein, primes comprises. {ref[0].upper() + ref[1:]}, et la moyenne était de {eur(2797)}.")
    body += section("Le même revenu en freelance",
        f"Pour garder {eur(m12)} net par mois en micro-entreprise de services, il faut encaisser environ <strong>{eur(ca_free)} par mois</strong>, soit un tarif journalier de {eur(ca_free * 12 / 180)} sur 180 jours facturés. Vous n'avez alors ni congés payés, ni chômage, ni mutuelle d'entreprise."
        + (f" Au-delà de {eur(83600)} par an, le régime micro n'est plus possible." if ca_free * 12 > 83600 else ""),
        '<a href="../../tarif-journalier-freelance/">Calculer votre tarif journalier</a> ou <a href="../../salaire-brut-net/">partir d\'un salaire mensuel</a>.')
    body += section("Autres salaires annuels",
        '  <div class="rows">\n' + "\n".join(f'    <div class="row"><a href="../{v}-euros/">{eur(v)} brut par an</a><span>{eur(B.annuel(v)["net"] / 12)} net par mois</span></div>' for v in voisins) + "\n  </div>",
        f'<a href="../">Voir tout le tableau des salaires annuels</a> ou <a href="../../brut-net/{mens}-euros/">le détail pour {eur(mens)} brut par mois</a>.')
    faq = [(f"Combien font {k} brut par an en net par mois ?", f"{eur(m12)} net par mois sur 12 mois, avant impôt et hors mutuelle, pour un salarié du privé en 2027. Après impôt, une personne seule garde environ {eur((net - imp) / 12)}."),
           (f"{k} brut sur 13 mois, combien en net ?", f"{eur(m13)} net par versement, pour {eur(a / 13, True)} brut. Sur 14 mois : {eur(m14)} net par versement."),
           (f"Et {k} brut pour un cadre ?", f"{eur(ca['net'] / 12)} net par mois sur 12 mois avant impôt, soit presque autant qu'un non-cadre. L'écart se joue sur la mutuelle et la prévoyance."),
           (f"Quel est le brut mensuel pour {k} par an ?", f"{eur(a / 12, True)} brut par mois sur 12 mois, ou {eur(a / 13, True)} sur 13 mois.")]
    make(f"brut-annuel/{a}-euros", f"{k} brut en net 2027 : par mois, sur 13 mois, après impôt",
         f"{k} brut par an = {eur(m12)} net par mois sur 12 mois, {eur(m13)} sur 13 mois, environ {eur((net - imp) / 12)} après impôt pour une personne seule (2027).",
         f"{k} brut par an en net : combien par mois ?",
         f"En 2027, {k} brut par an donnent <strong>{eur(m12)} net par mois</strong> sur 12 mois, ou {eur(m13)} sur 13 mois, avant impôt. Après impôt, une personne seule garde environ {eur((net - imp) / 12)} par mois.",
         body, faq, f"{UR}, {SP}, {INSEE} (salaires 2025). Taux 2027", "Et si vous passiez freelance ?", ("paie.js", "annuel.js"), "initAnnuel();")


def hub_annuel():
    lignes = [[f'<a href="{a}-euros/">{eur(a)}</a>', eur(B.annuel(a)["net"] / 12), eur(B.annuel(a)["net"] / 13), eur((B.annuel(a)["net"] - impot_part(B.annuel(a)["imposable"])) / 12)] for a in ANNUELS]
    r35 = B.annuel(35000)
    body = outil_annuel(35000) + section("Salaire annuel brut en net : le tableau 2027",
        table("Net par mois pour un salarié du privé, hors mutuelle. Impôt calculé pour une personne seule sans enfant.", ["Brut par an", "Net sur 12 mois", "Net sur 13 mois", "Après impôt (12 mois)"], lignes),
        f"Le SMIC à temps plein représente {eur(SMIC_M * 12)} brut par an. Cliquez sur un montant pour voir le net selon votre foyer, le statut cadre et la place de ce salaire en France.")
    body += section("Comment passer du brut annuel au net mensuel",
        '  <ol class="steps">\n    <li><strong>Divisez par le nombre de salaires.</strong> 12, 13 ou 14 selon votre contrat.</li>\n'
        f'    <li><strong>Retirez les cotisations.</strong> Environ {pct(B.prive(2500)["total"] / 2500)} du brut dans le privé, tant que le salaire ne dépasse pas {eur(B.PMSS * 12)} par an.</li>\n'
        '    <li><strong>Retirez votre mutuelle.</strong> Souvent 20 € à 60 € par mois, selon l\'entreprise.</li>\n    <li><strong>Retirez l\'impôt.</strong> Il dépend de tout votre foyer, pas seulement de ce salaire.</li>\n  </ol>',
        "Une prime annuelle ou un 13e mois compris dans le « package » d'une offre baisse la paie de chaque mois. Demandez toujours ce que contient le brut annuel : fixe, variable, 13e mois.")
    faq = [("Combien font 35 000 € brut par an en net ?".replace("35 000 €", eur(35000)), f"{eur(r35['net'])} net par an, soit {eur(r35['net'] / 12)} par mois sur 12 mois ou {eur(r35['net'] / 13)} sur 13 mois, avant impôt."),
           ("Le 13e mois change-t-il le net annuel ?", "Non. Pour un même brut annuel, le net de l'année est le même sur 12 ou 13 mois. Seul le montant de chaque versement change."),
           ("Comment lire un salaire en k€ ?", f"1 k€ vaut {eur(1000)}. Une offre à 38 k€ correspond à {eur(38000)} brut par an, soit {eur(B.annuel(38000)['net'] / 12)} net par mois sur 12 mois."),
           ("Quel brut annuel pour 2 000 € net par mois ?".replace("2 000 €", eur(2000)), f"Environ {eur(round(2000 / (B.prive(2500)['net'] / 2500) * 12, -2))} brut par an sur 12 mois, avant impôt et hors mutuelle.")]
    make("brut-annuel", "Salaire brut annuel en net mensuel 2027 : calcul et tableau",
         f"Convertissez un salaire annuel brut en net par mois, sur 12, 13 ou 14 mois, avant et après impôt. {eur(35000)} brut = {eur(r35['net'] / 12)} net par mois.",
         "Salaire brut annuel : combien en net par mois ?",
         "Une offre à 32, 38 ou 45 k€ ? Entrez le brut annuel, le nombre de mois et votre foyer : le simulateur donne le net de chaque paie et ce qu'il reste après impôt.",
         body, faq, f"{UR}, {SP}. Taux 2027", "Et si vous passiez freelance ?", ("paie.js", "annuel.js"), "initAnnuel();")


# ------------------------------------------------------------------ SMIC selon les heures
def smic_h(h):
    """(brut, net) mensuels au SMIC pour h heures par semaine."""
    b = SMIC_H * min(h, 35) * 52 / 12
    b = SMIC_M if h >= 35 else b
    bh, nh = B.heures_sup(SMIC_H, max(0, h - 35) * 52 / 12)
    return b + bh, B.prive(b)["net"] + nh


def page_smic(h):
    b, n = smic_h(h)
    partiel = h < 35
    pa = lambda net, **k: B.prime_activite([net], **k)
    cas = [("Seul, sans enfant", {}), ("Seul, 1 enfant", dict(enfants=1)), ("Couple, un seul salaire", dict(couple=True)), ("Couple, un seul salaire, 2 enfants", dict(couple=True, enfants=2))]
    body = section(f"SMIC pour {h} heures : tous les montants",
        rows([("Heures payées par mois", num(h * 52 / 12, 2) + " h"), ("Brut par mois", eur(b, True)), ("Net par mois avant impôt", f"<strong>{eur(n, True)}</strong>"), ("Net par semaine", eur(n * 12 / 52, True)),
              ("Brut par an", eur(b * 12)), ("Net par an", eur(n * 12))]),
        f"Le calcul : {num(h)} heures × 52 semaines ÷ 12 mois, au SMIC de {eur(SMIC_H, True)} brut de l'heure en vigueur au 1er janvier 2027. Votre part de mutuelle se retire en plus.")
    body += section(f"La prime d'activité avec {h} heures",
        table("Estimation par mois, sans aide au logement ni autre revenu", ["Foyer", "Prime d'activité", "Net + prime"], [[c, eur(pa(n, **k)), eur(n + pa(n, **k))] for c, k in cas]),
        'La CAF regarde les trois derniers mois et tous les revenus du foyer. Si vous touchez l\'APL, la prime baisse de 77 € à 190 € selon la taille du foyer. <a href="../../prime-activite/">Calculer votre prime d\'activité</a>.')
    if partiel:
        p35, p = pa(SMIC_NET), pa(n)
        dixieme, tiers = h / 10, h / 3
        gain = B.heures_sup(SMIC_H, 1)[1] / 1.25 * 1.10
        body += section("Passer à 35 heures : ce que vous gagnez vraiment",
            rows([("Net en plus par mois", eur(SMIC_NET - n)), ("Prime d'activité, personne seule", ("− " if p35 < p else "+ ") + eur(abs(p35 - p))), ("Gain réel par mois", f"<strong>{eur(SMIC_NET + p35 - n - p)}</strong>")]),
            f"Passer de {h} à 35 heures ajoute {eur(SMIC_NET - n)} net, mais la prime d'activité {'baisse' if p35 < p else 'augmente'} de {eur(abs(p35 - p))}. Il vous reste donc {eur(SMIC_NET + p35 - n - p)} de plus chaque mois.")
        body += section("Les heures complémentaires",
            f"À temps partiel, les heures faites en plus du contrat sont majorées de 10 % dans la limite d'un dixième de la durée prévue, soit {num(dixieme)} heures par semaine ici. Au-delà, et jusqu'à un tiers ({num(tiers)} heures) si un accord le permet, la majoration est de 25 %. Une heure complémentaire au SMIC majorée de 10 % rapporte environ {eur(gain, True)} net, sans impôt.",
            "Votre durée totale doit toujours rester sous 35 heures par semaine."
            + (" Un contrat de moins de 24 heures par semaine n'est possible que dans certains cas : demande écrite du salarié, étudiant de moins de 26 ans, accord de branche, contrat de 7 jours au plus." if h < 24 else " 24 heures par semaine est la durée minimale légale d'un temps partiel, sauf exceptions." if h == 24 else ""))
    else:
        hs = h - 35
        bh, nh = B.heures_sup(SMIC_H, hs * 52 / 12)
        body += section("Le détail des heures au-delà de 35",
            rows([("SMIC pour 35 heures, net", eur(SMIC_NET, True)), (f"{hs} heures supplémentaires par semaine, brut", eur(bh, True)), (f"{hs} heures supplémentaires par semaine, net", eur(nh, True)), ("Total net par mois", eur(n, True))]),
            f"Les {hs} heures en plus chaque semaine représentent {num(hs * 52 / 12, 2)} heures par mois. Elles sont majorées de 25 %, ne supportent presque que la CSG et la CRDS, et ne sont pas imposées jusqu'à {eur(7500)} nets par an. Un accord d'entreprise peut prévoir une majoration plus faible, d'au moins 10 %.",
            '<a href="../../heures-supplementaires-net/">Calculer vos heures supplémentaires avec un autre taux horaire</a>.')
    autres = [x for x in SMIC_HEURES if x != h]
    body += section("SMIC net pour une autre durée",
        '  <div class="rows">\n' + "\n".join(f'    <div class="row"><a href="../{x}-heures/">{x} heures par semaine</a><span>{eur(smic_h(x)[1])} net</span></div>' for x in autres)
        + f'\n    <div class="row"><a href="../">35 heures par semaine</a><span>{eur(SMIC_NET)} net</span></div>\n  </div>')
    faq = [(f"Quel est le SMIC net pour {h} heures par semaine en 2027 ?", f"{eur(n, True)} net par mois avant impôt, pour {eur(b, True)} brut."),
           (f"Combien gagne-t-on par semaine au SMIC avec {h} heures ?", f"Environ {eur(n * 12 / 52, True)} net par semaine, soit {eur(SMIC_NET / HEURES, True)} net pour une heure normale."),
           (f"A-t-on droit à la prime d'activité avec {h} heures au SMIC ?", f"Oui, si les autres revenus du foyer ne sont pas trop élevés. Une personne seule sans aide au logement touche environ {eur(pa(n))} par mois."),
           ("Le SMIC va-t-il augmenter en 2027 ?", "Le montant n'a pas changé au 1er janvier 2027. Une nouvelle hausse automatique peut avoir lieu dans l'année si l'inflation dépasse 2 % depuis la dernière revalorisation.")]
    make(f"smic-net/{h}-heures", f"SMIC net {h}h en 2027 : montant par mois et par semaine",
         f"SMIC pour {h} heures par semaine en 2027 : {eur(n)} net et {eur(b)} brut par mois. Net par semaine, prime d'activité et {'passage à 35 h' if partiel else 'heures supplémentaires'}.",
         f"SMIC net pour {h} heures par semaine en 2027",
         f"Au SMIC de {eur(SMIC_H, True)} brut de l'heure, {h} heures par semaine donnent <strong>{eur(n)} net par mois</strong> avant impôt, pour {eur(b)} brut.",
         body, faq, f"{SP}, {UR}. SMIC au 1er janvier 2027", "Un revenu en plus à côté de votre emploi ?")


# ------------------------------------------------------------------ primes
def primes():
    tab = [100, 200, 300, 500, 800, 1000, 1500, 2000, 2500, 3000, 4000, 5000]
    n = lambda m: B.prime(2500, m)
    fp = lambda m: B.prime(2500, m, "fp")
    body = tool("Votre prime", [
        field("montant", "Montant brut de la prime (€)", 1000),
        select("type", "Type de prime", [("n", "Prime classique (13e mois, exceptionnelle, objectifs, Noël…)"), ("ppv", "Prime de partage de la valeur exonérée"), ("ppvi", "Prime de partage de la valeur, cas général")]),
        field("sal", "Votre salaire brut mensuel (€)", 2500, hint="Il sert à savoir si la prime dépasse le plafond de la Sécurité sociale."),
        select("statut", "Statut", [("nc", "Non-cadre du privé"), ("ca", "Cadre du privé"), ("fp", "Fonctionnaire titulaire")]),
        select("tmi", "Votre tranche d'imposition", [("0", "0 % (non imposable)"), ("0.11", "11 %"), ("0.3", "30 %"), ("0.41", "41 %"), ("0.45", "45 %")]),
    ], ("Net avant impôt", "net", "netP"), ("Net après impôt", "apres", "apresS"), [
        ("Prime brute", "rB", 0), ("Cotisations, CSG et CRDS", "rC", 0), ("Net avant impôt", "rN", 0), ("Impôt sur cette prime", "rI", 0), ("Ce qu'il vous reste", "rA", 1)],
        "Taux légaux 2027. L'impôt est estimé à votre tranche ; le prélèvement à la source de votre fiche de paie peut être différent, la régularisation se fait l'année suivante.")
    body += section("Prime brute en net : le tableau 2027",
        table("Montants avant impôt", ["Prime brute", "Net dans le privé", "Net fonctionnaire", "Net privé, tranche à 11 %"], [[eur(m), eur(n(m)), eur(fp(m)), eur(n(m) - (n(m) + m * 0.9825 * 0.029) * 0.9 * 0.11)] for m in tab]),
        f"Dans le privé, une prime supporte les mêmes cotisations que le salaire : il reste {pct(n(1000) / 1000)} du brut tant que votre salaire de l'année ne dépasse pas {eur(B.PMSS * 12)}. Au-dessus, le résultat change peu.")
    body += section("La prime de partage de la valeur en 2027",
        "La prime de partage de la valeur (ancienne « prime Macron ») n'est pas soumise aux cotisations sociales. Elle échappe aussi à la CSG, à la CRDS et à l'impôt si vous avez gagné moins de 3 fois le SMIC sur les 12 mois précédents, et que votre entreprise compte :",
        '  <ol class="steps">\n    <li><strong>Moins de 50 salariés</strong> : primes versées jusqu\'au 31 décembre 2027.</li>\n    <li><strong>50 salariés ou plus</strong> : primes versées du 1er janvier au 30 juin 2027.</li>\n  </ol>',
        f"Dans les autres cas, il reste la CSG et la CRDS (9,7 %) puis l'impôt. Ces règles viennent de la loi de financement de la Sécurité sociale pour 2027, adoptée le 18 décembre 2026 mais pas encore publiée au {B.MAJ_TXT}. Le plafond annuel exonéré sera fixé par décret.")
    body += section("13e mois, prime de Noël, prime exceptionnelle : tout est en brut",
        "Un 13e mois, une prime d'objectifs, d'ancienneté, de vacances ou de fin d'année est annoncé en brut, sauf mention contraire. Pour un 13e mois égal à votre salaire, le net est donc le même que celui de votre paie habituelle, avant la mutuelle.",
        "La paie du mois où tombe la prime peut sembler plus taxée. C'est le prélèvement à la source : votre taux s'applique à un montant plus élevé ce mois-là, mais votre impôt de l'année ne dépend que du total.",
        'Pour voir l\'effet sur l\'année, utilisez le <a href="../brut-annuel/">simulateur de salaire annuel</a> ou le <a href="../impot-2027/">simulateur d\'impôt 2027</a>.')
    faq = [(f"Une prime de {eur(1000)} brut, ça fait combien en net ?", f"{eur(n(1000))} net avant impôt pour un salarié du privé, cadre ou non, et {eur(fp(1000))} pour un fonctionnaire titulaire."),
           (f"Une prime de {eur(500)} brut en net ?", f"{eur(n(500))} net avant impôt dans le privé, soit environ {eur(n(500) - (n(500) + 500 * 0.9825 * 0.029) * 0.9 * 0.11)} après impôt dans la tranche à 11 %."),
           ("Le 13e mois est-il net ou brut ?", "Il est exprimé en brut. Il supporte les mêmes cotisations et le même impôt que votre salaire."),
           ("La prime de Noël est-elle imposable ?", "Oui, si elle est versée en argent par l'employeur : elle est traitée comme du salaire. Les cartes cadeaux restent exonérées dans certaines limites."),
           ("Une prime fait-elle changer de tranche d'impôt ?", "Seule la partie du revenu qui dépasse le seuil est taxée au taux supérieur. Une prime ne peut donc jamais vous faire perdre d'argent à cause de l'impôt sur le revenu.")]
    script = """function render(){
  var m=val('montant'),t=$('type').value,tmi=parseFloat($('tmi').value),st=$('statut').value,s=val('sal'),net,imposable;
  if(t==='ppv'){net=m;imposable=0}
  else if(t==='ppvi'){net=m*(1-PAIE.csgD-PAIE.csgND);imposable=m*(1-PAIE.csgD)}
  else{net=primeNette(s,m,st);imposable=net+m*0.9825*PAIE.csgND}
  var imp=imposable*0.9*tmi;
  put({net:eur.format(net),netP:m?pc.format(net/m)+' du brut':'',apres:eur.format(net-imp),apresS:tmi?'dans la tranche à '+Math.round(tmi*100)+' %':'non imposable',
    rB:eur2.format(m),rC:'− '+eur2.format(m-net),rN:eur2.format(net),rI:'− '+eur2.format(imp),rA:eur2.format(net-imp)});
  $('verdict').textContent=t==='ppv'?'Prime exonérée de cotisations, de CSG-CRDS et d\\'impôt, si vous gagnez moins de 3 SMIC et que votre entreprise remplit les conditions ci-dessous.':t==='ppvi'?'Hors du régime renforcé, seules la CSG et la CRDS sont retirées, puis l\\'impôt.':'';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("prime-brut-net", "Prime brut en net 2027 : simulateur et tableau",
         f"Convertissez une prime brute en net en 2027 : 13e mois, prime exceptionnelle, prime Macron. {eur(1000)} brut = {eur(n(1000))} net avant impôt. Privé et fonction publique.",
         "Prime brute en net : combien allez-vous toucher ?",
         "Entrez le montant brut de votre prime. Le simulateur retire les cotisations, puis l'impôt, et traite à part la prime de partage de la valeur.",
         body, faq, f"{UR}, {SP}, loi de financement de la Sécurité sociale pour 2027 (texte adopté le 18 décembre 2026)", "Un revenu en plus qui ne dépend pas d'une prime ?", ("paie.js",), script)


# ------------------------------------------------------------------ intérim
def interim():
    taux = [SMIC_H, 13, 13.5, 14, 14.5, 15, 16, 17, 18, 20, 22, 25]

    def mois(t, hs=0):
        bh, nh = B.heures_sup(t, hs)
        base = t * HEURES
        ifm, cp, tot = B.precarite(base + bh)
        return base + bh, tot, B.prive(tot - bh)["net"] + nh
    l35 = [[eur(t, True), eur(mois(t)[0]), eur(B.prive(t * HEURES)["net"]), f"<strong>{eur(mois(t)[2])}</strong>"] for t in taux]
    l39 = [[eur(t, True), eur(mois(t, 4 * 52 / 12)[1]), f"<strong>{eur(mois(t, 4 * 52 / 12)[2])}</strong>"] for t in taux[:9]]
    s, s13 = mois(SMIC_H), mois(13)
    body = tool("Votre mission", [
        field("taux", "Taux horaire brut (€)", 13, hint=f"Au moins {eur(SMIC_H, True)} (SMIC)."),
        field("h", "Heures normales dans le mois", 151.67, hint="151,67 heures pour un mois complet à 35 heures par semaine."),
        field("h25", "Heures supplémentaires à 25 % dans le mois", 0, hint="17,33 heures par mois si vous êtes à 39 heures par semaine."),
        field("primes", "Primes brutes (€)", 0, hint="Prime d'équipe, de nuit, de salissure… Sans les paniers et indemnités de trajet."),
        check("ifm", "Indemnité de fin de mission (10 %)", True), check("cp", "Congés payés versés en fin de mission (10 %)", True),
    ], ("Net avant impôt", "net", "netS"), ("Sans les indemnités", "sans", "sansS"), [
        ("Salaire de base et primes", "rB", 0), ("Heures supplémentaires", "rH", 0), ("Indemnité de fin de mission", "rI", 0), ("Congés payés", "rC", 0), ("Total brut", "rT", 0), ("Cotisations salariales", "rX", 0), ("Net avant impôt", "rN", 1)],
        "Taux légaux 2027, hors mutuelle, paniers repas et indemnités de déplacement. Seul votre contrat de mission fait foi.")
    body += section("Salaire intérim brut en net : le tableau à 35 heures",
        table("Pour un mois complet (151,67 heures), avant impôt", ["Taux horaire brut", "Brut de base", "Net sans indemnités", "Net avec IFM et congés"], l35),
        "Avec les deux indemnités de 10 %, le total brut est supérieur de 21 % au salaire de base : la seconde se calcule sur le salaire augmenté de la première.")
    body += section("Intérim à 39 heures par semaine",
        table("Avec 4 heures supplémentaires par semaine, majorées de 25 %, indemnités comprises", ["Taux horaire brut", "Total brut", "Net par mois"], l39))
    body += section("Comment calculer l'IFM et les congés payés",
        '  <ol class="steps">\n'
        f'    <li><strong>Salaire de base.</strong> Taux horaire × heures : 13 € × 151,67 = {eur(s13[0], True)}.</li>\n'
        f'    <li><strong>IFM.</strong> 10 % du brut de la mission : {eur(B.precarite(s13[0])[0], True)}.</li>\n'
        f'    <li><strong>Congés payés (ICCP).</strong> 10 % du brut et de l\'IFM réunis : {eur(B.precarite(s13[0])[1], True)}.</li>\n'
        f'    <li><strong>Total.</strong> {eur(s13[1], True)} brut, soit {eur(s13[2])} net avant impôt.</li>\n  </ol>',
        "Ces deux indemnités sont versées à la fin de la mission, ou chaque mois selon l'agence. Certaines agences permettent de les placer sur un compte épargne temps : vérifiez votre espace intérimaire.")
    body += section("Quand l'IFM n'est pas due",
        "Vous ne touchez pas l'indemnité de fin de mission si vous êtes embauché en CDI par l'entreprise juste après, si vous rompez le contrat vous-même, en cas de faute grave ou de force majeure, et pour certains contrats saisonniers ou d'usage. Les congés payés, eux, sont toujours dus.",
        'Après la mission, vous pouvez avoir droit au chômage si vous avez travaillé au moins 130 jours ou 910 heures sur 24 mois : <a href="../allocation-chomage/">estimer votre allocation</a>.')
    faq = [("Quel est le salaire net d'un intérimaire au SMIC en 2027 ?", f"{eur(s[2])} net par mois à temps plein avec l'indemnité de fin de mission et les congés payés, contre {eur(SMIC_NET)} sans ces indemnités."),
           ("Combien font 13 € brut de l'heure en intérim ?", f"{eur(s13[2])} net pour un mois complet à 35 heures, indemnités comprises, avant impôt."),
           ("L'IFM et les congés payés sont-ils imposables ?", "Oui. Ils supportent les cotisations et l'impôt sur le revenu, comme le salaire."),
           ("L'IFM se calcule-t-elle sur les heures supplémentaires ?", "Oui, elle porte sur toute la rémunération brute de la mission, heures supplémentaires et primes comprises.")]
    script = """function render(){
  var t=val('taux'),base=t*val('h')+val('primes'),hs=heuresSup(t,val('h25'),0),p=precarite(base+hs.brut,$('ifm').checked?0.1:0,$('cp').checked?0.1:0);
  var net=salairePrive(p.total-hs.brut,false).net+hs.net,sans=salairePrive(base,false).net+hs.net;
  put({net:eur.format(net),netS:'pour '+(val('h')+val('h25')).toLocaleString('fr-FR',{maximumFractionDigits:2})+' heures',sans:eur.format(sans),sansS:'écart de '+eur.format(net-sans)+' net',
    rB:eur2.format(base),rH:eur2.format(hs.brut),rI:eur2.format(p.ind),rC:eur2.format(p.cp),rT:eur2.format(p.total),rX:'− '+eur2.format(p.total-net),rN:eur2.format(net)});
  var bas=t&&t<PAIE.smicH-0.005;$('verdict').className='verdict'+(bas?' warn':'');
  $('verdict').textContent=bas?'Ce taux est inférieur au SMIC ('+eur2.format(PAIE.smicH)+' brut de l\\'heure) : il n\\'est pas légal.':'';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("salaire-interim-net", "Salaire intérim brut en net 2027 : IFM et congés compris",
         f"Calculez votre salaire net en intérim en 2027 avec IFM, congés payés et heures supplémentaires. 13 € brut de l'heure = {eur(s13[2])} net par mois.",
         "Salaire intérim : combien en net, IFM et congés compris ?",
         "Entrez votre taux horaire et vos heures. Le simulateur ajoute l'indemnité de fin de mission et les congés payés, puis retire les cotisations.",
         body, faq, f"{SP}, {UR}, articles L. 1251-19 et L. 1251-32 du Code du travail", "Fixer vos tarifs plutôt que les subir ?", ("paie.js",), script)


def cdd():
    ex = [(m, d) for m, d in ((SMIC_M, 3), (SMIC_M, 6), (2000, 6), (2200, 6), (2500, 6), (2500, 12), (3000, 12), (3000, 18))]
    lignes = []
    for m, d in ex:
        i, c, _ = B.precarite(m * d)
        k = B.prive(2500)["net"] / 2500
        lignes.append([f"{eur(m)} × {d} mois", eur(i), eur(i * k), eur((i + c) * k)])
    body = tool("Votre CDD", [
        field("sal", "Salaire brut mensuel (€)", 2000, hint="Primes comprises."), field("mois", "Durée du contrat (mois)", 6, mx=36),
        select("taux", "Taux de la prime de précarité", [("0.1", "10 % (cas général)"), ("0.06", "6 % (si un accord le prévoit)")]),
        field("jours", "Jours de congés déjà pris", 0, hint="Vous gagnez 2,5 jours ouvrables par mois. Les jours non pris vous sont payés."),
    ], ("Prime de précarité nette", "net", "netB"), ("Avec les congés payés", "tot", "totS"), [
        ("Salaires bruts du contrat", "rS", 0), ("Prime de précarité brute", "rP", 0), ("Congés payés non pris, brut", "rC", 0), ("Cotisations salariales", "rX", 0), ("Net versé en plus à la fin", "rN", 1)],
        "Congés payés calculés au dixième. Montants avant impôt, hors mutuelle.")
    body += section("Prime de précarité : exemples 2027",
        table("Prime à 10 %, congés payés non pris", ["Salaire et durée", "Prime brute", "Prime nette", "Prime et congés, net"], lignes),
        "La prime se calcule sur tous les salaires bruts versés pendant le contrat, primes et heures supplémentaires comprises. Elle arrive avec la dernière paie.")
    body += section("Quand la prime n'est pas due",
        '  <ol class="steps">\n    <li><strong>Vous passez en CDI</strong> dans la même entreprise juste après le CDD.</li>\n    <li><strong>Vous refusez un CDI</strong> pour le même poste ou un poste similaire, avec un salaire au moins égal.</li>\n'
        "    <li><strong>Vous rompez le contrat</strong> avant la fin, même pour un CDI ailleurs.</li>\n    <li><strong>Faute grave ou force majeure.</strong></li>\n"
        "    <li><strong>CDD saisonnier, CDD d'usage</strong> (hôtellerie, spectacle, enseignement…), ou job d'étudiant pendant les vacances scolaires.</li>\n  </ol>",
        "Si votre CDD est renouvelé, la prime est versée à la fin de l'ensemble, sur le total des salaires.")
    p = B.precarite(12000)
    k = B.prive(2000)["net"] / 2000
    faq = [(f"Quelle prime de précarité pour 6 mois à {eur(2000)} brut ?", f"{eur(p[0])} brut, soit {eur(p[0] * k)} net avant impôt. Avec les congés non pris, vous touchez {eur((p[0] + p[1]) * k)} net en plus de votre dernière paie."),
           ("La prime de précarité est-elle imposable ?", "Oui. Elle supporte les cotisations sociales et l'impôt sur le revenu, comme le salaire."),
           ("Quand la prime de précarité est-elle versée ?", "À la fin du contrat, avec le dernier salaire. Elle doit apparaître sur la fiche de paie."),
           ("Le taux peut-il être de 6 % ?", "Oui, si un accord de branche ou d'entreprise le prévoit et propose en échange un accès à la formation professionnelle.")]
    script = """function render(){
  var s=val('sal'),m=Math.min(val('mois'),36),t=parseFloat($('taux').value),base=s*m,p=precarite(base,t,0.1),acquis=2.5*m,reste=acquis?Math.max(0,1-val('jours')/acquis):0;
  var cp=p.cp*reste,k=s?salairePrive(Math.min(s,PAIE.pmss),false).net/Math.min(s,PAIE.pmss):0,brut=p.ind+cp;
  put({net:eur.format(p.ind*k),netB:eur.format(p.ind)+' brut',tot:eur.format(brut*k),totS:'net, en plus de la dernière paie',rS:eur2.format(base),rP:eur2.format(p.ind),rC:eur2.format(cp),rX:'− '+eur2.format(brut*(1-k)),rN:eur2.format(brut*k)});
  $('verdict').textContent=val('mois')>18?'Un CDD dure en général 18 mois au maximum, renouvellements compris. Des durées plus longues existent dans quelques cas.':'';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("prime-precarite-cdd", "Prime de précarité CDD 2027 : calcul du montant net",
         f"Calculez votre prime de fin de CDD en net, avec les congés payés non pris. 6 mois à {eur(2000)} brut = {eur(p[0] * k)} net de prime. Taux, conditions et cas sans prime.",
         "Prime de précarité : combien à la fin de votre CDD ?",
         "Entrez votre salaire et la durée du contrat. Le simulateur calcule la prime de 10 %, les congés payés non pris et le net versé avec votre dernière paie.",
         body, faq, f"{SP}, {UR}, articles L. 1243-8 à L. 1243-10 du Code du travail", "Entre deux contrats, trouvez vos propres clients.", ("paie.js",), script)


# ------------------------------------------------------------------ prime d'activité
def activite():
    cas = [("Seul", {}), ("Seul, 1 enfant", dict(enfants=1)), ("Couple", dict(couple=True)), ("Couple, 2 enfants", dict(couple=True, enfants=2))]
    nets = [600, 800, 1000, 1200, 1400, round(SMIC_NET), 1600, 1800, 2000, 2200, 2500, 2900, 3500]
    v = lambda x: eur(x) if x else "0 €".replace(" ", "\u00a0")

    def maxi(**k):
        x = 700
        while B.prime_activite([x], **k) > 0:
            x += 1
        return x
    lim = [(c, maxi(**k)) for c, k in (("Seul, sans enfant", {}), ("Seul, 1 enfant", dict(enfants=1)), ("Seul, 2 enfants", dict(enfants=2)), ("Couple, un seul salaire", dict(couple=True)),
                                       ("Couple, un seul salaire, 1 enfant", dict(couple=True, enfants=1)), ("Couple, un seul salaire, 2 enfants", dict(couple=True, enfants=2)))]
    # couple avec deux salaires égaux
    x = 700
    while B.prime_activite([x, x], couple=True) > 0:
        x += 1
    lim.append(("Couple, deux salaires égaux", 2 * x))
    sm = B.prime_activite([SMIC_NET])
    body = tool("Votre foyer", [
        select("sit", "Situation", [("s", "Seul, avec ou sans enfant"), ("p", "Parent isolé depuis peu (majoration)"), ("c", "En couple")], "La majoration dure 12 mois après une séparation ou une naissance, ou jusqu'aux 3 ans du plus jeune enfant."),
        select("enf", "Enfants à charge", [(i, str(i)) for i in range(7)]),
        field("n1", "Votre salaire net mensuel (€)", round(SMIC_NET), hint="Prenez le « montant net social » de votre fiche de paie, en moyenne sur 3 mois."),
        field("n2", "Salaire net mensuel du conjoint (€)", 0),
        field("autres", "Autres ressources du foyer (€ par mois)", 0, hint="Allocations familiales, pension alimentaire, chômage, loyers… Sans l'aide au logement."),
        check("apl", "Je touche une aide au logement, je suis logé gratuitement ou propriétaire sans crédit"),
    ], ("Prime d'activité estimée", "pa", "paS"), ("Salaire + prime", "tot", "totS"), [
        ("Montant forfaitaire du foyer", "rF", 0), ("59,85 % des revenus du travail", "rP", 0), ("Bonus individuel", "rB", 0), ("Ressources du foyer", "rR", 0), ("Prime d'activité", "rT", 1)],
        "Estimation à partir du barème public. Seule la CAF ou la MSA calcule votre droit exact, à partir de vos trois derniers mois.")
    body += section("Prime d'activité selon le salaire net",
        table("Montant estimé par mois. Couples : un seul salaire. Sans aide au logement ni autre revenu.", ["Salaire net"] + [c for c, _ in cas], [[eur(n) + (" (SMIC)" if n == round(SMIC_NET) else "")] + [v(B.prime_activite([n], **k)) for _, k in cas] for n in nets]),
        f"Avec une aide au logement, retirez {eur(B.pa_logement(1))} pour une personne seule, {eur(B.pa_logement(2))} pour deux personnes et {eur(B.pa_logement(3))} à partir de trois.",
        f"Un parent qui vient de se séparer ou d'avoir un enfant touche plus : le montant forfaitaire passe de {eur(B.pa_forfait(False, 1))} à {eur(B.pa_forfait(False, 1, True))} avec un enfant, pendant 12 mois ou jusqu'aux 3 ans du plus jeune.")
    body += section("Salaire maximum pour toucher la prime d'activité",
        table("Au-delà de ce salaire net du foyer, la prime tombe à zéro (sans aide au logement ni autre revenu)", ["Foyer", "Salaire net maximum"], [[c, eur(m)] for c, m in lim]),
        "La prime n'est pas versée si elle est inférieure à 15 € par mois. Il faut avoir au moins 18 ans, travailler et résider en France. Les étudiants et apprentis y ont droit seulement s'ils gagnent un salaire suffisant.")
    body += section("Comment elle est calculée",
        f"La CAF part d'un montant forfaitaire ({eur(B.PA_BASE, True)} pour une personne seule, plus pour un couple ou avec des enfants). Elle ajoute 59,85 % des revenus du travail, puis un bonus pour chaque personne qui gagne plus de {eur(59 * SMIC_H, True)} par mois. Ce bonus atteint {eur(B.PA_BONUS, True)} à partir de {eur(138 * SMIC_H, True)}. Elle retire enfin toutes les ressources du foyer.",
        f"Exemple au SMIC, seul et sans aide au logement : {eur(B.PA_BASE, True)} + {eur(B.PA_TAUX * SMIC_NET, True)} + {eur(B.pa_bonus(SMIC_NET), True)} − {eur(SMIC_NET, True)} = <strong>{eur(sm)} par mois</strong>.",
        "En pratique, 100 € de salaire en plus font baisser la prime d'environ 40 € une fois le bonus au maximum : vous gagnez toujours à travailler davantage.")
    body += section("Et si vous êtes micro-entrepreneur ?",
        "Vous y avez droit aussi. La CAF retient votre chiffre d'affaires des trois derniers mois après abattement : 71 % en vente, 50 % en services, 34 % en activité libérale. Entrez ce montant dans le simulateur à la place du salaire.",
        '<a href="../revenu-net-micro-entrepreneur/">Calculer votre revenu net de micro-entrepreneur</a>.')
    faq = [("Quel est le montant de la prime d'activité au SMIC en 2027 ?", f"Environ {eur(sm)} par mois pour une personne seule sans enfant ni aide au logement, avec un SMIC net de {eur(SMIC_NET)}. Avec une aide au logement, environ {eur(B.prime_activite([SMIC_NET], logement=True))}."),
           ("Quel est le salaire maximum pour y avoir droit ?", f"Environ {eur(lim[0][1])} net par mois pour une personne seule, {eur(lim[1][1])} pour une personne seule avec un enfant et {eur(lim[3][1])} pour un couple avec un seul salaire."),
           ("La prime d'activité est-elle imposable ?", "Non. Vous n'avez pas à la déclarer aux impôts."),
           ("La prime d'activité augmente-t-elle en 2027 ?", "Le budget 2027 prévoit de ne pas relever le montant forfaitaire en avril. Le montant dépend donc surtout de l'évolution de votre salaire et du SMIC."),
           ("Comment la demander ?", "Sur caf.fr, ou msa.fr pour le régime agricole. Il faut ensuite valider sa déclaration de ressources tous les trois mois. La demande n'est pas rétroactive : faites-la dès que vous y avez droit.")]
    script = """function render(){
  var c=$('sit').value==='c',iso=$('sit').value==='p',e=parseInt($('enf').value,10);
  $('n2').closest('.field').style.display=c?'':'none';
  var rev=c?[val('n1'),val('n2')]:[val('n1')],p=primeActivite(rev,c,e,iso,val('autres'),$('apl').checked),s=rev.reduce(function(a,b){return a+b},0);
  put({pa:eur.format(p.montant),paS:p.montant?eur.format(p.montant*3)+' par trimestre':'par mois',tot:eur.format(s+p.montant),totS:'par mois pour le foyer',
    rF:eur2.format(p.forfait),rP:'+ '+eur2.format(p.part),rB:'+ '+eur2.format(p.bonus),rR:'− '+eur2.format(p.ressources),rT:eur2.format(p.montant)});
  $('verdict').textContent=!s?'La prime d\\'activité est réservée aux personnes qui travaillent : entrez un salaire.':iso&&!e?'Le statut de parent isolé suppose au moins un enfant à charge.':p.montant?'':'Avec ces revenus, le calcul donne moins de 15 € par mois : la prime n\\'est pas versée.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("prime-activite", "Simulateur prime d'activité 2027 : montant et plafonds",
         f"Estimez votre prime d'activité selon votre salaire net et votre foyer. Au SMIC, une personne seule touche environ {eur(sm)} par mois. Tableau et salaire maximum.",
         "Prime d'activité 2027 : combien pouvez-vous toucher ?",
         "Entrez votre salaire net et la composition de votre foyer. Le simulateur applique le barème de la CAF et montre chaque étape du calcul.",
         body, faq, '<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F2882" target="_blank" rel="noopener">Service-Public (prime d\'activité)</a>, <a href="https://www.caf.fr/" target="_blank" rel="noopener">CAF</a>. Barème en vigueur depuis le 1er avril 2026, seuils au 1er décembre 2026',
         "Compléter votre salaire avec vos propres clients ?", ("paie.js",), script)


# ------------------------------------------------------------------ allocation chômage
def chomage():
    sal = [SMIC_M, 2000, 2200, 2300, 2500, 2800, 3000, 3500, 4000, 4500, 5000, 6000, 8000]
    a = {s: B.are(s) for s in sal}
    seuil57 = next(s for s in range(1900, 3000) if 0.57 * (s * 12 / 365) >= 0.404 * (s * 12 / 365) + B.ARE_FIXE)
    degr = next(s for s in range(3000, 7000) if B.are(s)["brut_jour"] > B.ARE_DEGR)
    body = tool("Votre dernier emploi", [
        field("sal", "Salaire brut mensuel moyen (€)", 2500), field("primes", "Primes brutes sur 12 mois (€)", 0, hint="13e mois, primes annuelles. Sans les indemnités de rupture."),
        field("mois", "Mois travaillés sur les 24 derniers mois", 24, mx=36, hint="Sur les 36 derniers mois si vous avez 55 ans ou plus."),
        field("age", "Votre âge à la fin du contrat", 30, mx=70),
        select("motif", "Fin du contrat", [("n", "Licenciement, fin de CDD ou d'intérim"), ("rc", "Rupture conventionnelle")]),
    ], ("Allocation nette par mois", "net", "netS"), ("Durée maximale", "dur", "durS"), [
        ("Salaire journalier de référence", "rS", 0), ("Allocation brute par jour", "rJ", 0), ("Allocation brute par mois (30 jours)", "rB", 0), ("Retraite complémentaire", "rR", 0), ("CSG et CRDS", "rC", 0), ("Net avant impôt par mois", "rN", 1)],
        "Pour un emploi à temps plein, au même salaire et sans interruption. Un temps partiel, des périodes sans contrat ou plusieurs employeurs changent le calcul.")
    body += section("Allocation chômage selon le salaire brut",
        table("Personne qui a travaillé sans interruption à temps plein", ["Salaire brut", "Allocation par jour", "Brut par mois", "Net par mois", "Part du net"],
              [[eur(s) + (" (SMIC)" if s == SMIC_M else ""), eur(a[s]["brut_jour"], True), eur(a[s]["brut"]), f'<strong>{eur(a[s]["net"])}</strong>', f'{round(a[s]["net"] / B.prive(s)["net"] * 100)} %'] for s in sal]),
        "La dernière colonne compare l'allocation à votre ancien salaire net. Le versement est le même chaque mois, sur une base de 30 jours.")
    body += section("Comment l'allocation est calculée",
        '  <ol class="steps">\n    <li><strong>Salaire journalier de référence.</strong> Vos salaires bruts des 24 derniers mois, divisés par le nombre de jours de la période. Pour un emploi stable : salaire annuel ÷ 365.</li>\n'
        f'    <li><strong>Deux formules, la meilleure gagne.</strong> 40,4 % du salaire journalier + {eur(B.ARE_FIXE, True)}, ou 57 % du salaire journalier. La seconde devient meilleure à partir d\'environ {eur(seuil57)} brut par mois.</li>\n'
        f'    <li><strong>Un minimum et un maximum.</strong> Au moins {eur(B.ARE_MIN, True)} par jour, et jamais plus de 75 % du salaire journalier.</li>\n'
        f'    <li><strong>Les retenues.</strong> 3 % du salaire journalier pour la retraite complémentaire, puis la CSG et la CRDS si l\'allocation dépasse {eur(61)} par jour.</li>\n  </ol>')
    body += section("Pendant combien de temps ?",
        table("Durée maximale en métropole", ["Âge à la fin du contrat", "Cas général", "Rupture conventionnelle"], [["Moins de 55 ans", "18 mois (548 jours)", "15 mois (456 jours)"], ["55 ou 56 ans", "22,5 mois (685 jours)", "20,5 mois (624 jours)"], ["57 ans ou plus", "27 mois (822 jours)", "20,5 mois (624 jours)"]]),
        "La durée réelle dépend du temps travaillé : comptez les trois quarts de la période, avec 6 mois au minimum. Les durées plus courtes après une rupture conventionnelle individuelle valent pour les contrats terminés depuis le 1er septembre 2026.",
        "Il faut avoir travaillé au moins 130 jours ou 910 heures sur les 24 derniers mois, ou sur 36 mois à partir de 55 ans.")
    body += section("Quand arrive le premier versement ?",
        "Trois délais s'ajoutent après votre inscription à France Travail : 7 jours d'attente, un délai lié à vos congés payés non pris (30 jours au plus), et un délai si votre indemnité de départ dépasse le minimum légal (150 jours au plus).",
        f"À partir d'environ {eur(degr)} brut par mois, l'allocation baisse de 30 % après 6 mois, sans descendre sous {eur(B.ARE_DEGR, True)} par jour. Les personnes de 55 ans ou plus ne sont pas concernées.")
    body += section("Vous voulez créer votre activité ?",
        'Vous pouvez garder votre allocation chaque mois ou en toucher une partie en capital. <a href="../are-ou-arce/">Comparer ARE et ARCE avec votre allocation</a>.')
    faq = [(f"Quel chômage pour un salaire de {eur(2300)} brut ?", f"{eur(a[2300]['net'])} net par mois avant impôt, soit {eur(a[2300]['brut_jour'], True)} brut par jour."),
           (f"Quel chômage pour un salaire de {eur(3000)} brut ?", f"{eur(a[3000]['net'])} net par mois avant impôt, soit {eur(a[3000]['brut_jour'], True)} brut par jour."),
           ("Combien touche-t-on au chômage après un SMIC ?", f"Environ {eur(a[SMIC_M]['net'])} net par mois pour un temps plein."),
           ("L'allocation chômage est-elle imposable ?", "Oui. Elle est soumise au prélèvement à la source et à déclarer avec vos revenus."),
           ("Une rupture conventionnelle donne-t-elle droit au chômage ?", "Oui, avec le même montant. Depuis le 1er septembre 2026, la durée maximale est en revanche limitée à 15 mois avant 55 ans.")]
    script = """function render(){
  var s=val('sal'),r=s?allocation(s,val('primes')):{sjr:0,jour:0,netJour:0,brut:0,net:0,retraite:0,csg:0},age=val('age')||30,m=Math.min(val('mois'),age<55?24:36),rc=$('motif').value==='rc';
  var ok=m*52/12*5>=130||m>=6,d=ok&&s?dureeChomage(m,age,rc):0;
  put({net:eur.format(r.net),netS:eur2.format(r.netJour)+' net par jour',dur:d?(d/365*12).toLocaleString('fr-FR',{maximumFractionDigits:1})+' mois':'–',durS:d?d+' jours, soit '+eur.format(r.netJour*d)+' net au total':'conditions non remplies',
    rS:eur2.format(r.sjr),rJ:eur2.format(r.jour),rB:eur2.format(r.brut),rR:'− '+eur2.format(r.retraite),rC:'− '+eur2.format(r.csg),rN:eur2.format(r.net)});
  $('verdict').textContent=!ok?'Il faut environ 6 mois de travail (130 jours ou 910 heures) pour ouvrir des droits.':r.jour>ARE.degr&&age<55?'Attention : au-dessus de '+eur2.format(ARE.degr)+' par jour, l\\'allocation baisse de 30 % après 6 mois. Le total affiché ne tient pas compte de cette baisse.':'Votre allocation représente '+pc.format(r.net/salairePrive(s,false).net)+' de votre ancien salaire net.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("allocation-chomage", "Allocation chômage 2027 : simulateur et montant net",
         f"Estimez votre allocation chômage (ARE) selon votre salaire brut : {eur(2500)} brut = {eur(a[2500]['net'])} net par mois. Montant, durée et rupture conventionnelle.",
         "Allocation chômage : combien allez-vous toucher ?",
         "Entrez votre salaire brut et la durée de votre emploi. Le simulateur donne l'allocation nette par mois et la durée maximale de vos droits.",
         body, faq, '<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F38881" target="_blank" rel="noopener">Service-Public</a>, <a href="https://www.unedic.org/" target="_blank" rel="noopener">Unédic</a>, <a href="https://www.francetravail.fr/" target="_blank" rel="noopener">France Travail</a>',
         "Et si vous profitiez de cette période pour vous lancer ?", ("paie.js",), script)


def table_arce():
    """Remplit le tableau des montants d'ARCE dans la page ARE ou ARCE (écrite à la main)."""
    import pathlib, re
    p = pathlib.Path(__file__).resolve().parent.parent / "are-ou-arce" / "index.html"
    a = lambda s, j: B.are(s)["brut_jour"] * j * 0.6 * 0.97
    bloc = section("Montant de l'ARCE selon votre ancien salaire",
        table("Capital brut si vous créez dès le début de vos droits, avant 55 ans, après deux ans de travail à temps plein", ["Salaire brut", "Allocation par jour", "Après un licenciement", "Après une rupture conv."],
              [[eur(s) + (" (SMIC)" if s == SMIC_M else ""), eur(B.are(s)["brut_jour"], True), eur(a(s, 548)), eur(a(s, 456))] for s in (SMIC_M, 2000, 2300, 2500, 3000, 3500, 4000)]),
        "La moitié est versée à la création, l'autre six mois plus tard. L'écart entre les deux colonnes vient de la durée des droits : 548 jours au plus après un licenciement ou une fin de CDD, 456 après une rupture conventionnelle individuelle dont le contrat s'est terminé depuis le 1er septembre 2026.",
        'Vous ne connaissez pas votre allocation ? <a href="../allocation-chomage/">Estimez-la à partir de votre salaire</a>.')
    bloc += section("Ce qui change en 2027, et ce qui ne change pas",
        table("", ["Règle", "Au 1er janvier 2027"], [["Taux de l'ARCE", "60 % des droits restants, moins 3 %"], ["Plafond du maintien de l'ARE", "60 % des droits restants"], ["Allocation chômage", f"Partie fixe de {eur(B.ARE_FIXE, True)}, minimum de {eur(B.ARE_MIN, True)} par jour"],
              ["ACRE", "25 % de cotisations en moins pendant 12 mois"], ["Rupture conventionnelle", "15 mois de droits au plus avant 55 ans"], ["Plafonds et cotisations de la micro-entreprise", "Inchangés"]]).replace('class="answer-table"', 'class="answer-table gauche"'),
        '<a href="../micro-entrepreneur-2027/">Tout ce qui change pour les micro-entrepreneurs en 2027</a>.')
    h = p.read_text(encoding="utf-8")
    p.write_text(re.sub(r"<!--gen:arce-->.*?<!--/gen:arce-->", lambda m: "<!--gen:arce-->" + bloc + "<!--/gen:arce-->", h, flags=re.S), encoding="utf-8")


def main():
    table_arce()
    hub_annuel()
    for a in ANNUELS:
        page_annuelle(a)
    for h in SMIC_HEURES:
        page_smic(h)
    for f in (primes, interim, cdd, activite, chomage):
        f()
    slugs = ["brut-annuel/"] + [f"brut-annuel/{a}-euros/" for a in ANNUELS] + [f"smic-net/{h}-heures/" for h in SMIC_HEURES]
    slugs += ["prime-brut-net/", "salaire-interim-net/", "prime-precarite-cdd/", "prime-activite/", "allocation-chomage/"]
    sitemap(slugs)
    print(len(slugs), "pages salariés générées")


if __name__ == "__main__":
    main()
