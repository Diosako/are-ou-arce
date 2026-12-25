"""Génère les simulateurs 2027 : salaire brut/net, taux horaire, heures supplémentaires, impôt, cotisations prélevées par les plateformes,
et le guide « Micro-entrepreneur 2027 ».  À relancer avant tools/seo.py."""
import re

import bareme as B
from build_brut_net_pages import BASE, HEAD, HEURES, ROOT, SMIC_H, SMIC_M, SMIC_NET, eur, faq_block, num, pct, write

SP = '<a href="https://www.service-public.gouv.fr/" target="_blank" rel="noopener">Service-Public</a>'
UR = '<a href="https://www.urssaf.fr/" target="_blank" rel="noopener">Urssaf</a>'
CTA = """
<div class="cta">
  <h2>{t}</h2>
  <p>Le Kit 5 Premiers Clients rassemble les messages de prospection et le tableau de suivi pour décrocher vos premières missions en freelance.</p>
  <a class="btn" href="https://bouzidi837.gumroad.com/l/kit-premiers-clients" target="_blank" rel="noopener">Voir le kit</a>
</div>
"""
JS = """var eur=new Intl.NumberFormat('fr-FR',{style:'currency',currency:'EUR',maximumFractionDigits:0});
var eur2=new Intl.NumberFormat('fr-FR',{style:'currency',currency:'EUR'});
var pc=new Intl.NumberFormat('fr-FR',{style:'percent',maximumFractionDigits:1});
function $(id){return document.getElementById(id)}
function val(id){var v=parseFloat(String($(id).value).replace(',','.'));return isFinite(v)&&v>0?v:0}
function put(o){for(var k in o)$(k).textContent=o[k]}
if($('form'))$('form').addEventListener('submit',function(e){e.preventDefault()});
"""


def field(id, label, value="", step="any", hint="", mx=""):
    h = f'\n      <span class="hint">{hint}</span>' if hint else ""
    m = f' max="{mx}"' if mx else ""
    return (f'    <div class="field">\n      <label for="{id}">{label}</label>\n'
            f'      <input type="number" id="{id}" min="0"{m} step="{step}" value="{value}" inputmode="decimal">{h}\n    </div>')


def select(id, label, opts, hint=""):
    o = "\n".join(f'        <option value="{v}">{t}</option>' for v, t in opts)
    h = f'\n      <span class="hint">{hint}</span>' if hint else ""
    return f'    <div class="field">\n      <label for="{id}">{label}</label>\n      <select id="{id}">\n{o}\n      </select>{h}\n    </div>'


def check(id, label, on=False):
    return f'    <div class="check">\n      <input type="checkbox" id="{id}"{" checked" if on else ""}>\n      <label for="{id}">{label}</label>\n    </div>'


def tool(titre, champs, t1, t2, rows, note):
    """Formulaire + fiche de calcul. t1/t2 = (titre, id du montant, id de la légende) ; rows = [(id libellé ou texte, id valeur, total ?)]."""
    r = "\n".join(f'      <div class="row{" total" if tot else ""}"><span{l if l.startswith(" id=") else ""}>{"" if l.startswith(" id=") else l}</span><span id="{i}"></span></div>'
                  for l, i, tot in rows)
    return f"""<div class="tool">
  <form class="panel" id="form" autocomplete="off">
    <h2>{titre}</h2>
{chr(10).join(champs)}
  </form>

  <div class="results" aria-live="polite">
    <div class="tiles">
      <div class="tile net">
        <h3>{t1[0]}</h3>
        <div class="big" id="{t1[1]}">–</div>
        <ul><li id="{t1[2]}"></li></ul>
      </div>
      <div class="tile">
        <h3>{t2[0]}</h3>
        <div class="big" id="{t2[1]}">–</div>
        <ul><li id="{t2[2]}"></li></ul>
      </div>
    </div>
    <div class="rows">
{r}
    </div>
    <div class="verdict" id="verdict"></div>
    <p class="note">{note}</p>
  </div>
</div>
"""


def make(slug, title, desc, h1, lead, body, faq, sources, cta, libs=(), script=""):
    rel = "../" * (slug.count("/") + 1)
    h = HEAD.format(title=title, desc=desc, canon=f"{BASE}{slug}/", rel=rel)
    h += f'\n<header>\n  <h1>{h1}</h1>\n  <p class="lead">{lead}</p>\n</header>\n\n{body}\n{faq_block(faq)}\n{CTA.format(t=cta)}'
    h += f'\n<footer>\n  <span>Sources : {sources}.</span>\n  <span>Estimation indicative. Aucune donnée saisie ne quitte votre navigateur.</span>\n</footer>\n</div>\n'
    if script:
        h += "".join(f'<script src="{rel}assets/{l}"></script>\n' for l in libs) + f"<script>\n{JS}{script}\n</script>\n"
    write(slug, h + "</body>\n</html>\n")


