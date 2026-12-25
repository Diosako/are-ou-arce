"""Génère les pages « X € brut en net », le tableau /brut-net/ et la page /smic-net/.

Calcul ligne par ligne avec les taux légaux 2027 (tools/bareme.py), hors mutuelle et prévoyance.  À relancer avant tools/seo.py.
"""
import json
import os

import bareme as B

BASE = "https://combien-net.fr/"
ROOT = os.path.join(os.path.dirname(__file__), "..")
LASTMOD = B.MAJ
HEURES = B.H35
SMIC_H, SMIC_M = B.SMIC_H, B.SMIC_M
SMIC_NET = B.prive(SMIC_M)["net"]
SMIC_HIST = [("1er janvier 2026", 12.02, 1823.03), ("1er juin 2026", 12.31, 1867.02), ("1er décembre 2026", 12.51, SMIC_M)]
MONTANTS = list(range(1500, 5001, 100)) + [5500, 6000, 7000, 8000, 10000]
PAS = [0.03, 0.075, 0.12]  # exemples de taux de prélèvement à la source


def eur(v, dec=False):
    t = f"{v:,.2f}" if dec else f"{round(v):,}"
    return t.replace(",", "\u202f").replace(".", ",") + "\u00a0€"


def num(v, d=1):
    t = f"{v:.{d}f}"
    return (t.rstrip("0").rstrip(".") if "." in t else t).replace(".", ",")


def pct(x):
    return num(x * 100) + " %"


HEAD = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&family=Spline+Sans+Mono:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/style.css">
</head>
<body>
<div class="wrap">
"""

FOOT = """
<div class="cta">
  <h2>Et si vous passiez freelance ?</h2>
  <p>Le Kit 5 Premiers Clients rassemble les messages de prospection et le tableau de suivi pour décrocher vos premières missions en freelance.</p>
  <a class="btn" href="https://bouzidi837.gumroad.com/l/kit-premiers-clients" target="_blank" rel="noopener">Voir le kit</a>
</div>

<footer>
  <span>Sources : <a href="https://www.service-public.fr/particuliers/vosdroits/F2300" target="_blank" rel="noopener">Service-Public (SMIC)</a>, <a href="https://www.urssaf.fr/" target="_blank" rel="noopener">Urssaf</a>. Taux légaux 2027.</span>
  <span>Calcul hors mutuelle, prévoyance et cas particuliers (Alsace-Moselle, apprentis, contractuels). Seule votre fiche de paie fait foi.</span>
