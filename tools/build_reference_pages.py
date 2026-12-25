"""Pages de référence : barèmes 2027 (avec fichier CSV) et simulateur à intégrer (widget/net.html). À lancer après build_site_pages.py, avant build_rubriques.py."""
import csv
import html
import io
import pathlib

import bareme as B
from build_brut_net_pages import BASE, ROOT, SMIC_NET, eur, num
from build_net_pages import ACTS
from build_outils_2027 import SP, UR, make, sitemap
from build_salaire_pages import section, table
from build_site_pages import page

R = pathlib.Path(ROOT)
AE = '<a href="https://www.autoentrepreneur.urssaf.fr/" target="_blank" rel="noopener">Urssaf auto-entrepreneur</a>'
IMP = '<a href="https://www.impots.gouv.fr/" target="_blank" rel="noopener">impots.gouv.fr</a>'


def p(x, d=2):
    """Taux en pourcentage, sans zéros inutiles : 0.0315 -> 3,15 %."""
    t = f"{x * 100:.{d}f}".rstrip("0").rstrip(".")
    return t.replace(".", ",") + " %"


def e2(v):
    return f"{v:,.2f}".replace(",", " ").replace(".", ",") + " €"


def donnees():
    L, S, V = ACTS["activite-liberale"], ACTS["prestation-de-services"], ACTS["vente"]
    ent = lambda v: eur(v)
    tr, bas = [], 0
    for haut, t in B.TRANCHES:
        tr.append((f"Plus de {ent(bas)}" if haut == float("inf") else f"Jusqu'à {ent(haut)}" if bas == 0 else f"De {ent(bas + 1)} à {ent(haut)}", p(t)))
        bas = haut
    return [
        ("SMIC et plafond de la Sécurité sociale", ["Repère", "Montant 2027"], [
            ("SMIC horaire brut", e2(B.SMIC_H)), ("SMIC mensuel brut, 35 heures", e2(B.SMIC_M)), ("SMIC mensuel net avant impôt, 35 heures", e2(SMIC_NET)),
            ("Plafond mensuel de la Sécurité sociale", ent(B.PMSS)), ("Plafond annuel de la Sécurité sociale", ent(B.PMSS * 12))],
         'Voir le <a href="../smic-net/">SMIC net selon vos heures</a>.'),
        ("Cotisations du salarié du privé", ["Cotisation salariale", "Taux", "Sur quelle part du brut"], [
            ("Retraite de base plafonnée", p(B.VP), f"Jusqu'à {ent(B.PMSS)} par mois"), ("Retraite de base déplafonnée", p(B.VD), "Tout le salaire"),
            ("Retraite complémentaire, tranche 1", p(B.AA1), f"Jusqu'à {ent(B.PMSS)} par mois"), ("Retraite complémentaire, tranche 2", p(B.AA2), f"De {ent(B.PMSS)} à {ent(8 * B.PMSS)}"),
            ("CEG, tranche 1", p(B.CEG1), f"Jusqu'à {ent(B.PMSS)} par mois"), ("CEG, tranche 2", p(B.CEG2), f"De {ent(B.PMSS)} à {ent(8 * B.PMSS)}"),
            ("CET", p(B.CET), f"Si le salaire dépasse {ent(B.PMSS)}"), ("CSG déductible", p(B.CSG_D), "98,25 % du brut"), ("CSG non déductible et CRDS", p(B.CSG_ND), "98,25 % du brut"),
            ("Apec, cadres seulement", p(B.APEC, 3), f"Jusqu'à {ent(4 * B.PMSS)} par mois")],
         'Hors mutuelle et prévoyance, qui dépendent de l\'entreprise. <a href="../salaire-brut-net/">Calculer votre net</a>.'),
        ("Micro-entrepreneur : cotisations, impôt et plafonds", ["Repère", "Vente", "Services", "Libéral"], [
            ("Cotisations sociales", p(V["cotis"]), p(S["cotis"]), p(L["cotis"])), ("Cotisations avec l'ACRE", "9,3 %", "15,9 %", "19,2 %"),
            ("Formation", p(V["cfp"]), p(S["cfp"]), p(L["cfp"])), ("Impôt libératoire", p(V["vl"]), p(S["vl"]), p(L["vl"])),
            ("Abattement fiscal", p(V["abatt"]), p(S["abatt"]), p(L["abatt"])), ("Plafond annuel", ent(V["plafond"]), ent(S["plafond"]), ent(L["plafond"])),
            ("TVA, seuil de base", ent(V["tva"]), ent(S["tva"]), ent(L["tva"])), ("TVA, seuil majoré", ent(V["tva_maj"]), ent(S["tva_maj"]), ent(L["tva_maj"]))],
         'Taux ACRE pour une création depuis le 1er juillet 2026. Formation : 0,3 % pour les artisans. Libéraux affiliés à la Cipav : 23,2 % de cotisations. <a href="../revenu-net-micro-entrepreneur/">Calculer votre revenu</a>.'),
        ("Impôt sur le revenu, revenus de 2026", ["Revenu imposable par part", "Taux"], tr,
         f'Barème de la loi de finances pour 2027, adoptée le 18 décembre 2026. Avantage maximum par demi-part : {ent(B.QF_DEMI)}. <a href="../impot-2027/">Calculer votre impôt</a>.'),
        ("Allocation chômage (ARE)", ["Repère", "Valeur en vigueur"], [
            ("Partie fixe", e2(B.ARE_FIXE) + " par jour"), ("Partie proportionnelle", "40,4 % du salaire journalier de référence"), ("Minimum garanti", "57 % du salaire journalier de référence"),
            ("Allocation minimale", e2(B.ARE_MIN) + " par jour"), ("Allocation maximale", "75 % du salaire journalier de référence")],
         '<a href="../allocation-chomage/">Estimer votre allocation</a>.'),
        ("Prime d'activité", ["Repère", "Valeur en vigueur"], [
            ("Montant forfaitaire, une personne seule", e2(B.PA_BASE)), ("Part des revenus du travail conservée", p(B.PA_TAUX)), ("Bonus individuel maximum", e2(B.PA_BONUS)), ("Montant minimum versé", ent(B.PA_MIN))],
         '<a href="../prime-activite/">Estimer votre prime</a>.'),
    ]


