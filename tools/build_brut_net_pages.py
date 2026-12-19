"""Génère les pages « X € brut en net », le tableau /brut-net/ et la page /smic-net/.

Taux moyens identiques au simulateur salaire-brut-net : 22 % de cotisations pour un non-cadre,
25 % pour un cadre, 16 % dans la fonction publique.  À relancer avant tools/seo.py.
"""
import json
import os

BASE = "https://combien-net.fr/"
ROOT = os.path.join(os.path.dirname(__file__), "..")
LASTMOD = "2026-12-19"

STATUTS = [("nc", "Non-cadre du privé", 0.22), ("ca", "Cadre du privé", 0.25), ("fp", "Fonction publique", 0.16)]
HEURES = 151.67  # 35 h par semaine
# SMIC au 1er décembre 2026 (décret du 25 novembre 2026)
SMIC_H = 12.51
SMIC_M = round(SMIC_H * HEURES, 2)  # 1 897,35 €
SMIC_NET = 1502  # net indicatif communiqué pour le 1er décembre 2026
SMIC_HIST = [("1er janvier 2026", 12.02, 1823.03), ("1er juin 2026", 12.31, 1867.02), ("1er décembre 2026", 12.51, SMIC_M)]
MONTANTS = list(range(1500, 5001, 100))
PAS = [0.03, 0.075, 0.12]  # exemples de taux de prélèvement à la source


def eur(v, dec=False):
    if dec:
        return f"{v:,.2f}".replace(",", " ").replace(".", ",") + " €"
    return f"{round(v):,}".replace(",", " ") + " €"


def num(v):
    return f"{v:.1f}".replace(".", ",").replace(",0", "")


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
  <span>Sources : <a href="https://www.service-public.fr/particuliers/vosdroits/F2300" target="_blank" rel="noopener">Service-Public (SMIC)</a>, <a href="https://www.urssaf.fr/" target="_blank" rel="noopener">Urssaf</a>. Taux de cotisations moyens 2026.</span>
  <span>Estimation indicative : le montant exact dépend de votre convention collective, de votre mutuelle et de votre prévoyance. Seule votre fiche de paie fait foi.</span>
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


def palier(b):
    ratio = b / SMIC_M
    if b < 2000:
        return (f"Avec {eur(b)} brut, vous êtes à {num(ratio)} fois le SMIC. À ce niveau, vérifiez vos droits à la "
                f"prime d'activité versée par la CAF : selon la composition de votre foyer, elle peut s'ajouter à votre salaire net.")
    if b < 2700:
        return (f"{eur(b)} brut, c'est {num(ratio)} fois le SMIC, proche du salaire médian en France. "
                f"Pour un non-cadre, le net reste sous la barre des 2 100 € par mois avant impôt.")
    if b < 3600:
        return (f"Avec {eur(b)} brut ({num(ratio)} fois le SMIC), vous faites partie des salaires supérieurs à la médiane. "
                f"À ce niveau, l'écart entre cadre et non-cadre dépasse {eur(b * 0.03)} par mois : il vient surtout de la retraite complémentaire et de la prévoyance.")
    return (f"{eur(b)} brut représente {num(ratio)} fois le SMIC. Le taux de prélèvement à la source devient le premier poste "
            f"qui sépare votre net avant impôt de ce que vous recevez vraiment : un taux de 12 % retire {eur(b * 0.78 * 0.12)} par mois à un non-cadre.")


