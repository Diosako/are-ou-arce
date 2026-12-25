"""Page « Augmentation : combien il vous reste » : simulateur par foyer, tableau et fichier CSV. À lancer avant build_rubriques.py et seo.py."""
import csv
import pathlib

import bareme as B
from build_brut_net_pages import ROOT, SMIC_M, eur
from build_outils_2027 import SP, UR, check, field, make, select, sitemap, tool
from build_salaire_pages import section, table

R = pathlib.Path(ROOT)
FOYERS = [("Seul", {}), ("Seul avec 1 enfant", dict(enfants=1)), ("Couple, un seul salaire", dict(couple=True)), ("Couple, conjoint au SMIC", dict(couple=True, brut_conjoint=SMIC_M))]
BRUTS = [SMIC_M] + list(range(2000, 5001, 100))
g = B.augmentation


def pour(brut, gain=100, **k):
    """Hausse de brut nécessaire pour garder « gain » en plus chaque mois."""
    lo, hi = 0, gain * 6 + 500
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if g(brut, m, **k) < gain else (lo, m)
    return hi


def graphique():
    """Barres : ce qu'une personne seule garde sur 100 € brut de plus."""
    pts = [(b, g(b)) for b in range(2000, 5001, 200)]
    bas = min(v for _, v in pts)
    W, H, x0, y0, h = 400, 270, 40, 218, 190
    pas = (W - x0 - 8) / len(pts)
    y = lambda v: y0 - v / 80 * h
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Part gardée sur 100 € brut d\'augmentation, pour une personne seule, selon son salaire brut" font-size="13" fill="currentColor">']
    for v in (0, 20, 40, 60, 80):
        s.append(f'<line x1="{x0}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="var(--line)"/><text x="{x0 - 8}" y="{y(v) + 5:.1f}" text-anchor="end" fill="var(--muted)">{v} €</text>')
    for i, (b, v) in enumerate(pts):
        c, creux = x0 + pas * (i + .5), v < bas + 1
        s.append(f'<rect x="{c - pas * .36:.1f}" y="{y(v):.1f}" width="{pas * .72:.1f}" height="{y0 - y(v):.1f}" rx="2" fill="var(--{"minus" if creux else "accent"})"/>')
        if creux or i in (0, len(pts) - 1):
            s.append(f'<text x="{c:.1f}" y="{y(v) - 7:.1f}" text-anchor="middle" font-weight="600">{v:.0f}</text>')
        if i % 5 == 0:
            s.append(f'<text x="{c:.1f}" y="{y0 + 20}" text-anchor="{'end' if i == len(pts) - 1 else 'middle'}" fill="var(--muted)">{eur(b)}</text>')
    s.append(f'<text x="{(W + x0) / 2}" y="{H - 6}" text-anchor="middle" fill="var(--muted)">Salaire brut par mois avant l\'augmentation</text></svg>')
    return '  <div class="chart" style="padding:0;max-width:600px">' + "".join(s) + "</div>"