# ------------------------------------------------------------------ salaire brut / net
def salaire():
    n25 = B.prive(2500)["net"]
    body = tool("Votre salaire", [
        field("brut", "Salaire brut mensuel (€)", 2500),
        field("netIn", "ou salaire net mensuel avant impôt (€)", hint="Remplissez l'un ou l'autre : l'autre champ se met à jour."),
        select("statut", "Statut", [("nc", "Salarié non-cadre du privé"), ("ca", "Cadre du privé"), ("fp", "Fonctionnaire titulaire")]),
        field("mut", "Votre part de mutuelle et prévoyance (€ par mois)", 0, hint="Elle figure sur votre fiche de paie. Laissez 0 si vous ne la connaissez pas."),
        field("pas", "Taux du prélèvement à la source (%)", 0, hint="Il figure sur votre fiche de paie ou sur impots.gouv.fr. Laissez 0 si vous n'êtes pas imposable.", mx=60),
        select("mois", "Nombre de salaires par an", [("12", "12 mois"), ("13", "13 mois"), ("14", "14 mois")]),
    ], ("Net versé par mois", "verse", "verseAn"), ("Net avant impôt", "net", "taux"), [
        ("Salaire brut", "rBrut", 0), ("Retraite de base", "rRet", 0), (' id="lCompl"', "rCompl", 0), ("CSG et CRDS", "rCsg", 0),
        ("Mutuelle et prévoyance", "rMut", 0), ("Net avant impôt", "rNet", 0), ("Prélèvement à la source", "rPas", 0), ("Net versé sur votre compte", "rVerse", 1)],
        "Cotisations salariales légales 2027. Cas particuliers non pris en compte : Alsace-Moselle, apprentis, contractuels de la fonction publique, temps partiel cotisé à temps plein.")
    lignes = [("Retraite de base plafonnée", "6,90 %", "brut jusqu'à 4 075 €"), ("Retraite de base déplafonnée", "0,40 %", "tout le brut"),
              ("Agirc-Arrco et CEG, tranche 1", "4,01 %", "brut jusqu'à 4 075 €"), ("Agirc-Arrco et CEG, tranche 2", "9,72 %", "brut au-delà de 4 075 €"),
              ("CET", "0,14 %", "tout le brut, si le salaire dépasse 4 075 €"), ("CSG et CRDS", "9,70 %", "98,25 % du brut"), ("Apec (cadres)", "0,024 %", "tout le brut")]
    ex = "\n".join(f'    <div class="row"><a href="../brut-net/{b}-euros/">{eur(b)} brut</a><span>{eur(B.prive(b)["net"])} net</span></div>' for b in (1800, 2000, 2200, 2500, 3000, 3500, 4000, 5000))
    body += f"""
<section>
  <h2>Comment passer du brut au net en 2027 ?</h2>
  <p>Le net avant impôt correspond au brut moins les cotisations salariales. Voici les taux légaux appliqués à un salarié du privé en 2027 :</p>
  <div class="table-wrap">
  <table class="answer-table">
    <thead><tr><th>Cotisation</th><th>Taux salarié</th><th>Calculée sur</th></tr></thead>
    <tbody>
{chr(10).join(f"      <tr><td>{a}</td><td>{t}</td><td>{s}</td></tr>" for a, t, s in lignes)}
    </tbody>
  </table>
  </div>
  <p>Le montant de 4 075 € est le plafond mensuel de la Sécurité sociale au 1er janvier 2027 (4 005 € en 2026). La part salariale de la mutuelle et de la prévoyance s'ajoute à ces lignes, selon votre contrat. Un fonctionnaire titulaire verse 11,10 % de son traitement pour sa pension et 5 % sur ses primes, en plus de la CSG et de la CRDS.</p>
</section>

<section>
  <h2>Exemples de salaires brut en net</h2>
  <div class="rows">
{ex}
  </div>
  <p><a href="../brut-net/">Voir tout le tableau</a>, <a href="../taux-horaire-brut-net/">partir d'un taux horaire</a> ou <a href="../heures-supplementaires-net/">calculer vos heures supplémentaires</a>.</p>
</section>
"""
    faq = [("Quel est le net pour 2 000 € brut en 2027 ?", f"{eur(B.prive(2000)['net'])} net avant impôt après les cotisations légales, hors mutuelle. Si votre part de mutuelle est de 30 €, il reste {eur(B.prive(2000)['net'] - 30)}."),
           ("Un cadre touche-t-il moins de net pour le même brut ?", f"Presque pas sur les cotisations légales : la seule ligne en plus est l'Apec, soit 0,024 % du brut. Sur {eur(3000)} brut, l'écart est de {eur(B.prive(3000)['net'] - B.prive(3000, True)['net'], True)} par mois. La différence vient surtout des contrats de prévoyance et de mutuelle."),
           ("Quelle différence entre net avant impôt, net imposable et net versé ?", "Le net avant impôt est ce qui reste après les cotisations. Le net imposable est un peu plus élevé, car une partie de la CSG et la CRDS ne sont pas déductibles : c'est sur lui que se calcule l'impôt. Le net versé est ce qui arrive sur votre compte après le prélèvement à la source."),
           ("Mon net baisse-t-il en janvier 2027 ?", "Le plafond de la Sécurité sociale passe de 4 005 € à 4 075 €. En dessous de 4 005 € brut par mois, cela ne change rien. Au-dessus, le net baisse de moins d'un euro par mois.")]
    script = """var last='brut';
function fic(b){var s=$('statut').value;return s==='fp'?salaireTitulaire(b,0.2):salairePrive(b,s==='ca')}
function render(){
  var mut=val('mut'),pas=Math.min(val('pas'),60)/100,mois=parseInt($('mois').value,10);
  var brut=last==='net'?(val('netIn')?brutDepuisNet(val('netIn')+mut,fic):0):val('brut');
  var r=fic(brut),net=Math.max(0,r.net-mut),impot=Math.max(0,r.imposable-mut)*pas,verse=net-impot;
  if(last==='net')$('brut').value=brut?Math.round(brut):'';else $('netIn').value=brut?Math.round(net):'';
  put({verse:eur.format(verse),verseAn:eur.format(verse*mois)+' par an sur '+mois+' mois',net:eur.format(net),taux:'Cotisations légales : '+(brut?pc.format(r.total/brut):'0 %')+' du brut',
    lCompl:$('statut').value==='fp'?'Retraite additionnelle sur les primes':$('statut').value==='ca'?'Retraite complémentaire et Apec':'Retraite complémentaire',
    rBrut:eur2.format(brut),rRet:'− '+eur2.format(r.retraite),rCompl:'− '+eur2.format(r.compl+r.apec),rCsg:'− '+eur2.format(r.csg),rMut:'− '+eur2.format(mut),
    rNet:eur2.format(net),rPas:'− '+eur2.format(impot),rVerse:eur2.format(verse)});
  var ca=net*mois/12/0.77;
  $('verdict').innerHTML='En micro-entreprise de services, il faudrait facturer environ <strong>'+eur.format(ca)+' par mois</strong> pour toucher le même net avant impôt, sans congés payés ni chômage. <a href="../revenu-net-micro-entrepreneur/">Vérifier avec le simulateur micro-entrepreneur</a>.'+($('statut').value==='fp'?' Pour un fonctionnaire, le calcul suppose que les primes représentent 20 % du brut.':'');
}
$('brut').addEventListener('input',function(){last='brut';render()});
$('netIn').addEventListener('input',function(){last='net';render()});
['statut','mut','pas','mois'].forEach(function(id){$(id).addEventListener('input',render)});
render();"""
    make("salaire-brut-net", "Salaire brut en net 2027 : simulateur ligne par ligne",
         f"Convertissez votre salaire brut en net 2027 avec le détail des cotisations, votre mutuelle et le prélèvement à la source. 2 500 € brut = {eur(n25)} net.",
         "Salaire brut en net : combien vous touchez vraiment ?",
         "Entrez votre salaire brut ou votre salaire net. Le simulateur calcule chaque cotisation au taux légal 2027, retire votre mutuelle et le prélèvement à la source.",
         body, faq, f"{UR}, {SP}, <a href=\"https://www.agirc-arrco.fr/\" target=\"_blank\" rel=\"noopener\">Agirc-Arrco</a>. Taux 2027", "Vous pensez à vous lancer en freelance ?", ("paie.js",), script)