def baremes():
    D = donnees()
    f = io.StringIO()
    w = csv.writer(f, delimiter=";", lineterminator="\r\n")
    w.writerow(["Barèmes 2027", "combien-net.fr", f"Mis à jour le {B.MAJ_TXT}"])
    for t, tetes, lignes, _ in D:
        w.writerow([])
        w.writerow([t])
        w.writerow(tetes)
        w.writerows([[str(c).replace("\u202f", " ").replace("\u00a0", " ") for c in l] for l in lignes])
    (R / "assets/baremes-2027.csv").write_text("\ufeff" + f.getvalue(), encoding="utf-8", newline="")
    body = "".join(section(t, table("", tetes, lignes), note) for t, tetes, lignes, note in D)
    body += section("Télécharger ou citer ces chiffres", '  <p><a class="btn" href="../assets/baremes-2027.csv" download>Télécharger le tableau (CSV)</a></p>',
                    "Le fichier s'ouvre avec Excel, Google Sheets et LibreOffice. Vous pouvez reprendre ces chiffres dans un article, un cours ou un outil : citez combien-net.fr et la source officielle.",
                    'Vous tenez un site ? <a href="../integrer/">Ajoutez-y le simulateur gratuitement</a>.')
    faq = [("Quel est le SMIC net en 2027 ?", f"{e2(SMIC_NET)} par mois avant impôt à temps plein, pour {e2(B.SMIC_M)} brut."),
           ("Quel est le plafond de la Sécurité sociale en 2027 ?", f"{eur(B.PMSS)} par mois, soit {eur(B.PMSS * 12)} par an."),
           ("Les taux du micro-entrepreneur changent-ils en 2027 ?", "Non. Les cotisations restent à 12,3 % en vente, 21,2 % en services et 25,6 % en libéral. Les plafonds de chiffre d'affaires ne bougent pas non plus."),
           ("Quand ces barèmes sont-ils mis à jour ?", "Quand un texte officiel change un montant. La date de la dernière révision est affichée en haut de la page.")]
    make("baremes-2027", "Barèmes 2027 : SMIC, cotisations, impôt, micro-entreprise", "Tous les chiffres 2027 sur une page : SMIC, plafond de la Sécurité sociale, cotisations salariales, micro-entreprise, TVA, impôt, chômage. Tableau à télécharger.",
         "Barèmes 2027 : tous les chiffres sur une page", "SMIC, cotisations, micro-entreprise, TVA, impôt, chômage et prime d'activité. Ce sont les valeurs utilisées par nos simulateurs.",
         body, faq, f"{UR}, {AE}, {SP}, {IMP}", "Un barème ne remplit pas un carnet de commandes")