</footer>
</div>
</body>
</html>
"""


def faq_block(faq):
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}, ensure_ascii=False)
    html = "\n".join(f"  <details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
    return f'<section class="faq">\n  <h2>Questions fréquentes</h2>\n{html}\n</section>\n<script type="application/ld+json">{ld}</script>'


def palier(b, r):
    """Texte propre à chaque niveau de salaire."""
    ratio = b / SMIC_M
    if b < SMIC_M:
        h = b / SMIC_H * 12 / 52
        return (f"{eur(b)} brut, c'est moins que le SMIC à temps plein ({eur(SMIC_M, True)}). Ce salaire correspond donc à un temps partiel : "
                f"payé au SMIC, il représente environ {num(h)} heures par semaine. Selon votre foyer, la prime d'activité de la CAF peut s'ajouter au net.")
    if b < 2400:
        return (f"{eur(b)} brut représente {num(ratio, 2)} fois le SMIC, soit {eur(r['net'] - SMIC_NET)} net de plus qu'un temps plein au SMIC. "
                f"À ce niveau, vérifiez vos droits à la prime d'activité : elle dépend de la composition et des revenus de votre foyer.")
    if b <= B.PMSS:
        return (f"{eur(b)} brut représente {num(ratio, 2)} fois le SMIC. Tout le salaire reste sous le plafond de la Sécurité sociale "
                f"({eur(B.PMSS)} par mois en 2027) : chaque tranche de 100 € brut en plus rapporte donc {eur(B.prive(b)['net'] / b * 100, True)} net.")
    sup = b - B.PMSS
    return (f"{eur(b)} brut dépasse le plafond de la Sécurité sociale ({eur(B.PMSS)} par mois en 2027) de {eur(sup)}. Sur cette partie, vous ne payez plus la retraite "
            f"plafonnée (6,90 %) mais une retraite complémentaire plus élevée (8,64 % au lieu de 3,15 %), et une petite cotisation d'équilibre de 0,14 % s'applique à tout le salaire.")


def page(b):
    nc, ca, fp = B.prive(b), B.prive(b, True), B.titulaire(b)
    n = nc["net"]
    title = f"{eur(b)} brut en net : combien par mois en 2027 ?"
    desc = (f"{eur(b)} brut par mois donnent {eur(n)} net avant impôt dans le privé et {eur(fp['net'])} pour un fonctionnaire (2027). "
            f"Cotisations, net annuel, horaire et après impôt.")
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}brut-net/{b}-euros/", rel="../../")
    ca_freelance = n / 0.77
    rows_pas = "\n".join(
        f'    <div class="row"><span>Taux de prélèvement à {num(p * 100)} %</span><span>{eur(n - nc["imposable"] * p)}</span></div>'
        for p in PAS)
    i = MONTANTS.index(b)
    voisins = MONTANTS[max(0, i - 4):i] + MONTANTS[i + 1:i + 5]
    rows_voisins = "\n".join(
        f'    <div class="row"><a href="../{m}-euros/">{eur(m)} brut</a><span>{eur(B.prive(m)["net"])} net</span></div>' for m in voisins)
    faq = [
        (f"Combien font {eur(b)} brut en net par mois ?",
         f"{eur(n)} net avant impôt pour un salarié du privé après cotisations légales, hors mutuelle et prévoyance, et {eur(fp['net'])} pour un fonctionnaire titulaire avec 20 % de primes."),
        (f"Combien font {eur(b)} brut par mois en net par an ?",
         f"Sur 12 mois, {eur(b * 12)} brut donnent environ {eur(n * 12)} net avant prélèvement à la source dans le privé."),
        (f"Quel taux horaire net pour {eur(b)} brut par mois ?",
         f"Sur une base de 35 heures par semaine (151,67 heures par mois), {eur(b)} brut correspondent à {eur(b / HEURES, True)} brut de l'heure, soit {eur(n / HEURES, True)} net."),
    ]
    h += f"""
<header>
  <h1>{eur(b)} brut en net : combien par mois ?</h1>
  <p class="lead">Pour {eur(b)} brut par mois en 2027, un salarié du privé touche <strong>{eur(n)} net</strong> avant impôt. Un fonctionnaire titulaire touche environ {eur(fp['net'])}.</p>
</header>

<section>
  <h2>Le détail des cotisations</h2>
  <div class="rows">
    <div class="row"><span>Salaire brut</span><span>{eur(b, True)}</span></div>
    <div class="row"><span>Retraite de base</span><span>− {eur(nc["retraite"], True)}</span></div>
    <div class="row"><span>Retraite complémentaire Agirc-Arrco</span><span>− {eur(nc["compl"], True)}</span></div>
    <div class="row"><span>CSG et CRDS</span><span>− {eur(nc["csg"], True)}</span></div>
    <div class="row total"><span>Net avant impôt</span><span>{eur(n, True)}</span></div>
  </div>
  <p>Les cotisations légales prennent {pct(nc["total"] / b)} du brut. Votre part de mutuelle et de prévoyance, fixée par l'entreprise, se retire en plus : elle figure sur votre fiche de paie.</p>
  <p>{palier(b, nc)}</p>
</section>