# ------------------------------------------------------------------ taux horaire
def horaire():
    taux = [SMIC_H, 13, 13.5, 14, 14.5, 15, 16, 17, 18, 19, 20, 22, 25, 30, 35, 40]
    rows = "\n".join(f'      <tr><td>{eur(t, True)}</td><td>{eur(B.prive(t * HEURES)["net"] / HEURES, True)}</td><td>{eur(t * HEURES)}</td><td>{eur(B.prive(t * HEURES)["net"])}</td></tr>' for t in taux)
    n15 = B.prive(15 * HEURES)["net"]
    body = tool("Votre taux", [
        field("taux", "Taux horaire (€)", 15), select("sens", "Ce taux est", [("brut", "brut"), ("net", "net")]),
        field("heures", "Heures par semaine", 35, mx=48, hint="Au-delà de 35 h, les heures supplémentaires sont comptées (25 %, puis 50 % après 43 h)."),
    ], ("Net par mois", "net", "netAn"), ("Taux horaire net", "th", "thB"), [
        ("Heures payées par mois", "rH", 0), ("Brut mensuel", "rBrut", 0), ("dont heures supplémentaires", "rHs", 0), ("Cotisations salariales", "rCot", 0), ("Net avant impôt", "rNet", 1)],
        "Salarié du privé, cotisations légales 2027, hors mutuelle, primes et congés payés versés en plus (CDD, intérim).")
    body += f"""
<section>
  <h2>Taux horaire brut en net : le tableau 2027</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Pour 35 heures par semaine, avant impôt et hors mutuelle</caption>
    <thead><tr><th>Brut de l'heure</th><th>Net de l'heure</th><th>Brut par mois</th><th>Net par mois</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
  <p>Le premier taux est celui du <a href="../smic-net/">SMIC</a> au 1er janvier 2027.</p>
</section>

<section>
  <h2>La méthode de calcul</h2>
  <p>Un temps plein de 35 heures compte 151,67 heures par mois (35 × 52 ÷ 12). Multipliez votre taux horaire brut par ce nombre pour obtenir le brut mensuel. Retirez ensuite les cotisations salariales, soit {pct(B.prive(2000)["total"] / 2000)} du brut tant que le salaire ne dépasse pas 4 075 € par mois. En une seule opération : <strong>net horaire = brut horaire × {num(B.prive(2000)["net"] / 2000, 4)}</strong>.</p>
  <p>En CDD ou en intérim, l'indemnité de fin de mission et l'indemnité de congés payés s'ajoutent au salaire. Votre net réel est donc plus élevé que celui du tableau.</p>
</section>
"""
    faq = [("Combien font 15 € brut de l'heure en net ?", f"{eur(n15 / HEURES, True)} net de l'heure, soit {eur(n15)} net par mois pour 35 heures par semaine, avant impôt et hors mutuelle."),
           ("Combien font 13 € brut de l'heure par mois ?", f"{eur(13 * HEURES)} brut et {eur(B.prive(13 * HEURES)['net'])} net par mois pour 35 heures par semaine."),
           ("Quel taux horaire pour gagner 2 000 € net par mois ?", f"Environ {eur(2000 / (B.prive(2000)['net'] / 2000) / HEURES, True)} brut de l'heure pour 35 heures par semaine."),
           ("Le taux horaire d'un freelance se calcule-t-il de la même façon ?", "Non. Un freelance paie ses cotisations et ses congés lui-même, et ne facture pas toutes ses heures. Utilisez plutôt le calcul du taux horaire freelance.")]
    script = """function render(){
  var t=val('taux'),h=Math.min(val('heures'),48),k=52/12;
  if($('sens').value==='net'&&t){t=brutDepuisNet(t*PAIE.h35,function(b){return salairePrive(b,false)})/PAIE.h35}
  var base=t*Math.min(h,35)*k,r=salairePrive(base,false),h25=Math.max(0,Math.min(h,43)-35)*k,h50=Math.max(0,h-43)*k,hs=heuresSup(t,h25,h50);
  var brut=base+hs.brut,net=r.net+hs.net,hm=h*k,thn=t?salairePrive(t*PAIE.h35,false).net/PAIE.h35:0;
  put({net:eur.format(net),netAn:eur.format(net*12)+' par an',th:eur2.format(thn),thB:eur2.format(t)+' brut de l\\'heure',
    rH:hm.toLocaleString('fr-FR',{maximumFractionDigits:2})+' h',rBrut:eur2.format(brut),rHs:eur2.format(hs.brut),rCot:'− '+eur2.format(brut-net),rNet:eur2.format(net)});
  $('verdict').textContent=t&&t<PAIE.smicH-0.005?'Attention : ce taux est inférieur au SMIC ('+eur2.format(PAIE.smicH)+' brut de l\\'heure).':'';
  $('verdict').className='verdict'+(t&&t<PAIE.smicH-0.005?' warn':'');
}
$('form').addEventListener('input',render);render();"""
    make("taux-horaire-brut-net", "Taux horaire brut en net 2027 : calcul et tableau",
         f"Taux horaire brut en net 2027 : 15 € brut de l'heure = {eur(n15 / HEURES, True)} net, soit {eur(n15)} net par mois à 35 h. Simulateur et tableau du SMIC à 40 €.",
         "Taux horaire brut en net : combien par heure et par mois ?",
         "Entrez un taux horaire brut ou net et vos heures par semaine. Le simulateur donne le net de l'heure et le net du mois, heures supplémentaires comprises.",
         body, faq, f"{UR}, {SP}. Taux 2027", "Vous préférez fixer votre propre tarif ?", ("paie.js",), script)