WIDGET = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Simulateur de revenu net 2027</title>
<link rel="canonical" href="__BASE__">
<style>
*{box-sizing:border-box}
:root{--fond:#fff;--encre:#16202b;--doux:#55616e;--bord:#8a97a5;--bande:#f1f5f8;--bleu:#1a4e8e}
@media(prefers-color-scheme:dark){:root{--fond:#12181f;--encre:#e9edf1;--doux:#a3afbc;--bord:#6d7b8a;--bande:#1c2630;--bleu:#93bbec}}
body{margin:0;background:var(--fond);color:var(--encre);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:520px;margin:auto;padding:16px;border:1px solid var(--bord);border-radius:10px}
.seg{display:flex;gap:4px;padding:4px;background:var(--bande);border-radius:8px;border:0;margin:0 0 14px}
.seg label{flex:1;cursor:pointer}.seg input{position:absolute;opacity:0}
.seg span{display:block;padding:10px 4px;font-size:15px;white-space:nowrap;text-align:center;border-radius:6px;color:var(--doux);font-weight:600}
.seg input:checked+span{background:var(--fond);color:var(--bleu);box-shadow:0 1px 3px rgba(0,0,0,.25)}
.seg input:focus-visible+span{outline:2px solid var(--bleu)}
label.c{display:block;font-weight:600;margin:0 0 12px}
.c input,.c select{display:block;width:100%;height:46px;margin-top:4px;padding:0 12px;font:inherit;color:inherit;background:var(--fond);border:1px solid var(--bord);border-radius:6px}
.r{padding:14px 16px;background:var(--bande);border-radius:8px}
.r p{margin:0;color:var(--doux);font-size:14px}.r strong{display:block;font-size:32px;line-height:1.25;color:var(--encre)}
.s{margin:10px 0 0;font-size:14px;color:var(--doux)}a{color:var(--bleu)}[hidden]{display:none!important}
</style>
</head>
<body>
<main>
  <fieldset class="seg"><label><input type="radio" name="p" value="sal" checked><span>Salarié</span></label><label><input type="radio" name="p" value="ae"><span>Auto-entrepreneur</span></label></fieldset>
  <label class="c"><span id="lm">Salaire brut par mois (€)</span><input id="m" type="number" inputmode="decimal" min="0" value="2500"></label>
  <label class="c" id="cs">Statut<select id="s"><option value="nc">Non-cadre du privé</option><option value="ca">Cadre du privé</option><option value="fp">Fonctionnaire titulaire</option></select></label>
  <label class="c" id="ca" hidden>Activité<select id="a"><option value="bicCom">Prestations de services</option><option value="bnc">Activité libérale</option><option value="vente">Vente de marchandises</option></select></label>
  <div class="r" aria-live="polite"><p id="t">Net par mois, avant impôt</p><strong id="n"></strong><p id="d"></p></div>
  <p class="s">Barèmes 2027, estimation. <a id="l" href="__BASE__salaire-brut-net/" target="_blank" rel="nofollow noopener">Calcul détaillé sur combien-net.fr</a></p>
</main>
<script>
__JS__
(function(){
  var $=function(i){return document.getElementById(i)},eur=function(v){return Math.round(v).toLocaleString('fr-FR')+' €'};
  var ae=function(){return document.querySelector('[name=p]:checked').value==='ae'};
  function maj(){
    var v=Math.min(1e6,Math.max(0,parseFloat($('m').value)||0)),net;
    $('cs').hidden=ae();$('ca').hidden=!ae();$('lm').textContent=ae()?"Chiffre d'affaires par mois (€)":'Salaire brut par mois (€)';
    if(ae())net=revenuNet({act:$('a').value,ca:v,vl:false,tmi:0,frais:0,acre:''}).net;
    else net=($('s').value==='fp'?salaireTitulaire(v,0.2):salairePrive(v,$('s').value==='ca')).net;
    $('t').textContent=ae()?'Reste par mois, avant impôt et frais':'Net par mois, avant impôt';
    $('n').textContent=eur(net);$('d').textContent=eur(v-net)+' de cotisations, soit '+(v?((v-net)/v*100).toFixed(1).replace('.',','):0)+' %';
    $('l').href='__BASE__'+(ae()?'revenu-net-micro-entrepreneur/':'salaire-brut-net/');
  }
  if(/[?&]profil=ae/.test(location.search))document.querySelector('[value=ae]').checked=true;
  document.addEventListener('input',maj);maj();
})();
</script>
</body>
</html>
"""


def integrer():
    js = (R / "assets/paie.js").read_text(encoding="utf-8") + (R / "assets/micro.js").read_text(encoding="utf-8")
    (R / "widget").mkdir(exist_ok=True)
    (R / "widget/net.html").write_text(WIDGET.replace("__BASE__", BASE).replace("__JS__", js), encoding="utf-8")

    def code(q=""):
        c = f'<iframe src="{BASE}widget/net.html{q}" title="Simulateur de revenu net 2027" width="100%" height="480" style="border:0;max-width:520px" loading="lazy"></iframe>'
        return (f'  <div class="code"><pre><code>{html.escape(c)}</code></pre><button type="button" class="btn" data-copie="{html.escape(c, quote=True)}">Copier le code</button></div>')
    script = """<script>
document.querySelectorAll('[data-copie]').forEach(function(b){var l=b.textContent;b.addEventListener('click',function(){
  var ok=function(){b.textContent='Copié';setTimeout(function(){b.textContent=l},1800)};
  if(navigator.clipboard)navigator.clipboard.writeText(b.getAttribute('data-copie')).then(ok,function(){b.textContent='Sélectionnez le code à la main'});
})});
</script>"""
    page("integrer", "Simulateur brut en net gratuit à intégrer sur votre site", "Ajoutez gratuitement un simulateur de salaire net et de revenu auto-entrepreneur à votre site : un code à copier, barèmes 2027 mis à jour, sans traceur.",
         "Ajoutez le simulateur à votre site", "Gratuit, sans compte et sans publicité. Vos lecteurs calculent leur net sans quitter votre page.",
         section("Aperçu", '  <div><iframe src="../widget/net.html" title="Simulateur de revenu net 2027" width="100%" height="480" style="border:0;max-width:520px" loading="lazy"></iframe></div>')
         + section("Le code à copier", code(), "Collez-le dans un bloc HTML. Sur WordPress : bloc « HTML personnalisé ».")
         + section("Version auto-entrepreneur", code("?profil=ae"), "Le même simulateur, ouvert directement sur le chiffre d'affaires.")
         + section("Ce qu'il faut savoir", '  <ul>\n    <li>Les barèmes se mettent à jour seuls, vous n\'avez rien à refaire.</li>\n    <li>Aucun cookie, aucun traceur. Les montants restent dans le navigateur du lecteur.</li>\n    <li>Il s\'adapte au téléphone et au mode sombre.</li>\n    <li>Un lien mène au calcul détaillé.</li>\n  </ul>',
                   'Vous préférez les chiffres bruts ? <a href="../baremes-2027/">Tous les barèmes 2027 sont à télécharger</a>.'))
    f = R / "integrer/index.html"
    f.write_text(f.read_text(encoding="utf-8").replace("</body>", script + "\n</body>"), encoding="utf-8")


def main():
    baremes()
    integrer()
    sitemap(["baremes-2027/", "integrer/"])
    print("barèmes, CSV et simulateur à intégrer générés")


if __name__ == "__main__":
    main()