<section>
  <h2>Cadre, non-cadre, fonctionnaire</h2>
  <div class="rows">
    <div class="row"><span>Non-cadre du privé</span><span>{eur(n)}</span></div>
    <div class="row"><span>Cadre du privé</span><span>{eur(ca["net"])}</span></div>
    <div class="row"><span>Fonctionnaire titulaire (20 % de primes)</span><span>{eur(fp["net"])}</span></div>
  </div>
  <p>À brut égal, un cadre et un non-cadre paient presque les mêmes cotisations légales : la seule ligne en plus est l'Apec ({eur(ca["apec"], True)} ici). L'écart que l'on voit parfois sur les fiches de paie vient surtout du contrat de prévoyance et de la mutuelle.</p>
  <p><a href="../../salaire-brut-net/">Refaire le calcul avec votre mutuelle et votre taux d'impôt dans le simulateur</a>.</p>
</section>

<section>
  <h2>Par an, par heure et après impôt</h2>
  <div class="rows">
    <div class="row"><span>Brut annuel (12 mois)</span><span>{eur(b * 12)}</span></div>
    <div class="row"><span>Net annuel avant impôt</span><span>{eur(n * 12)}</span></div>
    <div class="row"><span>Brut horaire (35 h)</span><span>{eur(b / HEURES, True)}</span></div>
    <div class="row"><span>Net horaire</span><span>{eur(n / HEURES, True)}</span></div>
    <div class="row"><span>Net imposable par mois</span><span>{eur(nc["imposable"])}</span></div>
  </div>
  <p>Le prélèvement à la source se calcule sur le net imposable, un peu plus élevé que le net payé. Son taux dépend des revenus de votre foyer. Ce que vous recevez, selon ce taux :</p>
  <div class="rows">
{rows_pas}
  </div>
  <p><a href="../../impot-2027/">Estimer votre impôt 2027</a> à partir de votre revenu et de votre foyer.</p>
</section>

<section>
  <h2>Le même revenu en freelance</h2>
  <p>Pour garder {eur(n)} par mois en micro-entreprise de services, après cotisations Urssaf, formation et versement libératoire, il faut encaisser environ <strong>{eur(ca_freelance)} de chiffre d'affaires par mois</strong>. Sur 180 jours facturés par an, cela demande un tarif journalier d'environ {eur(ca_freelance * 12 / 180)}, sans compter les congés payés ni la mutuelle, que vous financez seul.{" Attention, ce chiffre d'affaires annuel dépasse le plafond de la micro-entreprise de services (" + eur(83600) + ")." if ca_freelance * 12 > 83600 else ""}</p>
  <p><a href="../../tarif-journalier-freelance/">Calculer votre tarif journalier</a> ou <a href="../../revenu-net-micro-entrepreneur/">simuler votre revenu net en micro-entreprise</a>.</p>
</section>

<section>
  <h2>Autres salaires bruts</h2>
  <div class="rows">
{rows_voisins}
  </div>
  <p><a href="../">Voir le tableau complet de {eur(MONTANTS[0])} à {eur(MONTANTS[-1])} brut</a> ou <a href="../../smic-net/">le SMIC net 2027</a>.</p>
</section>

{faq_block(faq)}
"""
    return h + FOOT


def hub():
    title = f"Salaire brut en net : tableau 2027 de {eur(MONTANTS[0])} à {eur(MONTANTS[-1])}"
    desc = f"Tableau 2027 du salaire net selon le brut mensuel, de {eur(MONTANTS[0])} à {eur(MONTANTS[-1])} : privé et fonction publique, net annuel et net horaire, avant impôt."
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}brut-net/", rel="../")
    rows = "\n".join(
        f'      <tr><td><a href="{m}-euros/">{eur(m)}</a></td><td>{eur(B.prive(m)["net"])}</td><td>{eur(B.titulaire(m)["net"])}</td><td>{eur(B.prive(m)["net"] * 12)}</td><td>{eur(B.prive(m)["net"] / HEURES, True)}</td></tr>'
        for m in MONTANTS)
    h += f"""
<header>
  <h1>Salaire brut en net : le tableau 2027</h1>
  <p class="lead">Le salaire net mensuel avant impôt pour chaque brut de {eur(MONTANTS[0])} à {eur(MONTANTS[-1])}. Cliquez sur un montant pour voir le détail des cotisations et le net après prélèvement à la source.</p>
