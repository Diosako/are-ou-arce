"""Génère les pages « TJM de X € : combien net par mois ? » (micro-entreprise, barèmes 2027).

Usage : python3 tools/build_tjm_pages.py   puis   python3 tools/seo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_net_pages import ACTS, calc, eur, pct, HEAD, FOOT, BASE, ROOT  # noqa: E402

LASTMOD = "2026-12-25"
TJMS = [150, 180, 200, 250, 280, 300, 320, 350, 380, 400, 450, 500, 550, 600, 650, 700, 750, 800, 900, 1000]
# Rythmes : 45 semaines facturables (7 semaines sans facturation), comme sur le reste du site
RYTHMES = [(3, 135), (4, 180), (5, 225)]
KEYS = ["prestation-de-services", "activite-liberale"]
HEURES = 7


def mois(tjm, jours, a):
    ca = tjm * jours / 12
    return ca, calc(ca, a)


def niveau(tjm):
    if tjm < 250:
        return ("C'est un tarif d'entrée de marché. Il correspond surtout aux débuts d'activité, aux missions courtes ou aux métiers où les clients sont des particuliers. "
                "À ce niveau, chaque jour non facturé pèse lourd : vérifiez que le net obtenu couvre vraiment vos dépenses et vos congés.")
    if tjm < 450:
        return ("C'est la zone où se situent beaucoup de freelances en marketing, communication, rédaction, graphisme ou community management. "
                "Le net devient confortable à partir de 4 jours facturés par semaine, à condition de garder un matelas pour les mois creux.")
    if tjm < 650:
        return ("C'est un tarif courant pour les profils confirmés du numérique (développement, data, conseil, SEO). "
                "Le point de vigilance n'est plus le revenu mais les seuils : TVA dès la première année, et plafond de la micro-entreprise si vous facturez beaucoup de jours.")
    return ("C'est un tarif d'expert ou de consultant spécialisé. En micro-entreprise, vous atteignez vite le plafond de chiffre d'affaires : "
            "au-delà d'un certain nombre de jours, une société (EURL, SASU) ou le portage salarial deviennent des options à étudier avec un expert-comptable.")


def seuils(tjm):
    a = ACTS["prestation-de-services"]
    j_tva = a["tva"] / tjm
    j_plaf = a["plafond"] / tjm
    if j_tva >= 225:
        txt = (f"Avec un TJM de {eur(tjm)}, vous restez sous le seuil de franchise de TVA ({eur(a['tva'])} par an en services et en libéral) "
               f"même à 5 jours facturés par semaine : vous facturez sans TVA. ")
    else:
        txt = (f"Avec un TJM de {eur(tjm)}, vous dépassez le seuil de franchise de TVA ({eur(a['tva'])} par an en services et en libéral) "
               f"au-delà de <strong>{int(j_tva)} jours facturés</strong> dans l'année. ")
    if j_plaf < 225:
        txt += (f"Le plafond de la micro-entreprise ({eur(a['plafond'])}) est atteint à partir de <strong>{int(j_plaf)} jours</strong> : "
                f"à ce tarif, un rythme soutenu peut vous faire sortir du régime après deux années de dépassement.")
    else:
        txt += f"Le plafond de la micro-entreprise ({eur(a['plafond'])}) reste hors d'atteinte même à 5 jours par semaine ({eur(tjm * 225)} par an)."
    return txt


def page(tjm):
    s = ACTS["prestation-de-services"]
    ca4, r4 = mois(tjm, 180, s)
    alerte = (f" Attention : à ce rythme, vous dépassez le plafond de la micro-entreprise ({eur(s['plafond'])} par an)."
              if tjm * 180 > s["plafond"] else "")
    title = f"TJM {tjm} € : combien net par mois en freelance ? (2027)"
    desc = (f"Un TJM de {tjm} € sur 180 jours facturés donne environ {eur(r4['net'])} net par mois en micro-entreprise (services, 2027). "
            f"Détail selon le rythme et l'activité.")
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}tjm/{tjm}-euros/", rel="../../")

    rows = []
    for key in KEYS:
        a = ACTS[key]
        for js, jours in RYTHMES:
            ca, r = mois(tjm, jours, a)
            hors = " *" if tjm * jours > a["plafond"] else ""
            rows.append(f"<tr><td>{a['court']}</td><td>{js} j/sem. ({jours} j/an)</td><td>{eur(ca)}</td><td><strong>{eur(r['net'])}</strong>{hors}</td></tr>")
    table = ("<table class=\"answer-table\"><thead><tr><th>Activité</th><th>Rythme</th><th>CA mensuel moyen</th><th>Net mensuel</th></tr></thead><tbody>"
             + "".join(rows) + "</tbody></table>")
    if tjm * 225 > s["plafond"]:
        table += (f"<p>* Au-dessus de {eur(s['plafond'])} de chiffre d'affaires annuel, le plafond de la micro-entreprise. Ce montant reste possible une année, "
                  "mais après deux années consécutives de dépassement vous passez au régime réel, où le calcul est différent. "
                  "À ce niveau de revenu, le versement libératoire n'est souvent plus accessible et l'impôt au barème peut être plus élevé.</p>")

    l = ACTS["activite-liberale"]
    _, rl4 = mois(tjm, 180, l)
    r_acre = calc(ca4, s, acre=0.75)
    taux_s = 1 - r4["net"] / ca4

    voisins = "\n".join(
        f'    <div class="row"><a href="../{t}-euros/">TJM {eur(t)}</a><span>{eur(mois(t, 180, s)[1]["net"])} net / mois</span></div>'
        for t in sorted(sorted((x for x in TJMS if x != tjm), key=lambda x: abs(TJMS.index(x) - TJMS.index(tjm)))[:8]))

    faq = [
        (f"Combien gagne un freelance à {tjm} € par jour ?",
         f"En micro-entreprise, avec 4 jours facturés par semaine (180 jours par an), un TJM de {tjm} € donne environ {eur(r4['net'])} net par mois en prestation de services "
         f"et {eur(rl4['net'])} en activité libérale, après cotisations et versement libératoire, avant vos frais professionnels."),
        (f"Un TJM de {tjm} € est-il HT ou TTC ?",
         "Un TJM s'exprime presque toujours hors taxes. Tant que vous êtes en franchise de TVA, HT et TTC sont identiques et vos factures portent la mention « TVA non applicable, art. L. 233-3 du CIBS ». "
         "Au-delà du seuil, vous ajoutez 20 % de TVA à ce tarif."),
        (f"Quel est le taux horaire équivalent à un TJM de {tjm} € ?",
         f"Sur une journée de {HEURES} heures facturées, un TJM de {tjm} € correspond à environ {eur(tjm / HEURES)} de l'heure."),
    ]
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": rep}} for q, rep in faq]}, ensure_ascii=False)
    faq_html = "\n".join(f"  <details><summary>{q}</summary><p>{rep}</p></details>" for q, rep in faq)

    h += f"""