# ------------------------------------------------------------------ heures supplémentaires
def heures():
    b8, n8 = B.heures_sup(15, 8)
    lignes = "\n".join(f'      <tr><td>{eur(t, True)}</td><td>{eur(B.heures_sup(t, 1)[0], True)}</td><td>{eur(B.heures_sup(t, 1)[1], True)}</td><td>{eur(B.heures_sup(t, 0, 1)[1], True)}</td></tr>'
                       for t in (SMIC_H, 13, 14, 15, 16, 18, 20, 25))
    body = tool("Vos heures", [
        field("taux", "Taux horaire brut (€)", 15, hint="Salaire brut mensuel divisé par 151,67 pour un temps plein."),
        field("h25", "Heures majorées à 25 % dans le mois", 8, hint="De la 36e à la 43e heure de la semaine."),
        field("h50", "Heures majorées à 50 % dans le mois", 0, hint="À partir de la 44e heure de la semaine."),
        select("tmi", "Votre tranche d'imposition", [("0", "0 % (non imposable)"), ("0.11", "11 %"), ("0.3", "30 %"), ("0.41", "41 %"), ("0.45", "45 %")], "Sert à estimer l'impôt économisé."),
    ], ("Net en plus sur la paie", "net", "netAn"), ("Net par heure", "th", "thB"), [
        ("Heures majorées à 25 %", "r25", 0), ("Heures majorées à 50 %", "r50", 0), ("CSG et CRDS", "rCsg", 0), ("Cotisations retraite", "rRet", 0), ("Impôt économisé", "rImp", 0), ("Net en plus", "rNet", 1)],
        "Majorations légales de 25 % et 50 %. Un accord d'entreprise peut prévoir un autre taux, d'au moins 10 %. Salaire sous 4 075 € brut par mois.")
    body += f"""
<section>
  <h2>Ce que rapporte une heure supplémentaire</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Pour une heure supplémentaire, montants 2027</caption>
    <thead><tr><th>Taux horaire brut</th><th>Brut à 25 %</th><th>Net à 25 %</th><th>Net à 50 %</th></tr></thead>
    <tbody>
{lignes}
    </tbody>
  </table>
  </div>
</section>

<section>
  <h2>Pourquoi le net est plus élevé que sur une heure normale</h2>
  <p>Trois avantages se cumulent. L'heure est majorée de 25 % ou 50 %. Une réduction pouvant atteindre 11,31 % efface les cotisations de retraite, et il ne reste que la CSG et la CRDS, soit environ 9,5 % du brut. Enfin, ces heures sont exonérées d'impôt sur le revenu jusqu'à 7 500 € nets par an.</p>
  <p>Conséquence : une heure supplémentaire à 25 % rapporte environ 43 % de net de plus qu'une heure normale. Les heures exonérées comptent toujours dans votre revenu fiscal de référence.</p>
</section>
"""
    ratio = B.heures_sup(15, 1)[1] / (B.prive(2000)["net"] / 2000 * 15)
    assert 1.42 < ratio < 1.44, ratio
    faq = [("Combien rapportent 8 heures supplémentaires à 15 € brut ?", f"{eur(b8, True)} brut et {eur(n8, True)} net avec une majoration de 25 %, sans impôt dans la limite de 7 500 € nets par an."),
           ("Les heures supplémentaires sont-elles imposables en 2027 ?", "Non, jusqu'à 7 500 € nets par an et par salarié. Au-delà, elles sont imposées comme le reste du salaire. Elles apparaissent quand même sur la déclaration de revenus."),
           ("À partir de quand passe-t-on de 25 % à 50 % ?", "Les 8 premières heures au-delà de 35 heures par semaine, de la 36e à la 43e, sont majorées de 25 %. Les suivantes le sont de 50 %, sauf accord d'entreprise ou de branche différent."),
           ("Combien gagne-t-on au SMIC pour 39 heures ?", f"Environ {eur(SMIC_NET + B.heures_sup(SMIC_H, 4 * 52 / 12)[1])} net par mois en 2027, contre {eur(SMIC_NET)} pour 35 heures.")]
    script = """function render(){
  var t=val('taux'),a=val('h25'),b=val('h50'),r=heuresSup(t,a,b),h=a+b,tmi=parseFloat($('tmi').value),an=r.net*12;
  var imp=r.brut*(1-0.9825*PAIE.csgD)*0.9*tmi;
  put({net:eur2.format(r.net),netAn:eur.format(an)+' par an si vous en faites autant chaque mois',th:eur2.format(h?r.net/h:0),thB:h?'contre '+eur2.format(salairePrive(t*PAIE.h35,false).net/PAIE.h35)+' pour une heure normale':'',
    r25:eur2.format(t*a*1.25),r50:eur2.format(t*b*1.5),rCsg:'− '+eur2.format(r.brut-r.net),rRet:eur2.format(0),rImp:eur2.format(imp),rNet:eur2.format(r.net)});
  $('verdict').textContent=an>7500?'À ce rythme, vous dépassez 7 500 € nets sur l\\'année : le surplus devient imposable.':'À ce rythme, vous restez sous la limite de 7 500 € nets par an : ces heures ne sont pas imposées.';
}
$('form').addEventListener('input',render);render();"""
    make("heures-supplementaires-net", "Heures supplémentaires : calcul du net en 2027",
         f"Calculez le net de vos heures supplémentaires en 2027 : majoration 25 % et 50 %, réduction de cotisations et exonération d'impôt. 8 h à 15 € = {eur(n8)} net.",
         "Heures supplémentaires : combien en net ?",
         "Entrez votre taux horaire et vos heures du mois. Le simulateur applique la majoration, la réduction de cotisations et l'exonération d'impôt.",
         body, faq, f"{UR}, {SP}, article 81 quater du Code général des impôts", "Des heures en plus, ou des clients à vous ?", ("paie.js",), script)


