"""Page « CDI ou freelance » : le tarif par jour qui laisse autant qu'un salaire. À lancer avant build_rubriques.py et seo.py."""
import bareme as B
from build_brut_net_pages import eur
from build_net_pages import ACTS
from build_outils_2027 import SP, UR, check, field, make, select, sitemap, tool
from build_salaire_pages import section, table

LIB, SER = ACTS["activite-liberale"], ACTS["prestation-de-services"]
JOURS = 180


def foyer(revenu, couple=False, enfants=0, conjoint=0):
    c = B.annuel(conjoint * 12)["imposable"] * 0.9 if couple and conjoint > 0 else 0
    return B.impot(revenu + c, couple, enfants, not couple and enfants > 0)["net"]


def cdi(brut_an, cadre=False, **f):
    s = B.annuel(brut_an, "ca" if cadre else "nc")
    return s["net"] - foyer(s["imposable"] * 0.9, **f) + foyer(0, **f)


def freelance(ca, a=LIB, frais=0, **f):
    return ca * (1 - a["cotis"] - a["cfp"]) - foyer(ca * (1 - a["abatt"]), **f) + foyer(0, **f) - frais * 12


def cherche(f, cible, hi):
    lo = 0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < cible else (lo, m)
    return hi


def ca_eq(cible, a=LIB, frais=0, **f):
    return cherche(lambda x: freelance(x, a, frais, **f), cible, cible * 4 + frais * 40 + 1000)


def tjm(brut, a=LIB, jours=JOURS, avantages=0, frais=0, **f):
    return ca_eq(cdi(brut * 12, **f) + avantages * 12, a, frais, **f) / jours