</header>

<section>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Net avant impôt selon le brut, cotisations légales 2027, hors mutuelle et prévoyance</caption>
    <thead><tr><th>Brut mensuel</th><th>Net privé</th><th>Net fonctionnaire</th><th>Net annuel (privé)</th><th>Net horaire (35 h)</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
  <p>Fonctionnaire : titulaire dont les primes représentent 20 % du brut. Pour ajouter votre mutuelle, votre taux d'impôt ou un 13e mois, utilisez le <a href="../salaire-brut-net/">simulateur brut en net</a>. Vous connaissez le net voulu ? <a href="../net-en-brut/">Convertir un net en brut</a>.</p>
</section>

<section>
  <h2>Pourquoi pas 22 % ou 25 % ?</h2>
  <p>Beaucoup de tableaux retirent 22 % du brut pour un non-cadre et 25 % pour un cadre. Ces moyennes mélangent les cotisations légales avec la mutuelle et la prévoyance, qui changent d'une entreprise à l'autre. Ici, chaque cotisation est calculée au taux légal : elles prennent {pct(B.prive(2500)["total"] / 2500)} de {eur(2500)} brut et {pct(B.prive(5000)["total"] / 5000)} de {eur(5000)} brut. Il reste à retirer la part de mutuelle indiquée sur votre fiche de paie.</p>
</section>
"""
    return h + FOOT


def smic():
    def net_h(heures):
        """Net mensuel au SMIC pour une durée hebdomadaire donnée (heures sup. à 25 % au-delà de 35 h)."""
        if heures <= 35:
            brut = SMIC_H * heures * 52 / 12
            return brut, B.prive(brut)["net"]
        hs = (heures - 35) * 52 / 12
        bh, nh = B.heures_sup(SMIC_H, hs)
        return SMIC_M + bh, SMIC_NET + nh
    b39, n39 = net_h(39)
    title = "SMIC net 2027 : montant au 1er janvier, horaire et mensuel"
    desc = (f"SMIC au 1er janvier 2027 : {eur(SMIC_H, True)} brut de l'heure, {eur(SMIC_M, True)} brut et {eur(SMIC_NET, True)} net par mois pour 35 h. "
            f"Net à temps partiel et à 39 h.")
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}smic-net/", rel="../")
    hist = "\n".join(
        f'      <tr><td>{d}</td><td>{eur(hh, True)}</td><td>{eur(m, True)}</td></tr>' for d, hh, m in SMIC_HIST)
    durees = "\n".join(
        f'      <tr><td>{hh} h</td><td>{eur(net_h(hh)[0], True)}</td><td>{eur(net_h(hh)[1])}</td></tr>' for hh in (15, 20, 24, 25, 28, 30, 32, 35, 39))
    faq = [
        ("Quel est le montant du SMIC net au 1er janvier 2027 ?",
         f"{eur(SMIC_NET, True)} net par mois pour 35 heures par semaine, soit {eur(SMIC_M, True)} brut et {eur(SMIC_H, True)} brut de l'heure. C'est le montant en vigueur depuis le 1er décembre 2026."),
        ("Le SMIC augmente-t-il au 1er janvier 2027 ?",
         "Non. Il a été relevé le 1er décembre 2026 et le gouvernement a confirmé le 17 décembre qu'il restait à 12,51 € brut de l'heure en janvier. Seul le SMIC de Mayotte augmente à cette date."),
        ("Quel est le SMIC net pour 39 heures par semaine ?",
         f"Environ {eur(n39)} net par mois, pour {eur(b39)} brut, avec 4 heures supplémentaires par semaine majorées de 25 %. Les heures supplémentaires supportent moins de cotisations que les heures normales."),
        ("Quel est le SMIC net pour 24 heures par semaine ?",
         f"{eur(net_h(24)[1])} net par mois, pour {eur(net_h(24)[0], True)} brut."),
    ]
    h += f"""