<header>
  <span class="tag">TJM, micro-entreprise 2027</span>
  <h1>TJM de {eur(tjm)} : combien net par mois ?</h1>
  <p class="lead">À {eur(tjm)} par jour et 4 jours facturés par semaine, un micro-entrepreneur en prestation de services touche environ <strong>{eur(r4['net'])} net par mois</strong>, et {eur(rl4['net'])} en activité libérale.{alerte}</p>
</header>

<section class="answer" aria-label="Réponse courte">
  <h2>Combien rapporte un TJM de {eur(tjm)} ?</h2>
  <p>Le net dépend surtout du nombre de jours que vous facturez vraiment. Voici le revenu mensuel moyen sur l'année, après cotisations sociales, formation professionnelle et versement libératoire (barèmes 2027, hors ACRE et hors frais).</p>
  {table}
</section>

<section>
  <h2>Le détail du calcul à 4 jours par semaine</h2>
  <div class="rows">
    <div class="row"><span>TJM × 180 jours facturés</span><span>{eur(tjm * 180)} par an</span></div>
    <div class="row"><span>Chiffre d'affaires mensuel moyen</span><span>{eur(ca4)}</span></div>
    <div class="row"><span>Cotisations sociales ({pct(s['cotis'])})</span><span>− {eur(r4['cotis'])}</span></div>
    <div class="row"><span>Formation professionnelle ({pct(s['cfp'])})</span><span>− {eur(r4['cfp'])}</span></div>
    <div class="row"><span>Versement libératoire ({pct(s['vl'])})</span><span>− {eur(r4['impot'])}</span></div>
    <div class="row total"><span>Net mensuel moyen</span><span>{eur(r4['net'])}</span></div>
  </div>
  <p>En prestation de services, {pct(taux_s)} du chiffre d'affaires part en prélèvements. La première année avec l'ACRE, le net monte à environ <strong>{eur(r_acre['net'])}</strong> par mois. Le taux horaire équivalent est de {eur(tjm / HEURES)} sur une base de {HEURES} heures.</p>
  <p>Pourquoi 180 jours ? Un freelance facture rarement plus de 4 jours par semaine : il faut retirer les congés, les jours fériés, la prospection et l'administratif. Le détail est dans notre guide sur les <a href="../../jours-factures-freelance/">jours facturés par an</a>.</p>