# ------------------------------------------------------------------ impôt 2027
def impot():
    def ligne(r):
        return f'      <tr><td>{eur(r)}</td><td>{eur(B.impot(r)["net"])}</td><td>{eur(B.impot(r, True)["net"])}</td><td>{eur(B.impot(r, True, 2)["net"])}</td></tr>'
    rows = "\n".join(ligne(r) for r in (15000, 18000, 20000, 25000, 30000, 35000, 40000, 50000, 60000, 80000, 100000))
    body = tool("Votre foyer", [
        select("mode", "Vous partez de", [("net", "net imposable de l'année (cumul de la fiche de paie)"), ("brut", "salaire brut mensuel"), ("rni", "revenu net imposable (avis d'impôt)")]),
        field("rev", "Votre montant (€)", 24000),
        field("rev2", "Montant du conjoint (€)", 0, hint="Même type de montant. Utilisé seulement si vous êtes mariés ou pacsés."),
        select("sit", "Situation", [("s", "Célibataire, divorcé ou veuf"), ("c", "Marié ou pacsé"), ("p", "Parent isolé (case T)")]),
        select("enf", "Enfants à charge", [(i, str(i)) for i in range(7)]),
    ], ("Impôt 2027 estimé", "imp", "impM"), ("Tranche marginale", "tmi", "parts"), [
        ("Revenu net imposable", "rRni", 0), ("Impôt avant décote", "rBrut", 0), ("Décote", "rDec", 0), ("Impôt sur le revenu", "rImp", 1)],
        "Avant réductions et crédits d'impôt (dons, garde d'enfant, emploi à domicile). Salaires avec la déduction de 10 %, sans son minimum ni son maximum : au-delà d'environ 140 000 € de salaire par personne, l'estimation est trop basse.")
    tr = [("jusqu'à 11 855 €", "0 %"), ("de 11 856 € à 30 230 €", "11 %"), ("de 30 231 € à 86 438 €", "30 %"), ("de 86 439 € à 185 919 €", "41 %"), ("au-delà de 185 919 €", "45 %")]
    body += f"""
<section>
  <h2>Le barème 2027, sur les revenus de 2026</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <thead><tr><th>Revenu imposable par part</th><th>Taux</th></tr></thead>
    <tbody>
{chr(10).join(f"      <tr><td>{a}</td><td>{t}</td></tr>" for a, t in tr)}
    </tbody>
  </table>
  </div>
  <p>Les tranches sont relevées de 2,2 % par rapport à 2026. Ce barème figure dans la loi de finances adoptée le 18 décembre 2026. Au {B.MAJ_TXT}, le Conseil constitutionnel ne s'était pas encore prononcé et la loi n'était pas publiée : les montants restent donc à confirmer.</p>
</section>

<section>
  <h2>Combien d'impôt selon le revenu ?</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Impôt 2027 selon le revenu net imposable du foyer, avant réductions et crédits</caption>
    <thead><tr><th>Revenu net imposable</th><th>Célibataire</th><th>Couple</th><th>Couple, 2 enfants</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
</section>

<section>
  <h2>Comment l'impôt est calculé</h2>
  <ol class="steps">
    <li><strong>Déduction de 10 %.</strong> Elle est retirée d'office des salaires pour vos frais professionnels.</li>
    <li><strong>Division par le nombre de parts.</strong> 1 part pour une personne seule, 2 pour un couple, une demi-part pour chacun des deux premiers enfants, une part à partir du troisième.</li>
    <li><strong>Barème par tranche.</strong> Seule la partie du revenu située dans une tranche est taxée à son taux. Passer dans la tranche à 30 % ne fait pas taxer tout votre revenu à 30 %.</li>
    <li><strong>Plafond du quotient familial.</strong> L'avantage est limité à {eur(1847)} par demi-part liée aux enfants, et à {eur(4356)} pour le premier enfant d'un parent isolé.</li>
    <li><strong>Décote.</strong> Elle réduit les petits impôts : {eur(915)} pour une personne seule ou {eur(1513)} pour un couple, moins 45,25 % de l'impôt.</li>
  </ol>
</section>
"""
    faq = [("À partir de quel revenu paie-t-on l'impôt en 2027 ?", f"Une personne seule sans enfant commence à payer vers {eur(seuil())} de revenu net imposable, soit environ {eur(seuil() / 0.9)} de salaire net imposable sur l'année, grâce à la décote."),
           ("Combien d'impôt pour 2 000 € net par mois ?", f"Avec {eur(24000)} de salaire net imposable sur l'année, une personne seule paie environ {eur(B.impot(21600)['net'])} d'impôt en 2027, soit {eur(B.impot(21600)['net'] / 12)} par mois."),
           ("Le barème 2027 est-il définitif ?", "Il a été adopté par le Parlement le 18 décembre 2026. Il doit encore passer le contrôle du Conseil constitutionnel puis être publié au Journal officiel."),
           ("Et si je suis micro-entrepreneur ?", "Votre revenu imposable correspond au chiffre d'affaires après abattement (71 %, 50 % ou 34 % selon l'activité), sauf si vous avez choisi le versement libératoire. Utilisez le simulateur de revenu net micro-entrepreneur.")]
    script = """function rni(v,m){if(m==='rni')return v;if(m==='brut')v=salairePrive(v,false).imposable*12;return v*0.9}
function render(){
  var m=$('mode').value,c=$('sit').value==='c',e=parseInt($('enf').value,10);
  $('rev2').closest('.field').style.display=c?'':'none';
  var r=rni(val('rev'),m)+(c?rni(val('rev2'),m):0),i=impotRevenu(r,c,e,$('sit').value==='p');
  put({imp:eur.format(i.net),impM:eur.format(i.net/12)+' par mois en moyenne',tmi:Math.round(i.tmi*100)+' %',parts:i.parts.toLocaleString('fr-FR')+(i.parts>=2?' parts':' part'),
    rRni:eur.format(r),rBrut:eur.format(i.brut),rDec:'− '+eur.format(i.decote),rImp:eur.format(i.net)});
  $('verdict').textContent=i.net?'Votre impôt représente '+pc.format(i.net/r)+' de votre revenu net imposable. La tranche de '+Math.round(i.tmi*100)+' % ne s\\'applique qu\\'à la dernière partie de ce revenu.':'Avec ces revenus, votre foyer ne paie pas d\\'impôt sur le revenu.';
}
$('mode').addEventListener('change',function(){$('rev').value={net:24000,brut:2500,rni:21600}[$('mode').value];$('rev2').value=0});
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("impot-2027", "Simulateur impôt 2027 : barème et calcul sur revenus 2026",
         "Estimez votre impôt 2027 sur les revenus 2026 : tranches relevées de 2,2 %, décote, enfants et quotient familial. À partir du net imposable ou du brut.",
         "Impôt 2027 : combien allez-vous payer ?",
         "Entrez vos revenus de 2026 et votre foyer. Le simulateur applique les tranches, la décote et le quotient familial de la loi de finances pour 2027.",
         body, faq, f"loi de finances pour 2027 (texte adopté le 18 décembre 2026), {SP}", "Un revenu en plus à côté de votre salaire ?", ("paie.js",), script)


def seuil():
    r = 12000
    while B.impot(r)["net"] == 0:
        r += 10
    return round(r, -2)


# ------------------------------------------------------------------ plateformes
def plateformes():
    def retenue(ca, com, t):
        return ca * (1 - com) - ca * t
    body = tool("Votre mois sur la plateforme", [
        field("ca", "Prestations payées par vos clients sur la plateforme (€)", 1000, hint="Montant avant la commission de la plateforme."),
        field("com", "Commission de la plateforme (%)", 10, mx=60, hint="Voir les conditions de votre plateforme."),
        select("act", "Type d'activité", [("bnc", "Activité libérale (BNC) : 25,6 %"), ("bicCom", "Services commerciaux (BIC) : 21,2 %"), ("bicArt", "Services artisanaux (BIC) : 21,2 %"), ("cipav", "Profession libérale Cipav : 23,2 %"), ("vente", "Vente de marchandises : 12,3 %")]),
        select("acre", "ACRE (première année)", [("aucune", "Pas d'ACRE"), ("apres", "Création depuis le 1er juillet 2026 : − 25 %"), ("avant", "Création avant le 1er juillet 2026 : − 50 %")]),
        check("vl", "J'ai opté pour le versement libératoire de l'impôt"),
        field("direct", "Chiffre d'affaires avec vos clients en direct (€)", 0, hint="Payé sans passer par la plateforme."),
    ], ("Virement de la plateforme", "vir", "virS"), ("Prélevé pour l'Urssaf", "pre", "preT"), [
        ("Payé par les clients sur la plateforme", "rCa", 0), ("Commission de la plateforme", "rCom", 0), ("Cotisations et formation", "rCot", 0), ("Versement libératoire", "rVl", 0),
        ("Virement reçu", "rVir", 1), ("Clients en direct : à déclarer vous-même", "rDir", 0), ("Clients en direct : à payer à l'Urssaf", "rDirU", 0)],
        "Les cotisations se calculent sur le montant payé par le client, commission comprise. Taxe pour frais de chambre consulaire non comptée.")
    body += f"""