<header>
  <h1>SMIC net 2027 : combien par mois ?</h1>
  <p class="lead">Au 1er janvier 2027, le SMIC est de <strong>{eur(SMIC_H, True)} brut de l'heure</strong>, soit {eur(SMIC_M, True)} brut par mois pour 35 heures et <strong>{eur(SMIC_NET, True)} net</strong> avant impôt. Il n'a pas changé depuis le 1er décembre 2026.</p>
</header>

<section>
  <h2>Le SMIC en un coup d'œil</h2>
  <div class="rows">
    <div class="row"><span>Brut horaire</span><span>{eur(SMIC_H, True)}</span></div>
    <div class="row"><span>Net horaire</span><span>{eur(SMIC_NET / HEURES, True)}</span></div>
    <div class="row"><span>Brut mensuel (35 h)</span><span>{eur(SMIC_M, True)}</span></div>
    <div class="row"><span>Brut annuel</span><span>{eur(SMIC_M * 12)}</span></div>
    <div class="row"><span>Net annuel</span><span>{eur(SMIC_NET * 12)}</span></div>
    <div class="row total"><span>Net mensuel (35 h)</span><span>{eur(SMIC_NET, True)}</span></div>
  </div>
  <p>Le net affiché ne tient pas compte de votre part de mutuelle. À ce niveau de salaire, la prime d'activité de la CAF peut s'ajouter au net selon la composition de votre foyer.</p>
</section>

<section>
  <h2>SMIC net à temps partiel et à 39 heures</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Montants mensuels selon la durée de travail hebdomadaire</caption>
    <thead><tr><th>Par semaine</th><th>Brut mensuel</th><th>Net mensuel</th></tr></thead>
    <tbody>
{durees}
    </tbody>
  </table>
  </div>
  <p>À 39 heures, les 4 heures en plus sont majorées de 25 % et ne supportent que la CSG et la CRDS. <a href="../heures-supplementaires-net/">Calculer le net de vos heures supplémentaires</a>.</p>
</section>

<section>
  <h2>Les dernières revalorisations</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <thead><tr><th>Depuis le</th><th>Brut horaire</th><th>Brut mensuel (35 h)</th></tr></thead>
    <tbody>
{hist}
    </tbody>
  </table>
  </div>
</section>

<section>
  <h2>Au-dessus du SMIC</h2>
  <div class="rows">
    <div class="row"><a href="../brut-net/2000-euros/">{eur(2000)} brut en net</a><span>{eur(B.prive(2000)["net"])} net</span></div>
    <div class="row"><a href="../brut-net/2500-euros/">{eur(2500)} brut en net</a><span>{eur(B.prive(2500)["net"])} net</span></div>
    <div class="row"><a href="../brut-net/3000-euros/">{eur(3000)} brut en net</a><span>{eur(B.prive(3000)["net"])} net</span></div>
  </div>
  <p><a href="../brut-net/">Tout le tableau brut en net</a>, <a href="../taux-horaire-brut-net/">le net par taux horaire</a> ou <a href="../salaire-brut-net/">le simulateur</a>.</p>
</section>

{faq_block(faq)}
"""
    return h + FOOT


def write(rel, html):
    d = os.path.join(ROOT, rel)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def main():
    urls = ["smic-net/", "brut-net/"]
    write("smic-net", smic())
    write("brut-net", hub())
    for b in MONTANTS:
        write(os.path.join("brut-net", f"{b}-euros"), page(b))
        urls.append(f"brut-net/{b}-euros/")
    smp = os.path.join(ROOT, "sitemap.xml")
    lines = [l for l in open(smp, encoding="utf-8").read().splitlines()
             if "<url>" in l and f"{BASE}brut-net/" not in l and f"{BASE}smic-net/" not in l]
    lines += [f"  <url><loc>{BASE}{u}</loc><lastmod>{LASTMOD}</lastmod></url>" for u in urls]
    with open(smp, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(lines) + "\n</urlset>\n")
    print(len(urls), "pages brut/net et SMIC générées")


if __name__ == "__main__":
    main()