def page(b):
    n = {k: b * (1 - t) for k, _, t in STATUTS}
    nc, ca, fp = n["nc"], n["ca"], n["fp"]
    title = f"{eur(b)} brut en net : combien par mois en 2026 ?"
    desc = (f"{eur(b)} brut par mois donnent environ {eur(nc)} net pour un non-cadre, {eur(ca)} pour un cadre "
            f"et {eur(fp)} dans la fonction publique (2026). Annuel, horaire et après impôt.")
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}brut-net/{b}-euros/", rel="../../")
    ca_freelance = nc / 0.77
    rows_statut = "\n".join(
        f'    <div class="row"><span>{lib} ({round(t * 100)} % de cotisations)</span><span>{eur(b * (1 - t))}</span></div>'
        for _, lib, t in STATUTS)
    rows_pas = "\n".join(
        f'    <div class="row"><span>Taux de prélèvement à {num(p * 100)} %</span><span>{eur(nc * (1 - p))}</span></div>'
        for p in PAS)
    voisins = [m for m in MONTANTS if m != b and abs(m - b) <= 500]
    rows_voisins = "\n".join(
        f'    <div class="row"><a href="../{m}-euros/">{eur(m)} brut</a><span>{eur(m * 0.78)} net non-cadre</span></div>'
        for m in voisins)
    faq = [
        (f"Combien font {eur(b)} brut en net par mois ?",
         f"Environ {eur(nc)} net avant impôt pour un salarié non-cadre du privé, {eur(ca)} pour un cadre et {eur(fp)} pour un fonctionnaire."),
        (f"Combien font {eur(b)} brut par mois en net par an ?",
         f"Sur 12 mois, {eur(b * 12)} brut donnent environ {eur(nc * 12)} net pour un non-cadre et {eur(ca * 12)} pour un cadre, avant prélèvement à la source."),
        (f"Quel taux horaire net pour {eur(b)} brut par mois ?",
         f"Sur une base de 35 heures par semaine ({num(HEURES)} heures par mois), {eur(b)} brut correspondent à {eur(b / HEURES, True)} brut de l'heure, "
         f"soit environ {eur(nc / HEURES, True)} net pour un non-cadre."),
    ]
    h += f"""
<header>
  <h1>{eur(b)} brut en net : combien par mois ?</h1>
  <p class="lead">Pour {eur(b)} brut par mois, un salarié non-cadre du privé touche environ <strong>{eur(nc)} net</strong> avant impôt. Un cadre touche environ {eur(ca)}, un fonctionnaire environ {eur(fp)}.</p>
</header>

<section>
  <h2>Le net selon votre statut</h2>
  <div class="rows">
{rows_statut}
  </div>
  <p>{palier(b)}</p>
  <p><a href="../../salaire-brut-net/">Refaire le calcul avec votre taux de prélèvement dans le simulateur</a>.</p>
</section>

<section>
  <h2>Par an, par heure et après impôt</h2>
  <div class="rows">
    <div class="row"><span>Brut annuel (12 mois)</span><span>{eur(b * 12)}</span></div>
    <div class="row"><span>Net annuel non-cadre</span><span>{eur(nc * 12)}</span></div>
    <div class="row"><span>Brut horaire (35 h)</span><span>{eur(b / HEURES, True)}</span></div>
    <div class="row"><span>Net horaire non-cadre</span><span>{eur(nc / HEURES, True)}</span></div>
  </div>
  <p>Le prélèvement à la source est ensuite retiré du net. Son taux dépend des revenus de votre foyer. Pour un non-cadre à {eur(b)} brut :</p>
  <div class="rows">
{rows_pas}
  </div>
</section>

<section>
  <h2>Le même revenu en freelance</h2>
  <p>Pour garder {eur(nc)} par mois en micro-entreprise de services, après cotisations Urssaf, formation et versement libératoire, il faut encaisser environ <strong>{eur(ca_freelance)} de chiffre d'affaires par mois</strong>. Sur 180 jours facturés par an, cela demande un tarif journalier d'environ {eur(ca_freelance * 12 / 180)}, sans compter les congés payés ni la mutuelle, que vous financez seul.</p>
  <p><a href="../../tarif-journalier-freelance/">Calculer votre tarif journalier</a> ou <a href="../../revenu-net-micro-entrepreneur/">simuler votre revenu net en micro-entreprise</a>.</p>
</section>

<section>
  <h2>Autres salaires bruts</h2>
  <div class="rows">
{rows_voisins}
  </div>
  <p><a href="../">Voir le tableau complet de 1 500 € à 5 000 € brut</a> ou <a href="../../smic-net/">le SMIC net 2026</a>.</p>
</section>

{faq_block(faq)}
"""
    return h + FOOT


def hub():
    title = "Salaire brut en net : tableau 2026 de 1 500 € à 5 000 €"
    desc = "Tableau 2026 du salaire net selon le brut mensuel, de 1 500 € à 5 000 € : non-cadre, cadre et fonction publique, avant impôt."
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}brut-net/", rel="../")
    rows = "\n".join(
        f'      <tr><td><a href="{m}-euros/">{eur(m)}</a></td><td>{eur(m * 0.78)}</td><td>{eur(m * 0.75)}</td><td>{eur(m * 0.84)}</td></tr>'
        for m in MONTANTS)
    h += f"""
<header>
  <h1>Salaire brut en net : le tableau 2026</h1>
  <p class="lead">Le salaire net mensuel avant impôt pour chaque brut de 1 500 € à 5 000 €. Cliquez sur un montant pour le détail : annuel, horaire, après prélèvement à la source.</p>
</header>

<section>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Net mensuel avant impôt selon le brut (taux moyens 2026)</caption>
    <thead><tr><th>Brut mensuel</th><th>Non-cadre</th><th>Cadre</th><th>Fonction publique</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
  <p>Taux de cotisations salariales moyens : 22 % pour un non-cadre, 25 % pour un cadre, 16 % dans la fonction publique. Pour un montant précis, utilisez le <a href="../salaire-brut-net/">simulateur brut en net</a>.</p>
</section>
"""
    return h + FOOT