<section>
  <h2>Ce qui change au 1er janvier 2027</h2>
  <p>Jusqu'ici, la plateforme vous versait votre argent et vous payiez vos cotisations après votre déclaration à l'Urssaf. À partir du 1er janvier 2027, toute plateforme qui encaisse le paiement de vos clients doit retenir vos cotisations, les verser à l'Urssaf et déclarer votre chiffre d'affaires chaque mois.</p>
  <p>Vous ne payez pas plus : les taux restent les mêmes. Votre virement baisse, mais vous n'avez plus à mettre cet argent de côté. Sept plateformes volontaires, dont Uber Eats et Wecasa, appliquent déjà ce système depuis le 1er octobre 2026. Malt a prévenu ses freelances qu'elle l'appliquerait en janvier.</p>
</section>

<section>
  <h2>Exemple : 1 000 € de prestations, 10 % de commission</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <caption>Virement reçu, sans ACRE</caption>
    <thead><tr><th>Activité</th><th>Commission</th><th>Prélevé pour l'Urssaf</th><th>Virement</th></tr></thead>
    <tbody>
      <tr><td>Libéral (BNC)</td><td>100 €</td><td>258 €</td><td>{eur(retenue(1000, .1, .258))}</td></tr>
      <tr><td>Libéral avec versement libératoire</td><td>100 €</td><td>280 €</td><td>{eur(retenue(1000, .1, .28))}</td></tr>
      <tr><td>Services commerciaux (BIC)</td><td>100 €</td><td>213 €</td><td>{eur(retenue(1000, .1, .213))}</td></tr>
      <tr><td>Services avec versement libératoire</td><td>100 €</td><td>230 €</td><td>{eur(retenue(1000, .1, .23))}</td></tr>
    </tbody>
  </table>
  </div>
  <p>La commission n'est pas déductible : vous cotisez sur 1 000 €, même si vous n'en touchez que 900 avant prélèvement. Tenez-en compte quand vous fixez vos prix, avec le <a href="../tarif-journalier-freelance/">calculateur de tarif journalier</a>.</p>
</section>

