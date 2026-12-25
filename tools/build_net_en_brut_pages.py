"""Pages « X € net en brut » : /net-en-brut/ et une page par montant.  À relancer avant tools/seo.py."""
import bareme as B
from build_brut_net_pages import HEURES, SMIC_H, SMIC_M, SMIC_NET, eur, num, pct
from build_outils_2027 import SP, UR, field, make, select, sitemap, tool
from build_salaire_pages import FOYERS, INSEE, impot_part, rang, rows, section, table

NETS = list(range(1200, 4001, 100)) + [4500, 5000, 5500, 6000, 7000, 8000, 10000]


def fiche(b, statut="nc"):
    return B.titulaire(b) if statut == "fp" else B.prive(b, statut == "ca")


def brut(net, statut="nc", apres=None, mutuelle=0):
    """Brut mensuel qui donne ce net. apres = arguments de impot_part pour viser un net après impôt."""
    def f(b):
        r = fiche(b, statut)
        n = r["net"] - mutuelle
        return n if apres is None else n - impot_part((r["imposable"] - mutuelle) * 12, **apres) / 12
    lo, hi = 0, net * 4 + 2000
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < net else (lo, m)
    return (lo + hi) / 2


def outil(n):
    return tool("Le net que vous voulez", [
        field("net", "Net voulu par mois (€)", n),
        select("quand", "Ce montant est", [("avant", "avant impôt (net à payer avant impôt)"), ("apres", "après impôt (ce qui reste vraiment)")]),
        select("statut", "Statut", [("nc", "Salarié non-cadre du privé"), ("ca", "Cadre du privé"), ("fp", "Fonctionnaire titulaire")]),
        select("foyer", "Votre foyer, pour l'impôt", FOYERS),
        field("mut", "Votre part de mutuelle (€ par mois)", 0, hint="Elle figure sur votre fiche de paie."),
        select("mois", "Nombre de salaires dans l'année", [("12", "12 mois"), ("13", "13 mois"), ("14", "14 mois")]),
    ], ("Brut mensuel à demander", "brut", "brutS"), ("Brut annuel", "an", "anS"), [
        ("Brut par mois", "rB", 0), ("Cotisations et mutuelle", "rC", 0), ("Net avant impôt", "rN", 0), ("Impôt sur le revenu estimé", "rI", 0), ("Net après impôt", "rA", 1)],
        "Cotisations légales et barème de l'impôt 2027. Moyennes par mois sur l'année, sans autre revenu ni réduction d'impôt.")


def page(n):
    b, c, f = brut(n), brut(n, "ca"), brut(n, "fp")
    k, m = eur(n), 40
    seul, couple = brut(n, apres={}), brut(n, apres=dict(couple=True, enfants=2))
    p = rang(n)
    body = outil(n) + section(f"{k} net en brut selon le statut",
        table("Pour ce net par mois avant impôt, hors mutuelle", ["Statut", "Brut par mois", "Brut par an (12 mois)"], [["Non-cadre du privé", f"<strong>{eur(b)}</strong>", eur(b * 12)], ["Cadre du privé", eur(c), eur(c * 12)], ["Fonctionnaire titulaire", eur(f), eur(f * 12)]]),
        f"Sur 13 mois, un brut annuel de {eur(b * 12)} correspond à {eur(b * 12 / 13)} brut par versement. Si votre part de mutuelle est de {m} €, demandez plutôt {eur(brut(n, mutuelle=m))} brut par mois.")
    body += section(f"Et pour garder {k} après impôt ?",
        rows([("Seul, sans enfant", f"{eur(seul)} brut par mois"), ("Couple avec 2 enfants, un seul salaire", f"{eur(couple)} brut par mois")]),
        (f"Seul et sans enfant, il faut {eur(seul - b)} brut de plus par mois pour que les {k} arrivent vraiment sur votre compte, une fois l'impôt payé." if seul - b > 1 else "À ce niveau, une personne seule ne paie pas d'impôt sur le revenu : le net avant et après impôt est le même."),
        "L'impôt dépend de tout le foyer. Si votre conjoint travaille aussi, entrez votre cas dans le simulateur ci-dessus.")
    if n < SMIC_NET - 1:
        h = b / SMIC_H * 12 / 52
        reperes = f"{k} net, c'est moins que le SMIC à temps plein ({eur(SMIC_NET)} net). Payé au SMIC, ce salaire correspond à environ {num(h)} heures par semaine. Il peut ouvrir droit à la prime d'activité, environ {eur(B.prime_activite([n]))} par mois pour une personne seule sans aide au logement."
        lien = '<a href="../../smic-net/">Voir le SMIC selon le nombre d\'heures</a> ou <a href="../../prime-activite/">calculer votre prime d\'activité</a>.'
    else:
        reperes = f"{k} net représentent {num(b / SMIC_M, 2)} fois le SMIC. D'après l'{INSEE}, environ {round(p)} % des salariés du privé gagnaient moins en 2025, à temps plein et primes comprises."
        lien = f'<a href="../../brut-net/">Partir du brut</a>, <a href="../../brut-annuel/">d\'un salaire annuel</a> ou <a href="../../taux-horaire-brut-net/">d\'un taux horaire</a>.'
    body += section(f"À quoi correspond {k} net ?",
        rows([("Taux horaire net (35 h)", eur(n / HEURES, True)), ("Taux horaire brut (35 h)", eur(b / HEURES, True)), ("Net par an", eur(n * 12)), ("Part du net dans le brut", pct(n / b))]), reperes, lien)
    ca = n / 0.77
    body += section("Le même net en freelance", f"En micro-entreprise de services, il faut encaisser environ <strong>{eur(ca)} par mois</strong> pour garder {k}, après cotisations, formation et versement libératoire, soit un tarif de {eur(ca * 12 / 180)} par jour sur 180 jours facturés."
                    + (f" Ce chiffre d'affaires dépasse le plafond de {eur(83600)} par an." if ca * 12 > 83600 else ""), '<a href="../../tarif-journalier-freelance/">Calculer votre tarif journalier</a>.')
    i = NETS.index(n)
    v = NETS[max(0, i - 4):i] + NETS[i + 1:i + 5]
    body += section("Autres montants", '  <div class="rows">\n' + "\n".join(f'    <div class="row"><a href="../{x}-euros/">{eur(x)} net</a><span>{eur(brut(x))} brut</span></div>' for x in v) + "\n  </div>", '<a href="../">Voir tout le tableau net en brut</a>.')
    faq = [(f"Combien font {k} net en brut ?", f"Environ {eur(b)} brut par mois dans le privé en 2027, soit {eur(b * 12)} par an, avant impôt et hors mutuelle. Pour un fonctionnaire titulaire, environ {eur(f)}."),
           (f"Quel salaire brut annuel pour {k} net par mois ?", f"{eur(b * 12)} brut par an sur 12 mois. Avec un 13e mois compris, le total de l'année est le même : {eur(b * 12 / 13)} brut par versement."),
           (f"Quel brut pour {k} net cadre ?", f"{eur(c)} brut par mois, presque comme un non-cadre. La différence vient surtout de la mutuelle et de la prévoyance."),
           (f"Et {k} net après impôt ?", f"Pour une personne seule sans enfant, il faut environ {eur(seul)} brut par mois, soit {eur(seul * 12)} par an.")]
    make(f"net-en-brut/{n}-euros", f"{k} net en brut 2027 : par mois, par an, cadre ou non",
         f"{k} net par mois = environ {eur(b)} brut par mois, soit {eur(b * 12)} brut par an (privé, 2027). Cadre, fonction publique, après impôt et taux horaire.",
         f"{k} net en brut : quel salaire demander ?",
         f"Pour toucher {k} net par mois avant impôt en 2027, il faut environ <strong>{eur(b)} brut par mois</strong> dans le privé, soit {eur(b * 12)} brut par an.",
         body, faq, f"{UR}, {SP}, {INSEE} (salaires 2025). Taux 2027", "Et si vous fixiez vos propres tarifs ?", ("paie.js", "annuel.js", "net-en-brut.js"), "initNetBrut();")