def smic():
    net_h = SMIC_NET / HEURES
    brut39 = SMIC_M + 17.33 * SMIC_H * 1.25
    title = "SMIC net 2026 : montant au 1er décembre (horaire, mensuel)"
    desc = (f"SMIC au 1er décembre 2026 : {eur(SMIC_H, True)} brut de l'heure, {eur(SMIC_M, True)} brut par mois pour 35 h, "
            f"soit environ {eur(SMIC_NET)} net. Historique 2026 et SMIC 39 h.")
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}smic-net/", rel="../")
    hist = "\n".join(
        f'      <tr><td>{d}</td><td>{eur(hh, True)}</td><td>{eur(m, True)}</td></tr>' for d, hh, m in SMIC_HIST)
    faq = [
        ("Quel est le montant du SMIC net en décembre 2026 ?",
         f"Depuis le 1er décembre 2026, le SMIC vaut {eur(SMIC_H, True)} brut de l'heure, soit {eur(SMIC_M, True)} brut par mois pour 35 heures par semaine et environ {eur(SMIC_NET)} net avant prélèvement à la source."),
        ("Combien de fois le SMIC a-t-il augmenté en 2026 ?",
         "Trois montants se sont succédé en 2026 : 12,02 € brut de l'heure au 1er janvier, 12,31 € au 1er juin, puis 12,51 € au 1er décembre."),
        ("Quel est le SMIC pour 39 heures par semaine ?",
         f"Avec 4 heures supplémentaires par semaine majorées de 25 %, le SMIC atteint environ {eur(brut39)} brut par mois, hors exonération de cotisations sur les heures supplémentaires."),
    ]
    h += f"""
<header>
  <h1>SMIC net 2026 : combien au 1er décembre ?</h1>
  <p class="lead">Depuis le 1er décembre 2026, le SMIC est de <strong>{eur(SMIC_H, True)} brut de l'heure</strong>, soit {eur(SMIC_M, True)} brut par mois pour 35 heures et environ <strong>{eur(SMIC_NET)} net</strong> avant impôt.</p>
</header>

<section>
  <h2>Le SMIC en un coup d'œil</h2>
  <div class="rows">
    <div class="row"><span>Brut horaire</span><span>{eur(SMIC_H, True)}</span></div>
    <div class="row"><span>Net horaire (environ)</span><span>{eur(net_h, True)}</span></div>
    <div class="row"><span>Brut mensuel (35 h)</span><span>{eur(SMIC_M, True)}</span></div>
    <div class="row"><span>Brut annuel</span><span>{eur(SMIC_M * 12)}</span></div>
    <div class="row"><span>Brut mensuel (39 h, heures sup. à 25 %)</span><span>{eur(brut39)}</span></div>
    <div class="row total"><span>Net mensuel (35 h, environ)</span><span>{eur(SMIC_NET)}</span></div>
  </div>
  <p>Au niveau du SMIC, les cotisations salariales prennent environ 21 % du brut. Le net exact dépend de votre mutuelle et de votre convention collective. À ce niveau de salaire, la prime d'activité de la CAF peut s'ajouter au net selon la composition de votre foyer.</p>
</section>

<section>
  <h2>Les revalorisations de 2026</h2>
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
    <div class="row"><a href="../brut-net/2000-euros/">2 000 € brut en net</a><span>{eur(2000 * 0.78)} net non-cadre</span></div>
    <div class="row"><a href="../brut-net/2500-euros/">2 500 € brut en net</a><span>{eur(2500 * 0.78)} net non-cadre</span></div>
    <div class="row"><a href="../brut-net/3000-euros/">3 000 € brut en net</a><span>{eur(3000 * 0.78)} net non-cadre</span></div>
  </div>
  <p><a href="../brut-net/">Tout le tableau brut en net</a> ou <a href="../salaire-brut-net/">le simulateur</a>.</p>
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