</section>

<section>
  <h2>Que vaut un TJM de {eur(tjm)} ?</h2>
  <p>{niveau(tjm)}</p>
</section>

<section>
  <h2>TVA et plafond de la micro-entreprise à {eur(tjm)} par jour</h2>
  <p>{seuils(tjm)}</p>
  <p>Si vous passez à la TVA et que vos clients sont des entreprises, gardez le même TJM hors taxes et ajoutez 20 % : vos clients la récupèrent. Le net de cette page, calculé sur le hors taxes, ne change pas.</p>
</section>

<section>
  <h2>Et avec un autre TJM ?</h2>
  <div class="rows">
{voisins}
  </div>
  <p>Pour partir du revenu que vous visez et remonter au tarif, utilisez le <a href="../../tarif-journalier-freelance/">calculateur de tarif journalier</a>.</p>
</section>

<section class="faq">
  <h2>Questions fréquentes</h2>
{faq_html}
</section>
<script type="application/ld+json">{ld}</script>
"""
    return h + FOOT


def hub():
    s = ACTS["prestation-de-services"]
    title = "TJM freelance : combien net par mois selon votre tarif (2027)"
    desc = "Tableau 2027 du revenu net mensuel d'un freelance en micro-entreprise selon son TJM, de 150 € à 1 000 € par jour, à 3, 4 ou 5 jours facturés par semaine."
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}tjm/", rel="../")
    rows = "\n".join(
        f'    <div class="row"><a href="{t}-euros/">TJM de {eur(t)}</a><span>{eur(mois(t, 135, s)[1]["net"])} · <strong>{eur(mois(t, 180, s)[1]["net"])}</strong> · {eur(mois(t, 225, s)[1]["net"])}</span></div>'
        for t in TJMS)
    h += f"""
<header>
  <span class="tag">TJM, micro-entreprise 2027</span>
  <h1>Combien net par mois selon votre TJM ?</h1>
  <p class="lead">Revenu net mensuel moyen d'un freelance en micro-entreprise (prestation de services, versement libératoire, barèmes 2027), à 3, 4 et 5 jours facturés par semaine.</p>
</header>

<section>
  <h2>Net mensuel par TJM (3 · 4 · 5 jours par semaine)</h2>
  <div class="rows">
{rows}
  </div>
  <p>Chaque page détaille le calcul, la version en activité libérale, l'effet de l'ACRE, la TVA et le plafond de la micro-entreprise.</p>
</section>

<section>
  <h2>Simulateurs</h2>
  <div class="more">
    <a href="../tarif-journalier-freelance/"><strong>Tarif journalier freelance</strong><span>Partir du revenu visé pour trouver le TJM à facturer.</span></a>
    <a href="../revenu-net-micro-entrepreneur/"><strong>Revenu net micro-entrepreneur</strong><span>Le calcul avec vos propres chiffres, ACRE et frais compris.</span></a>
  </div>
</section>
"""
    return h + FOOT


def main():
    os.makedirs(os.path.join(ROOT, "tjm"), exist_ok=True)
    with open(os.path.join(ROOT, "tjm", "index.html"), "w", encoding="utf-8") as f:
        f.write(hub())
    urls = ["tjm/"]
    for t in TJMS:
        d = os.path.join(ROOT, "tjm", f"{t}-euros")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(t))
        urls.append(f"tjm/{t}-euros/")
    smp = os.path.join(ROOT, "sitemap.xml")
    lines = [l for l in open(smp, encoding="utf-8").read().splitlines() if "<url>" in l and f"{BASE}tjm/" not in l]
    lines += [f"  <url><loc>{BASE}{u}</loc><lastmod>{LASTMOD}</lastmod></url>" for u in urls]
    with open(smp, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(lines) + "\n</urlset>\n")
    print(len(urls), "pages TJM générées")


if __name__ == "__main__":
    main()