def main():
    zone = [b for b in range(1900, 5001, 100) if g(b) < 36]
    deb, fin, bas = zone[0], zone[-1], g(zone[0])
    assert zone == list(range(deb, fin + 1, 100)), zone
    a, z = B.disponible(2300), B.disponible(2500)
    ex = z["reste"] - a["reste"]
    n = lambda x: f"{x:.0f}\u00a0€"
    with open(R / "assets/augmentation-2027.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Source : combien-net.fr/augmentation-net/, barèmes 2027. Euros gardés par mois sur 100 € brut d'augmentation"])
        w.writerow(["Salaire brut mensuel"] + [c for c, _ in FOYERS])
        for b in BRUTS:
            w.writerow([f"{b:.2f}".rstrip("0").rstrip(".").replace(".", ",")] + [f"{g(b, **k):.2f}".replace(".", ",") for _, k in FOYERS])
    body = tool("Votre situation", [
        field("brut", "Salaire brut mensuel actuel (€)", 2300),
        field("aug", "Augmentation demandée", 200),
        select("unite", "Augmentation exprimée en", [("e", "€ brut par mois"), ("p", "% du salaire brut")]),
        select("sit", "Situation", [("s", "Seul, avec ou sans enfant"), ("c", "En couple, marié ou pacsé")]),
        select("enf", "Enfants à charge", [(i, str(i)) for i in range(7)]),
        field("conj", "Salaire brut mensuel du conjoint (€)", 0),
        field("autres", "Autres ressources du foyer (€ par mois)", 0, hint="Allocations familiales, pension alimentaire… Sans l'aide au logement. Elles comptent pour la prime d'activité, pas pour l'impôt."),
        check("cadre", "Je suis cadre"),
        check("apl", "Je touche une aide au logement, je suis logé gratuitement ou propriétaire sans crédit"),
    ], ("Vous gardez vraiment", "garde", "gardeS"), ("Pour garder 100 € de plus", "pour", "pourS"), [
        ("Augmentation brute", "rB", 0), ("Cotisations sociales", "rC", 0), ("Impôt sur le revenu", "rI", 0), ("Prime d'activité", "rP", 0), ("Gain réel par mois", "rG", 1)],
        "Salarié du privé, cotisations légales 2027, abattement de 10 % sur l'impôt. L'aide au logement n'est pas recalculée : si vous en touchez une, elle peut baisser aussi.")
    body += section("Ce que vous gardez sur 100 € brut d'augmentation",
        table("En euros par mois, sur 100 € brut de plus. Sans aide au logement ni autre revenu.", ["Salaire brut"] + [c for c, _ in FOYERS],
              [[eur(b) + (" (SMIC)" if b == SMIC_M else "")] + [n(g(b, **k)) for _, k in FOYERS] for b in (SMIC_M, 2000, 2200, 2400, 2600, 2800, 3000, 3300, 3500, 3800, 4000, 4500, 5000)]),
        '<a href="../assets/augmentation-2027.csv" download>Télécharger le tableau complet (CSV)</a>, tous les 100 € de 2 000 à 5 000 € brut. Vous pouvez le reprendre librement en citant combien-net.fr.')
    body += section(f"Le creux entre {eur(deb)} et {eur(fin)} brut",
        graphique(),
        f"Une personne seule qui gagne entre {eur(deb)} et {eur(fin)} brut par mois ne garde que <strong>{n(bas)} sur 100 € brut</strong>. À {eur(3000)}, elle en garde {n(g(3000))}. Une hausse rapporte donc presque deux fois moins à un salaire modeste.",
        f"Trois prélèvements s'additionnent dans cette zone : environ 21 € de cotisations, 12 € d'impôt et 32 € de prime d'activité en moins. Dès que la prime d'activité tombe à zéro, vers {eur(2800)} brut, le gain remonte.")
    body += section("Un exemple complet",
        table(f"Personne seule, sans enfant, qui passe de {eur(2300)} à {eur(2500)} brut par mois", ["Par mois", "Avant", "Après", "Écart"],
              [["Net avant impôt", eur(a["net"]), eur(z["net"]), "+ " + eur(z["net"] - a["net"])], ["Impôt", eur(a["impot"]), eur(z["impot"]), "− " + eur(z["impot"] - a["impot"])],
               ["Prime d'activité", eur(a["prime"]), eur(z["prime"]), "− " + eur(a["prime"] - z["prime"])], ["<strong>Reste</strong>", eur(a["reste"]), eur(z["reste"]), f"<strong>+ {eur(ex)}</strong>"]]),
        f"Sur 200 € brut obtenus, il reste {eur(ex)} par mois, soit {eur(ex * 12)} par an.")
    body += section("Comment vous en servir pour négocier",
        f"Partez de ce que vous voulez garder, puis remontez au brut. Pour garder 100 € de plus chaque mois, une personne seule doit obtenir {eur(pour(2300))} brut à {eur(2300)} de salaire, mais seulement {eur(pour(3000))} à {eur(3000)}.",
        "Les effets n'arrivent pas en même temps. Le net monte dès le premier mois. La prime d'activité est recalculée à votre déclaration suivante, tous les trois mois. L'impôt suit votre taux de prélèvement, puis se règle avec la déclaration de l'année d'après : gardez une marge.",
        'Une prime ponctuelle suit d\'autres règles : <a href="../prime-brut-net/">calculer le net d\'une prime</a>. Pour partir d\'un net précis, utilisez le <a href="../net-en-brut/">convertisseur net en brut</a>. Vous pensez à partir ? <a href="../cdi-ou-freelance/">Comparez CDI et freelance</a>.')
    body += section("Méthode",
        "Pour chaque salaire, nous calculons trois montants avec les barèmes 2027 : le net après cotisations légales, l'impôt sur l'année ramené au mois, et la prime d'activité une fois les nouveaux salaires pris en compte. Le gain réel est la différence avant et après l'augmentation. Un parent seul est compté comme parent isolé pour l'impôt.",
        'Ne sont pas comptés : l\'aide au logement, la mutuelle, les tarifs de crèche ou de cantine liés au revenu. Les taux sont sur la page <a href="../baremes-2027/">Barèmes 2027</a>.')
    faq = [("Peut-on perdre de l'argent en étant augmenté ?", f"Pas avec le net, l'impôt et la prime d'activité : pour les foyers du tableau, on garde toujours au moins {n(min(g(b, **k) for b in range(1500, 9001, 50) for _, k in FOYERS))} sur 100 € brut. Une toute petite hausse peut faire perdre quelques euros au moment où la prime d'activité s'arrête, car elle n'est plus versée sous 15 € par mois. Une aide au logement qui baisse peut aussi réduire le gain."),
           (f"Combien garde-t-on sur 100 € brut d'augmentation au SMIC ?", f"Environ {n(g(SMIC_M))} pour une personne seule sans aide au logement : 21 € partent en cotisations et le reste en baisse de prime d'activité."),
           ("Changer de tranche d'impôt fait-il perdre de l'argent ?", "Non. Le taux de la nouvelle tranche ne s'applique qu'à la partie du revenu qui la dépasse."),
           ("Quelle augmentation demander pour garder 100 € net de plus ?", f"Pour une personne seule sans enfant : environ {eur(pour(SMIC_M))} brut au SMIC, {eur(pour(2300))} à {eur(2300)} brut et {eur(pour(3000))} à {eur(3000)} brut.")]
    script = """function render(){
  var b=val('brut'),h=val('aug'),c=$('sit').value==='c';if($('unite').value==='p')h=b*Math.min(h,200)/100;
  $('conj').closest('.field').style.display=c?'':'none';
  var o={cadre:$('cadre').checked,couple:c,enfants:parseInt($('enf').value,10),conjoint:c?val('conj'):0,autres:val('autres'),logement:$('apl').checked};
  var a=disponible(b,o),z=disponible(b+h,o),g=z.reste-a.reste,dn=z.net-a.net,di=z.impot-a.impot,dp=z.prime-a.prime,s=function(x){return (x<-0.005?'− ':'+ ')+eur2.format(Math.abs(x))},p=b?haussePour(b,100,o):0;
  put({garde:eur.format(g),gardeS:h?'par mois, soit '+pc.format(g/h)+' de l\\'augmentation brute':'par mois',pour:b?eur.format(p):'–',pourS:b?'brut par mois à demander, soit '+pc.format(p/b):'',
    rB:s(h),rC:s(dn-h),rI:s(-di),rP:s(dp),rG:s(g)});
  if(!h){$('rC').textContent=$('rI').textContent=$('rP').textContent=eur2.format(0)}
  $('verdict').textContent=!b||!h?'Entrez votre salaire et l\\'augmentation prévue.':a.prime>0&&z.prime===0?'Avec ce salaire, vous ne toucheriez plus la prime d\\'activité ('+eur.format(a.prime)+' par mois aujourd\\'hui).':dp<-1?'La prime d\\'activité baisse de '+eur.format(-dp)+' par mois : c\\'est elle qui réduit le plus votre gain.'.replace(/ : c.*$/,-dp>di?' : elle pèse plus que l\\'impôt dans ce calcul.':'.'):'Sur l\\'année, vous gardez '+eur.format(g*12)+'.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("augmentation-net", "Augmentation de salaire 2027 : combien vous gardez vraiment",
         f"Sur 100 € brut d'augmentation, une personne seule garde {bas:.0f} € à {eur(2300)} brut et {g(3000):.0f} € à {eur(3000)}. Simulateur avec impôt et prime d'activité.",
         "Augmentation : combien vous gardez vraiment ?",
         "Entrez votre salaire et la hausse prévue. Le simulateur retire les cotisations, l'impôt et la baisse de la prime d'activité, puis donne le gain réel de votre foyer.",
         body, faq, f'{UR}, {SP}, <a href="https://www.caf.fr/" target="_blank" rel="noopener">CAF</a>. Calculs : combien-net.fr, barèmes au {B.MAJ_TXT}',
         "Compléter votre salaire avec vos propres clients ?", ("paie.js",), script)
    sitemap(["augmentation-net/"])
    print("augmentation générée")


if __name__ == "__main__":
    main()