<section>
  <h2>Ce que vous devez encore faire</h2>
  <ol class="steps">
    <li><strong>Donner votre SIRET à la plateforme.</strong> Elle en a besoin pour déclarer vos revenus.</li>
    <li><strong>Déclarer vos clients en direct.</strong> Ce qui ne passe pas par une plateforme reste à déclarer et à payer à l'Urssaf, comme avant.</li>
    <li><strong>Ne pas déclarer deux fois.</strong> Le chiffre d'affaires déjà déclaré par la plateforme ne doit pas être ajouté à votre déclaration.</li>
    <li><strong>Déclarer 0 € un mois vide.</strong> Si vous n'avez rien gagné sur la plateforme ni ailleurs, la déclaration à zéro reste à faire.</li>
    <li><strong>Finir l'année 2026.</strong> Le chiffre d'affaires encaissé avant le premier prélèvement se déclare de la façon habituelle.</li>
    <li><strong>Surveiller vos plafonds.</strong> Tout compte ensemble : plateformes et clients en direct, pour <a href="../plafond-auto-entrepreneur/">le plafond de {eur(83600)}</a> en services et <a href="../seuil-tva-auto-entrepreneur/">le seuil de TVA de {eur(37500)}</a>.</li>
  </ol>
</section>
"""
    faq = [("Quelles plateformes prélèvent les cotisations en 2027 ?", "Celles qui encaissent l'argent de vos clients avant de vous le reverser : livraison, services à domicile, missions freelance, par exemple. Un site qui vous met seulement en relation, avec un client qui vous paie directement, n'a rien à prélever."),
           ("Les cotisations sont-elles calculées avant ou après la commission ?", "Avant. La base est le montant payé par le client, commission comprise. Sur 1 000 € payés par le client, vous cotisez sur 1 000 €."),
           ("L'ACRE est-elle prise en compte ?", "Oui. L'Urssaf transmet chaque mois à la plateforme le taux qui vous correspond, avec l'ACRE et le versement libératoire si vous les avez."),
           ("L'impôt est-il aussi prélevé par la plateforme ?", "Seulement si vous avez choisi le versement libératoire. Sinon, vous déclarez votre chiffre d'affaires avec vos revenus, comme avant.")]
    script = """function render(){
  var ca=val('ca'),com=ca*Math.min(val('com'),60)/100,a=MICRO.activites[$('act').value],c=tauxCotis($('act').value,$('acre').value)+a.cfp,v=$('vl').checked?a.vl:0,d=val('direct');
  var vir=ca-com-ca*c-ca*v;
  put({vir:eur2.format(vir),virS:ca?pc.format(vir/ca)+' de ce que paie le client':'',pre:eur2.format(ca*(c+v)),preT:pc.format(c+v)+' du montant payé par le client',
    rCa:eur2.format(ca),rCom:'− '+eur2.format(com),rCot:'− '+eur2.format(ca*c),rVl:'− '+eur2.format(ca*v),rVir:eur2.format(vir),rDir:eur2.format(d),rDirU:eur2.format(d*(c+v))});
  var an=(ca+d)*12;
  $('verdict').className='verdict'+(an>a.plafond?' warn':'');
  $('verdict').textContent=an>a.plafond?'À ce rythme, votre chiffre d\\'affaires total ('+eur.format(an)+' par an) dépasse le plafond de '+eur.format(a.plafond)+'.':'Au total ce mois-ci, plateforme et clients en direct : '+eur2.format(vir+d-d*(c+v))+' net, commission et Urssaf retirées.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("cotisations-plateformes-2027", "Cotisations prélevées par les plateformes 2027 : simulateur",
         "Micro-entrepreneur sur Malt, Uber Eats ou une autre plateforme : calculez le virement que vous recevrez en 2027, une fois commission et Urssaf retirées.",
         "Plateformes 2027 : combien vont-elles vous verser ?",
         "Au 1er janvier 2027, les plateformes retiennent vos cotisations Urssaf avant de vous payer. Entrez vos chiffres pour voir le montant du virement.",
         body, faq, '<a href="https://www.urssaf.fr/accueil/tiers-declarant/plateforme-numerique.html" target="_blank" rel="noopener">Urssaf, plateformes numériques</a>, <a href="https://entreprendre.service-public.gouv.fr/" target="_blank" rel="noopener">Service-Public Entreprendre</a>',
         "Moins dépendre des plateformes, c'est trouver ses clients.", ("micro.js",), script)


# ------------------------------------------------------------------ guide micro 2027
def guide():
    body = f"""<section>
  <h2>En bref</h2>
  <div class="table-wrap">
  <table class="answer-table">
    <thead><tr><th>Sujet</th><th>En 2027</th></tr></thead>
    <tbody>
      <tr><td>Cotisations</td><td>Inchangées : 12,3 %, 21,2 %, 25,6 %</td></tr>
      <tr><td>Plafonds de chiffre d'affaires</td><td>Inchangés : {eur(203100)} et {eur(83600)}</td></tr>
      <tr><td>Seuils de TVA</td><td>Inchangés : {eur(85000)} et {eur(37500)}</td></tr>
      <tr><td>Plateformes</td><td>Cotisations prélevées à la source</td></tr>
      <tr><td>Mention sur les factures</td><td>Nouvelle référence de TVA</td></tr>
      <tr><td>Factures électroniques</td><td>Émission au 1er septembre 2027</td></tr>
    </tbody>
  </table>
  </div>
</section>

<section>
  <h2>Votre net ne change pas</h2>
  <p>Les taux de cotisations restent ceux de 2026 : 12,3 % pour la vente, 21,2 % pour les prestations de services BIC, 25,6 % pour les activités libérales et 23,2 % pour les professions de la Cipav. Pour {eur(2000)} encaissés dans le mois, il reste toujours {eur(2000 * .742)} en libéral, {eur(2000 * .787)} en services et {eur(2000 * .876)} en vente, avant impôt et avant vos frais.</p>
  <p>Vous créez votre activité ? <a href="../acre-auto-entrepreneur/">L'ACRE</a> réduit vos cotisations de 25 % la première année, et <a href="../plafond-auto-entrepreneur/">votre plafond</a> se calcule au prorata.</p>
  <p><a href="../revenu-net-micro-entrepreneur/">Calculer votre revenu net</a> ou <a href="../net/">voir les tableaux par chiffre d'affaires</a>.</p>
</section>

<section>
  <h2>Les plateformes prélèvent vos cotisations</h2>
  <p>À partir du 1er janvier 2027, une plateforme qui encaisse l'argent de vos clients retient vos cotisations avant de vous payer et déclare ce chiffre d'affaires à l'Urssaf. Vos clients en direct restent à déclarer vous-même. Le virement baisse, mais vous n'avez plus de cotisations à payer ensuite sur cette somme.</p>
  <p><a href="../cotisations-plateformes-2027/">Calculer le virement de votre plateforme</a>, avec une page dédiée pour <a href="../uber-eats-urssaf-2027/">les livreurs Uber Eats</a> et une pour <a href="../malt-urssaf-2027/">les freelances sur Malt</a>.</p>
</section>

<section>
  <h2>Une nouvelle mention sur vos factures</h2>
  <p>Si vous ne facturez pas la TVA, la mention devient <strong>« TVA non applicable, art. L. 233-3 du CIBS »</strong> à partir du 1er janvier 2027. L'ancienne, « art. 293 B du CGI », reste acceptée jusqu'au 30 juin 2028. Seule la référence de l'article change, pas les règles.</p>
  <p>Changez-la dès maintenant dans vos modèles de devis et de factures. Un logiciel de facturation devrait la mettre à jour, vérifiez-le sur votre première facture de janvier.</p>
  <p><a href="../tva-non-applicable-cibs/">Copier la nouvelle mention et éviter le mauvais numéro d'article</a>, ou <a href="../facture-auto-entrepreneur/">créer une facture gratuite</a> qui l'ajoute toute seule.</p>
</section>

<section>
  <h2>TVA : la date à surveiller</h2>
  <p>Si votre chiffre d'affaires 2026 dépasse {eur(37500)} en services ou {eur(85000)} en vente, sans dépasser {eur(41250)} ou {eur(93500)}, vous devez facturer la TVA à partir du 1er janvier 2027. Au-delà de ces seconds seuils, la TVA s'applique dès le jour du dépassement.</p>
  <p>Pour ceux qui facturent déjà la TVA, le régime simplifié disparaît : la déclaration annuelle est remplacée par des déclarations trimestrielles, ou mensuelles si vous le demandez. La dernière déclaration annuelle, pour 2026, est à envoyer au plus tard le 4 mai 2027.</p>
  <p><a href="../seuil-tva-auto-entrepreneur/">Simuler la date à laquelle vous devrez facturer la TVA</a>.</p>
</section>

<section>
  <h2>Facture électronique : septembre 2027</h2>
  <p>Vous devez déjà pouvoir recevoir des factures électroniques depuis le 1er septembre 2026. À partir du 1er septembre 2027, vous devrez aussi envoyer les vôtres à vos clients professionnels par une plateforme agréée. <a href="../facturation-electronique-micro-entrepreneur/">Voir le calendrier et les outils</a>.</p>
</section>

<section>
  <h2>Versement libératoire : le plafond 2027</h2>
  <p>Pour en profiter en 2027, le revenu fiscal de référence de votre foyer ne doit pas dépasser {eur(29579)} par part, soit {eur(59158)} pour un couple et {eur(88737)} pour un couple avec deux enfants. Si votre entreprise existait déjà, la demande devait être faite avant le 30 septembre 2026. <a href="../versement-liberatoire-micro-entreprise/">Savoir si l'option est intéressante pour vous</a>.</p>
</section>
"""
    faq = [("Les cotisations des auto-entrepreneurs augmentent-elles en 2027 ?", "Non. Les taux de 2026 s'appliquent toujours : 12,3 % en vente, 21,2 % en services, 25,6 % en libéral."),
           ("Quel est le plafond de chiffre d'affaires en 2027 ?", f"{eur(83600)} pour les services et les activités libérales, {eur(203100)} pour la vente. Ces plafonds valent pour 2026, 2027 et 2028."),
           ("Quelle mention de TVA mettre sur une facture en 2027 ?", "« TVA non applicable, art. L. 233-3 du CIBS ». L'ancienne mention « art. 293 B du CGI » reste acceptée jusqu'au 30 juin 2028."),
           ("La micro-entreprise disparaît-elle en 2027 ?", "Non. Le régime reste en place, avec les mêmes plafonds et les mêmes taux.")]
    make("micro-entrepreneur-2027", "Micro-entrepreneur 2027 : ce qui change au 1er janvier",
         "Micro-entrepreneur en 2027 : cotisations et plafonds inchangés, prélèvement par les plateformes, nouvelle mention de TVA et facture électronique.",
         "Micro-entrepreneur en 2027 : ce qui change vraiment",
         "Les taux et les plafonds ne bougent pas. Ce qui change au 1er janvier : le paiement par les plateformes, la mention de TVA sur vos factures et les déclarations de TVA.",
         body, faq, '<a href="https://www.urssaf.fr/" target="_blank" rel="noopener">Urssaf</a>, <a href="https://entreprendre.service-public.gouv.fr/" target="_blank" rel="noopener">Service-Public Entreprendre</a>, <a href="https://www.impots.gouv.fr/" target="_blank" rel="noopener">impots.gouv.fr</a>',
         "Votre revenu dépend d'abord de vos clients.")


SLUGS = ["salaire-brut-net/", "taux-horaire-brut-net/", "heures-supplementaires-net/", "impot-2027/", "cotisations-plateformes-2027/", "micro-entrepreneur-2027/"]


def sitemap(slugs):
    """Ajoute ou met à jour ces pages dans sitemap.xml."""
    import os
    smp = os.path.join(ROOT, "sitemap.xml")
    lignes = [l for l in open(smp, encoding="utf-8").read().splitlines() if "<url>" in l and not any(f"{BASE}{s}<" in l for s in slugs)]
    lignes += [f"  <url><loc>{BASE}{s}</loc><lastmod>{B.MAJ}</lastmod></url>" for s in slugs]
    with open(smp, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(lignes) + "\n</urlset>\n")


def main():
    for f in (salaire, horaire, heures, impot, plateformes, guide):
        f()
    sitemap(SLUGS)
    print(len(SLUGS), "simulateurs et guides 2027 générés")


if __name__ == "__main__":
    main()