def main():
    e = lambda x: eur(round(x))
    t25, t30 = tjm(2500), tjm(3000)
    plaf = next(b for b in range(2000, 9000, 10) if tjm(b) * JOURS > LIB["plafond"])
    tva = next(b for b in range(1500, 9000, 10) if tjm(b) * JOURS > LIB["tva"])
    c30 = cdi(36000)
    ca30 = ca_eq(c30)
    body = tool("Votre CDI et votre projet", [
        field("brut", "Salaire brut mensuel (€)", 3000),
        select("mois", "Nombre de salaires par an", [("12", "12 mois"), ("13", "13 mois"), ("14", "14 mois")]),
        field("avant", "Avantages à remplacer (€ par mois)", 100, hint="Part employeur des tickets restaurant et de la mutuelle, intéressement, transport, téléphone."),
        select("act", "Activité en freelance", [("bnc", "Libérale : conseil, web, création, formation"), ("bicCom", "Services commerciaux"), ("bicArt", "Services artisanaux")]),
        field("jours", "Jours facturés par an", JOURS, mx=260, hint="180 jours : environ 4 jours par semaine, congés, prospection et gestion déduits."),
        field("frais", "Frais professionnels (€ par mois)", 100, hint="Matériel, logiciels, assurance, déplacements."),
        select("sit", "Situation", [("s", "Seul, avec ou sans enfant"), ("c", "Marié ou pacsé")]),
        select("enf", "Enfants à charge", [(i, str(i)) for i in range(7)]),
        field("conj", "Salaire brut mensuel du conjoint (€)", 0),
        check("cadre", "Je suis cadre"),
    ], ("Tarif pour vivre pareil", "tjm", "tjmS"), ("Avec 10 % de sécurité", "sur", "surS"), [
        ("CDI : net après impôt, par an", "rC", 0), ("Avantages à remplacer", "rA", 0), ("Chiffre d'affaires nécessaire", "rCa", 0), ("Cotisations et formation", "rU", 0), ("Impôt", "rI", 0), ("Frais professionnels", "rF", 0), ("Reste en freelance, par an", "rR", 1)],
        "Micro-entreprise, taux 2027 sans ACRE, impôt au barème. L'impôt affiché est celui dû à ce revenu dans votre foyer. Prime d'activité non comptée.")
    body += section("Salaire CDI et tarif journalier équivalent",
        table(f"Personne seule, {JOURS} jours facturés par an, sans frais ni avantages à remplacer. Tarif hors taxes.", ["Brut en CDI", "Net après impôt", "Libéral, par jour", "Services, par jour"],
              [[eur(b), e(cdi(b * 12) / 12), e(tjm(b)), e(tjm(b, SER))] for b in (1900, 2200, 2500, 2800, 3000, 3300, 3500, 4000, 4500)]),
        f"C'est un minimum. Avec 100 € d'avantages perdus et 100 € de frais par mois, un salaire de {eur(3000)} brut demande {e(tjm(3000, avantages=100, frais=100))} par jour en libéral au lieu de {e(t30)}.",
        f"Au-delà d'environ {eur(plaf)} brut en CDI, il faut dépasser le plafond de {eur(LIB['plafond'])} de la micro-entreprise : la comparaison doit alors se faire avec une entreprise individuelle au réel ou une société.")
    rev = [150, 200, 250, 300, 350, 400, 450]
    body += section("Votre tarif vaut quel salaire ?",
        table(f"Personne seule en activité libérale, {JOURS} jours facturés par an, sans frais", ["Tarif par jour", "Encaissé par an", "Reste par mois après impôt", "Salaire brut équivalent"],
              [[eur(t), eur(t * JOURS), e(freelance(t * JOURS) / 12), e(cherche(lambda b: cdi(b * 12), freelance(t * JOURS), 20000)) + " par mois"] for t in rev]),
        'Pour un autre nombre de jours, voyez les tableaux <a href="../tjm/">net selon le TJM</a>.')
    body += section("Le détail pour 3 000 € brut",
        table("Par an, personne seule en activité libérale", ["Étape", "CDI", "Freelance"],
              [["Salaire brut ou chiffre d'affaires", eur(36000), e(ca30)], ["Cotisations", "− " + e(36000 - B.annuel(36000)["net"]), "− " + e(ca30 * (LIB["cotis"] + LIB["cfp"]))],
               ["Impôt", "− " + e(B.annuel(36000)["net"] - c30), "− " + e(ca30 * (1 - LIB["cotis"] - LIB["cfp"]) - freelance(ca30))], ["<strong>Reste</strong>", f"<strong>{e(c30)}</strong>", f"<strong>{e(freelance(ca30))}</strong>"]]),
        f"Il faut donc encaisser {e(ca30 - 36000)} de plus que votre salaire brut annuel pour garder la même somme.")
    body += section("Ce que le tarif ne remplace pas",
        '  <ul>\n    <li><strong>Le chômage.</strong> Une micro-entreprise qui s\'arrête n\'ouvre pas de droit à l\'allocation chômage classique. Et une démission n\'y donne droit que dans quelques cas.</li>\n'
        '    <li><strong>Les mois sans client.</strong> Le calcul suppose que tous les jours prévus sont vendus. La marge de 10 % sert à cela.</li>\n'
        '    <li><strong>La retraite et les arrêts maladie.</strong> Les droits dépendent du chiffre d\'affaires déclaré et sont en général plus faibles qu\'avec un salaire équivalent.</li>\n'
        f'    <li><strong>La TVA.</strong> Au-dessus de {eur(LIB["tva"])} encaissés par an, soit un salaire équivalent d\'environ {eur(tva)} brut, vous devez l\'ajouter à vos prix dès l\'année suivante, ou tout de suite au-delà de {eur(LIB["tva_maj"])}. Un client professionnel la récupère en général, un particulier non.</li>\n  </ul>',
        'Vous touchez déjà le chômage ? <a href="../are-ou-arce/">Comparez l\'ARE et l\'ARCE</a> avant de vous lancer. La première année, l\'<a href="../acre-auto-entrepreneur/">ACRE</a> peut réduire les cotisations de 25 %.')
    faq = [("Quel TJM pour un salaire de 3 000 € brut ?", f"Environ {e(t30)} par jour en activité libérale et {e(tjm(3000, SER))} en services, pour {JOURS} jours facturés par an et une personne seule. Ajoutez vos frais et les avantages que vous perdez."),
           ("Quel TJM pour un salaire de 2 500 € brut ?", f"Environ {e(t25)} par jour en activité libérale et {e(tjm(2500, SER))} en services, dans les mêmes conditions."),
           ("Peut-on être en CDI et freelance en même temps ?", "Oui, en général. Vérifiez votre contrat : une clause d'exclusivité peut l'interdire, et vous ne devez pas concurrencer votre employeur. C'est le moyen le moins risqué de tester vos tarifs."),
           ("Pourquoi ne pas diviser son salaire par 20 jours ?", "Parce qu'un salarié est payé pendant ses congés, ses jours fériés et ses heures sans production. Un freelance ne facture que les jours vendus, et paie ses cotisations sur tout ce qu'il encaisse.")]
    script = """function render(){
  var c=$('sit').value==='c';$('conj').closest('.field').style.display=c?'':'none';
  var o={cadre:$('cadre').checked,act:$('act').value,frais:val('frais'),couple:c,enfants:parseInt($('enf').value,10),conjoint:c?val('conj'):0};
  var an=val('brut')*parseInt($('mois').value,10),s=resteCdi(an,o),av=val('avant')*12,j=Math.min(val('jours'),260),ca=an?caEquivalent(s.reste+av,o):0,f=resteFreelance(ca,o),t=j?ca/j:0,a=MICRO.activites[o.act];
  put({tjm:t?eur.format(t):'–',tjmS:'par jour, hors taxes',sur:t?eur.format(t*1.1):'–',surS:'par jour, pour absorber un mois creux',
    rC:eur.format(s.reste),rA:'+ '+eur.format(av),rCa:eur.format(ca),rU:'− '+eur.format(f.cotis),rI:'− '+eur.format(f.impot),rF:'− '+eur.format(o.frais*12),rR:eur.format(an?f.reste:0)});
  $('verdict').textContent=!an||!j?'Entrez votre salaire et vos jours facturés.':ca>a.plafond?'Il faudrait encaisser plus de '+eur.format(a.plafond)+' par an, le plafond de la micro-entreprise. Comparez plutôt avec une entreprise au réel ou une société.':ca>37500?'Vous dépasseriez 37\\u202f500 € par an : vous devrez ajouter la TVA à ce tarif, au plus tard l\\'année suivante.':'Vous restez sous le seuil de TVA de 37\\u202f500 € par an.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("cdi-ou-freelance", "CDI ou freelance en 2027 : quel TJM pour vivre pareil ?",
         f"3 000 € brut en CDI valent environ {t30:.0f} € par jour en freelance. Simulateur avec impôt du foyer, avantages perdus, frais, plafond et TVA 2027.",
         "CDI ou freelance : quel tarif pour vivre pareil ?",
         "Entrez votre salaire. Le simulateur donne le tarif par jour qui vous laisse la même somme, une fois payés les cotisations, l'impôt de votre foyer et vos frais.",
         body, faq, f'{UR}, {SP}. Calculs : combien-net.fr, barèmes au {B.MAJ_TXT}', "Trouvez vos premiers clients avant de quitter votre CDI.", ("paie.js", "micro.js", "comparer.js"), script)
    sitemap(["cdi-ou-freelance/"])
    print("CDI ou freelance générée")


if __name__ == "__main__":
    main()