def hub():
    b = brut(2000)
    body = outil(2000) + section("Net en brut : le tableau 2027",
        table("Pour un salarié du privé, avant impôt et hors mutuelle", ["Net par mois", "Brut par mois", "Brut par an", "Brut pour ce net après impôt (seul)"], [[f'<a href="{n}-euros/">{eur(n)}</a>', eur(brut(n)), eur(brut(n) * 12), eur(brut(n, apres={}))] for n in NETS]),
        "La dernière colonne donne le salaire à demander si vous voulez garder ce montant une fois l'impôt payé, pour une personne seule sans enfant.")
    body += section("La méthode de calcul", f"Tant que le brut ne dépasse pas {eur(B.PMSS)} par mois, divisez le net par <strong>{num(B.prive(2000)['net'] / 2000, 4)}</strong>. Pour {eur(2000)} net : 2 000 ÷ {num(B.prive(2000)['net'] / 2000, 4)} = {eur(b)} brut. On lit souvent 0,78 pour un non-cadre et 0,75 pour un cadre : ces moyennes gardent une marge pour la mutuelle et la prévoyance.",
                    "Dans une négociation, parlez toujours en brut annuel. Le net dépend de votre mutuelle, de votre foyer et du nombre de mois : l'employeur ne peut pas le garantir.")
    faq = [(f"Combien font {eur(1500)} net en brut ?", f"Environ {eur(brut(1500))} brut par mois en 2027, soit à peine moins que le SMIC à temps plein."),
           (f"Combien font {eur(2000)} net en brut ?", f"Environ {eur(b)} brut par mois, soit {eur(b * 12)} brut par an."),
           (f"Combien font {eur(3000)} net en brut ?", f"Environ {eur(brut(3000))} brut par mois, soit {eur(brut(3000) * 12)} brut par an."),
           ("Le calcul est-il le même pour un cadre ?", "Presque. Sur les cotisations légales, l'écart est de moins d'un euro ou deux par mois. Sur votre fiche, la mutuelle et une prévoyance complémentaire peuvent creuser la différence.")]
    make("net-en-brut", "Net en brut 2027 : calcul et tableau, par mois et par an",
         f"Convertissez un salaire net en brut en 2027, avant ou après impôt : {eur(2000)} net = {eur(b)} brut par mois. Simulateur et tableau de {eur(NETS[0])} à {eur(NETS[-1])} net.",
         "Net en brut : quel salaire demander ?", "Vous savez ce que vous voulez toucher ? Entrez ce net, avant ou après impôt. Le simulateur donne le brut mensuel et annuel à demander à l'employeur.",
         body, faq, f"{UR}, {SP}. Taux 2027", "Et si vous fixiez vos propres tarifs ?", ("paie.js", "annuel.js", "net-en-brut.js"), "initNetBrut();")


def main():
    hub()
    for n in NETS:
        page(n)
    sitemap(["net-en-brut/"] + [f"net-en-brut/{n}-euros/" for n in NETS])
    print(len(NETS) + 1, "pages net en brut générées")


if __name__ == "__main__":
    main()
