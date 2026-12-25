"""Pages micro-entrepreneur : ACRE, plafond de chiffre d'affaires, Uber Eats et Malt face au prélèvement des cotisations.  À relancer avant tools/seo.py."""
import datetime as dt

from build_brut_net_pages import eur, num, pct
from build_outils_2027 import check, field, make, select, sitemap, tool
from build_salaire_pages import rows, section, table

URS = '<a href="https://www.autoentrepreneur.urssaf.fr/" target="_blank" rel="noopener">Urssaf des auto-entrepreneurs</a>'
SPA = '<a href="https://entreprendre.service-public.gouv.fr/vosdroits/F11677" target="_blank" rel="noopener">Service-Public Entreprendre (Acre)</a>'
BPI = '<a href="https://bpifrance-creation.fr/encyclopedie/micro-entreprise-regime-auto-entrepreneur/fiscal-social-comptable/regime-social-du" target="_blank" rel="noopener">Bpifrance Création</a>'
SPE = '<a href="https://entreprendre.service-public.gouv.fr/" target="_blank" rel="noopener">Service-Public Entreprendre</a>'
TNS = '<a href="https://www.urssaf.fr/accueil/tiers-declarant/plateforme-numerique.html" target="_blank" rel="noopener">Urssaf (plateformes numériques)</a>'
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
ACTS = [("bicCom", "Services commerciaux (BIC) : 21,2 %"), ("bicArt", "Services artisanaux (BIC) : 21,2 %"), ("bnc", "Activité libérale (BNC) : 25,6 %"), ("cipav", "Profession libérale Cipav : 23,2 %"), ("vente", "Vente de marchandises : 12,3 %")]
R = lambda x: ('<ol class="steps">\n' + "\n".join(f"    <li>{i}</li>" for i in x) + "\n  </ol>")


def fin_acre(d):
    """Dernier jour du 3e trimestre civil qui suit celui du début d'activité."""
    t = (d.month - 1) // 3 + 4
    a, m = d.year + t // 4, (t % 4) * 3 + 1
    return dt.date(a, m, 1) - dt.timedelta(days=1)


def date_fr(d):
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def acre():
    assert fin_acre(dt.date(2026, 9, 3)) == dt.date(2027, 6, 30) and fin_acre(dt.date(2026, 7, 1)) == dt.date(2027, 6, 30)  # exemples de Service-Public
    ex = [dt.date(2026, 12, 28), dt.date(2027, 1, 1), dt.date(2027, 2, 1), dt.date(2027, 3, 1), dt.date(2027, 3, 25), dt.date(2027, 4, 1), dt.date(2027, 5, 1), dt.date(2027, 6, 1), dt.date(2027, 7, 1)]
    duree = lambda d: round(((fin_acre(d) - d).days + 1) / 30.44, 1)
    body = tool("Votre création", [
        select("act", "Type d'activité", ACTS),
        '    <div class="field">\n      <label for="debut">Date de début d\'activité</label>\n      <input type="date" id="debut" value="2027-01-01">\n      <span class="hint">Celle que vous déclarez lors de l\'immatriculation.</span>\n    </div>',
        field("ca", "Chiffre d'affaires prévu par mois (€)", 2000),
    ], ("Cotisations économisées", "gain", "gainS"), ("Fin de l'ACRE", "fin", "finS"), [
        ("Taux normal", "rT", 0), ("Taux avec l'ACRE", "rA", 0), ("Cotisations par mois sans ACRE", "rS", 0), ("Cotisations par mois avec ACRE", "rM", 0), ("Économie par mois", "rE", 1)],
        "Pour une création depuis le 1er juillet 2026 : réduction de 25 %. La formation professionnelle et le versement libératoire ne sont pas réduits.")
    body += section("Les taux avec l'ACRE en 2027", table("Cotisations sociales sur le chiffre d'affaires encaissé", ["Activité", "Taux normal", "Avec l'ACRE", "Gain pour 1 000 € encaissés"], [[a, pct(t), f"<strong>{pct(x)}</strong>", eur((t - x) * 1000)] for a, t, x in (("Vente de marchandises", .123, .093), ("Services (BIC)", .212, .159), ("Activité libérale (BNC)", .256, .192), ("Profession libérale Cipav", .232, .174))]),
                    "Pour une création depuis le 1er juillet 2026, l'ACRE retire 25 % des cotisations. Avant cette date, elle en retirait la moitié : ceux qui en profitent déjà gardent leur ancien taux jusqu'à la fin de leur période.")
    body += section("Choisissez bien votre date de début", table("L'ACRE s'arrête à la fin du 3e trimestre civil après celui de la création", ["Début d'activité", "Fin de l'ACRE", "Durée"], [[date_fr(d), date_fr(fin_acre(d)), num(duree(d)) + " mois"] for d in ex]),
                    "En démarrant au début d'un trimestre (janvier, avril, juillet ou octobre), vous profitez de 12 mois complets. En démarrant à la fin d'un trimestre, vous perdez presque 3 mois de réduction. Si rien ne presse, attendez le premier jour du trimestre suivant.")
    body += section("Qui a droit à l'ACRE ?", "L'ACRE n'est pas automatique. Il faut être dans l'une de ces situations au moment de la création :",
                    "  " + R(["Vous touchez l'allocation chômage (ARE) ou l'ASP.", "Vous êtes inscrit à France Travail sans être indemnisé, depuis au moins 6 mois sur les 18 derniers.", "Vous touchez le RSA, l'ASS ou la PreParE.", "Vous avez entre 18 et 25 ans, ou moins de 30 ans si vous n'avez pas droit au chômage ou si vous êtes reconnu handicapé.",
                               "Vous créez dans un quartier prioritaire de la ville ou dans une zone France ruralités revitalisation.", "Vous reprenez une entreprise en difficulté dont vous étiez salarié, ou vous êtes sans emploi et avez signé un contrat d'appui au projet d'entreprise (Cape)."]),
                    "Il ne faut pas avoir déjà eu l'ACRE dans les 3 années précédentes pour une autre activité.")
    body += section("Comment la demander", "  " + R(["<strong>Créez votre entreprise</strong> sur le guichet des formalités des entreprises.", "<strong>Téléchargez le justificatif de création.</strong>",
                               "<strong>Envoyez le formulaire à l'Urssaf</strong> par la messagerie de votre compte, avec la preuve de votre situation : notification de droits, attestation RSA, pièce d'identité…", "<strong>Attendez 30 jours.</strong> Sans réponse, l'ACRE est accordée."]),
                    "Vous avez <strong>60 jours</strong> après le début d'activité pour faire la demande. Passé ce délai, elle est perdue.",
                    'Au chômage ? L\'ACRE est aussi la clé de l\'ARCE, le versement de vos droits en capital : <a href="../are-ou-arce/">comparer ARE et ARCE</a>.')
    faq = [("Quel est le taux de l'ACRE en 2027 ?", "25 % de cotisations en moins pour les créations depuis le 1er juillet 2026. En services, le taux passe de 21,2 % à 15,9 % ; en libéral, de 25,6 % à 19,2 % ; en vente, de 12,3 % à 9,3 %."),
           ("Combien de temps dure l'ACRE ?", "Jusqu'à la fin du 3e trimestre civil qui suit celui de la création, soit de 9 à 12 mois. Une création le 1er janvier 2027 donne droit à l'ACRE jusqu'au 31 décembre 2027."),
           ("L'ACRE est-elle automatique ?", "Non. Il faut la demander à l'Urssaf dans les 60 jours qui suivent le début d'activité, avec un justificatif."),
           ("Peut-on cumuler l'ACRE et le versement libératoire ?", "Oui. L'ACRE réduit les cotisations sociales, le versement libératoire concerne l'impôt. Il n'est pas réduit par l'ACRE."),
           ("Peut-on avoir l'ACRE une deuxième fois ?", "Oui, si vous ne l'avez pas eue au cours des 3 dernières années pour une autre création ou reprise d'entreprise, et si vous remplissez encore les conditions.")]
    script = """var MOISN=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
function finAcre(d){var t=Math.floor(d.getUTCMonth()/3)+4;return new Date(Date.UTC(d.getUTCFullYear()+Math.floor(t/4),(t%4)*3,1)-864e5)}
function nom(d){var j=d.getUTCDate();return(j===1?'1er':j)+' '+MOISN[d.getUTCMonth()]+' '+d.getUTCFullYear()}
function render(){
  var a=MICRO.activites[$('act').value],ca=val('ca'),d=new Date(($('debut').value||'2027-01-01')+'T00:00:00Z');if(isNaN(d))return;
  var f=finAcre(d),mois=((f-d)/864e5+1)/30.4375,avant=d<Date.UTC(2026,6,1),x=a.acre[avant?'avant':'apres'],e=ca*(a.cotis-x);
  put({gain:eur.format(e*mois),gainS:'sur '+mois.toLocaleString('fr-FR',{maximumFractionDigits:1})+' mois',fin:nom(f),finS:avant?($('act').value==='cipav'?'taux réduit':'réduction de 50 %'):'réduction de 25 %',rT:pc.format(a.cotis),rA:pc.format(x),rS:eur2.format(ca*a.cotis),rM:eur2.format(ca*x),rE:eur2.format(e)});
  var t=Math.floor(d.getUTCMonth()/3),s=new Date(Date.UTC(d.getUTCFullYear(),t*3+3,1)),jours=Math.round((s-d)/864e5),m2=((finAcre(s)-s)/864e5+1)/30.4375;
  $('verdict').textContent=jours<=45?'En démarrant le '+nom(s)+', '+(jours>1?jours+' jours':'un jour')+' plus tard, vous auriez '+m2.toLocaleString('fr-FR',{maximumFractionDigits:0})+' mois d\\'ACRE au lieu de '+mois.toLocaleString('fr-FR',{maximumFractionDigits:1})+', soit '+eur.format(e*(m2-mois))+' de cotisations en moins.':mois>11.9?'Bon choix : en début de trimestre, vous profitez de l\\'ACRE pendant 12 mois complets.':'';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("acre-auto-entrepreneur", "ACRE 2027 auto-entrepreneur : taux, durée et calcul du gain", "ACRE en 2027 : 25 % de cotisations en moins, taux de 15,9 % en services et 19,2 % en libéral. Calculez votre économie et la meilleure date de création.",
         "ACRE 2027 : combien allez-vous économiser ?", "L'ACRE réduit de 25 % vos cotisations la première année. Entrez votre activité et votre date de début : le simulateur donne l'économie et la date de fin.",
         body, faq, f"{SPA}, {BPI} (taux)", "La première année, tout se joue sur les clients.", ("micro.js",), script)


def plafond():
    p = lambda m, x: x * ((dt.date(2027, 12, 31) - dt.date(2027, m, 1)).days + 1) / 365
    body = tool("Votre activité", [
        select("act", "Type d'activité", [("s", "Services ou activité libérale"), ("v", "Vente de marchandises, restauration"), ("m", "Mixte : vente et services")]),
        select("creation", "Début d'activité", [("0", "Avant 2027")] + [(str(i), "1er " + n + " 2027") for i, n in enumerate(MOIS, 1)]),
        field("ca", "Déjà encaissé cette année, au total (€)", 5000), field("serv", "dont services (€)", 2000, hint="Seulement pour une activité mixte."),
        select("mois", "Mois en cours", [(str(i), n) for i, n in enumerate(MOIS, 1)], "Compris dans ce qui reste à encaisser."),
    ], ("Votre plafond pour l'année", "plaf", "plafS"), ("Reste à encaisser", "reste", "resteS"), [
        ("Plafond annuel", "rA", 0), ("Plafond de l'année, au prorata", "rP", 0), ("Déjà encaissé", "rC", 0), ("Part du plafond utilisée", "rU", 0), ("Reste possible par mois", "rM", 1)],
        "Montants encaissés, hors TVA. Le plafond des services s'applique aussi à la part de services d'une activité mixte.")
    body += section("Plafonds de la micro-entreprise en 2027", table("Chiffre d'affaires encaissé sur l'année, hors TVA", ["Activité", "Plafond annuel", "Soit par mois"], [["Vente de marchandises, restauration, hôtellerie", eur(203100), eur(203100 / 12)], ["Services et activités libérales", eur(83600), eur(83600 / 12)], ["Activité mixte", eur(203100), f"dont {eur(83600)} de services"]]),
                    "Ces plafonds valent pour 2026, 2027 et 2028. Ils ont été relevés le 1er janvier 2026 : auparavant, ils étaient de 188 700 € et 77 700 €. Les locations de meublés de tourisme ont leurs propres plafonds, plus bas.")
    body += section("La première année : le calcul au prorata", table("Plafond selon la date de création en 2027", ["Début d'activité", "Services", "Vente"], [["1er " + MOIS[m - 1], eur(p(m, 83600)), eur(p(m, 203100))] for m in range(1, 13)]),
                    f"Le calcul : plafond × nombre de jours entre le début d'activité et le 31 décembre ÷ 365. Pour des services commencés le 1er juillet : {eur(83600)} × 184 ÷ 365 = {eur(p(7, 83600))}.")
    body += section("Que se passe-t-il si vous dépassez ?", "  " + R(["<strong>Une seule année au-dessus</strong> : vous restez micro-entrepreneur.", "<strong>Deux années de suite au-dessus</strong> : vous passez en entreprise individuelle classique au 1er janvier suivant, avec une vraie comptabilité.", f"<strong>La TVA arrive bien avant</strong> : dès {eur(37500)} en services et {eur(85000)} en vente."]),
                    "Si le dépassement arrive dès l'année de création, après calcul au prorata, demandez confirmation à votre service des impôts : votre cas dépend aussi de l'année suivante.",
                    '<a href="../seuil-tva-auto-entrepreneur/">Simuler le passage à la TVA</a>.')
    body += section("Combien reste-t-il au plafond ?", f"Un prestataire de services qui encaisse {eur(83600)} sur l'année garde environ {eur(83600 * .787 / 12)} par mois après cotisations, avant impôt. En libéral, environ {eur(83600 * .742 / 12)}.", '<a href="../salaire-auto-entrepreneur/">Le salaire maximum d\'un auto-entrepreneur</a>.')
    faq = [("Quel est le plafond d'un auto-entrepreneur en 2027 ?", f"{eur(83600)} pour les services et les activités libérales, {eur(203100)} pour la vente de marchandises, la restauration et l'hôtellerie."),
           ("Le plafond se calcule-t-il sur ce que je facture ou sur ce que j'encaisse ?", "Sur ce que vous encaissez dans l'année, hors TVA. Une facture de décembre payée en janvier compte pour l'année suivante."),
           ("Que se passe-t-il si je dépasse le plafond une seule fois ?", "Rien pour votre statut si vous repassez en dessous l'année suivante. Attention à la TVA, qui s'applique beaucoup plus tôt."),
           ("Comment calculer le plafond pour une activité mixte ?", f"Le total ne doit pas dépasser {eur(203100)}, et la part de services ne doit pas dépasser {eur(83600)}."),
           ("Les frais se déduisent-ils avant de comparer au plafond ?", "Non. C'est le chiffre d'affaires complet qui compte, sans retirer les achats, les commissions ni les cotisations.")]
    script = """var auj=new Date();if(auj.getFullYear()===2027)$('mois').value=String(auj.getMonth()+1);
function render(){
  var a=$('act').value,A=a==='s'?83600:203100,c=parseInt($('creation').value,10),m=parseInt($('mois').value,10);
  if(c&&m<c){m=c;$('mois').value=String(c)}
  $('serv').closest('.field').style.display=a==='m'?'':'none';
  var k=c?Math.round((Date.UTC(2028,0,1)-Date.UTC(2027,c-1,1))/864e5)/365:1,P=A*k,ca=val('ca'),s=a==='m'?Math.min(val('serv'),ca):0,S=83600*k,r=Math.max(0,P-ca),n=13-m,mix=a==='m'&&s>S;
  put({plaf:eur.format(P),plafS:c?'au prorata de la première année':'année complète',reste:eur.format(r),resteS:'d\\'ici au 31 décembre',rA:eur.format(A),rP:eur.format(P),rC:eur.format(ca),rU:pc.format(ca/P),rM:eur.format(r/n)});
  $('verdict').className='verdict'+(ca>P||mix?' warn':'');
  $('verdict').textContent=ca>P?'Vous avez dépassé le plafond de cette année. Si cela arrive deux années de suite, vous sortez du régime de la micro-entreprise.':mix?'Votre part de services dépasse son propre plafond de '+eur.format(S)+'.':'Vous pouvez encore encaisser environ '+eur.format(r/n)+' par mois jusqu\\'en décembre.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("plafond-auto-entrepreneur", "Plafond auto-entrepreneur 2027 : montants et prorata", f"Plafond de chiffre d'affaires 2027 : {eur(83600)} en services, {eur(203100)} en vente. Calcul au prorata la première année, activité mixte et dépassement.",
         "Plafond auto-entrepreneur 2027 : combien pouvez-vous encore encaisser ?", "Entrez votre activité et ce que vous avez déjà encaissé. Le simulateur calcule votre plafond, au prorata si vous débutez, et ce qu'il vous reste par mois.",
         body, faq, f"{SPE}, {BPI}", "Avant le plafond, il y a les premiers clients.", (), script)


def livreurs():
    t = .213
    sem = [100, 150, 200, 300, 400, 500, 600, 800]
    body = tool("Votre semaine", [
        field("ca", "Courses payées par la plateforme (€)", 300, hint="Montant avant le prélèvement de l'Urssaf."), field("h", "Heures passées sur la semaine", 20, hint="Attente comprise, pour connaître votre vrai revenu de l'heure."),
        field("frais", "Vos frais de la semaine (€)", 15, hint="Essence, entretien, forfait téléphone, location du vélo…"),
        select("acre", "ACRE (première année)", [("aucune", "Pas d'ACRE"), ("apres", "Création depuis le 1er juillet 2026 : − 25 %"), ("avant", "Création avant le 1er juillet 2026 : − 50 %")]),
        check("vl", "J'ai opté pour le versement libératoire de l'impôt"),
    ], ("Virement de la semaine", "vir", "virS"), ("Il vous reste, frais payés", "net", "netS"), [
        ("Courses de la semaine", "rCa", 0), ("Cotisations et formation", "rCot", 0), ("Versement libératoire", "rVl", 0), ("Virement reçu", "rVir", 0), ("Vos frais", "rF", 0), ("Reste pour vous", "rN", 1)],
        "Livreur en micro-entreprise, services commerciaux : 21,2 % de cotisations et 0,1 % de formation. Impôt au barème non compté si vous n'avez pas le versement libératoire.")
    body += section("Uber Eats après l'Urssaf : le tableau", table("Virement pour une semaine, sans frais déduits", ["Courses", "Sans ACRE", "Avec ACRE (25 %)", "Sans ACRE, avec versement libératoire"], [[eur(s), eur(s * (1 - t)), eur(s * (1 - .212 * .75 - .001)), eur(s * (1 - t - .017))] for s in sem]))
    body += section("Pourquoi votre virement a baissé", "Uber Eats retient maintenant vos cotisations et les verse à l'Urssaf à votre place. La plateforme fait partie des volontaires qui ont commencé le 1er octobre 2026. Au 1er janvier 2027, la règle s'applique à toutes les plateformes qui encaissent l'argent des clients.",
                    "Vous ne payez pas plus qu'avant. Vous touchez moins sur le moment, mais vous n'avez plus de cotisations à payer ensuite sur ces courses. Avant, sur 300 € de courses, vous receviez 300 € puis vous deviez environ 64 € à l'Urssaf.")
    body += section("Ce que vous devez encore faire", "  " + R(["<strong>Vérifiez votre SIRET</strong> dans l'application : la plateforme en a besoin pour déclarer vos courses.", "<strong>Déclarez le reste.</strong> Un client direct ou une activité hors plateforme reste à déclarer vous-même.",
                               "<strong>N'ajoutez pas les courses déjà déclarées</strong> par la plateforme dans votre déclaration.", "<strong>Déclarez 0 €</strong> si vous n'avez rien gagné du tout, ni sur la plateforme ni ailleurs.", "<strong>Déclarez vos revenus aux impôts</strong> au printemps, même avec le versement libératoire."]),
                    'Vous travaillez avec plusieurs applications ? Chacune prélève sur ses propres courses. <a href="../cotisations-plateformes-2027/">Voir la règle générale et le simulateur avec commission</a>.')
    body += section("Vos frais ne se déduisent pas", f"En micro-entreprise, l'essence, le vélo, le sac ou le téléphone ne réduisent ni les cotisations ni l'impôt. Comptez-les pour savoir ce que vous gagnez vraiment. Avec 300 € de courses, 20 heures et 15 € de frais, il reste {eur((300 * (1 - t) - 15) / 20, True)} de l'heure.",
                    "Pour comparer, une heure payée au SMIC rapporte 9,90 € net, avec des congés payés, une couverture en cas de chômage et la retraite complémentaire en plus.")
    faq = [("Combien Uber Eats prélève-t-il pour l'Urssaf en 2027 ?", "21,3 % de vos courses, formation comprise, pour un livreur en micro-entreprise. Avec l'ACRE accordée depuis juillet 2026, environ 16 %."),
           ("Dois-je encore déclarer mes revenus Uber Eats à l'Urssaf ?", "Pas ceux que la plateforme a déjà déclarés et sur lesquels elle a prélevé les cotisations. Le reste de votre activité reste à déclarer."),
           ("Le prélèvement est-il le même chez Deliveroo ou Stuart ?", "Le taux est le même, car il dépend de votre activité. La règle s'applique au 1er janvier 2027 à toutes les plateformes qui encaissent le paiement des clients."),
           ("L'impôt est-il aussi prélevé ?", "Seulement si vous avez choisi le versement libératoire, à 1,7 % pour un livreur."),
           ("Quel plafond pour un livreur auto-entrepreneur ?", f"{eur(83600)} de chiffre d'affaires par an, et la TVA à partir de {eur(37500)}.")]
    script = """function render(){
  var ca=val('ca'),a=MICRO.activites.bicCom,c=tauxCotis('bicCom',$('acre').value)+a.cfp,v=$('vl').checked?a.vl:0,vir=ca*(1-c-v),n=vir-val('frais'),h=val('h');
  put({vir:eur2.format(vir),virS:pc.format(c+v)+' prélevés pour l\\'Urssaf',net:eur2.format(n),netS:h?eur2.format(n/h)+' par heure':'',rCa:eur2.format(ca),rCot:'− '+eur2.format(ca*c),rVl:'− '+eur2.format(ca*v),rVir:eur2.format(vir),rF:'− '+eur2.format(val('frais')),rN:eur2.format(n)});
  var an=ca*52;$('verdict').className='verdict'+(an>37500?' warn':'');
  $('verdict').textContent=an>37500?'À ce rythme ('+eur.format(an)+' par an), vous dépassez le seuil de TVA de 37 500 €.':'Toutes les semaines à ce rythme : '+eur.format(n*52/12)+' par mois en moyenne, frais payés.';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("uber-eats-urssaf-2027", "Uber Eats et Urssaf 2027 : ce que vous touchez vraiment", "Livreur Uber Eats en 2027 : calculez votre virement après prélèvement de l'Urssaf, votre revenu de l'heure et ce qu'il reste à déclarer. 300 € = 236 €.",
         "Livreur Uber Eats : combien touchez-vous après l'Urssaf ?", "Uber Eats retient désormais vos cotisations avant de vous payer. Entrez vos courses et vos heures pour voir le virement et ce qu'il vous reste vraiment.",
         body, faq, f"{TNS}, {SPE}. Page sans lien avec Uber Eats", "Gagner plus par heure, avec vos propres clients ?", ("micro.js",), script)


def malt():
    t = .258
    mis = [(300, 5), (350, 5), (400, 5), (450, 10), (500, 10), (600, 10)]
    f = lambda m, c=.1, v=0: m * (1 - c - t - v)
    body = tool("Votre mission", [
        field("tjm", "Tarif journalier facturé au client (€)", 400), field("j", "Nombre de jours", 5), field("com", "Commission de la plateforme (%)", 10, mx=40, hint="Elle figure dans votre espace Malt. Mettez la vôtre."),
        select("act", "Type d'activité", [ACTS[2], ACTS[0], ACTS[3]]),
        select("acre", "ACRE (première année)", [("aucune", "Pas d'ACRE"), ("apres", "Création depuis le 1er juillet 2026 : − 25 %"), ("avant", "Création avant le 1er juillet 2026 : − 50 %")]),
        check("vl", "J'ai opté pour le versement libératoire de l'impôt"),
    ], ("Virement reçu", "vir", "virS"), ("Soit par jour", "pj", "pjS"), [
        ("Montant de la mission", "rM", 0), ("Commission", "rC", 0), ("Cotisations et formation", "rU", 0), ("Versement libératoire", "rV", 0), ("Virement reçu", "rN", 1)],
        "Montants sans TVA. Les cotisations se calculent sur le montant payé par le client, avant commission.")
    body += section("Exemples de missions", table("Activité libérale, commission de 10 %, sans ACRE", ["Mission", "Payé par le client", "Virement reçu", "Avec versement libératoire"], [[f"{j} jours à {eur(p)}", eur(p * j), eur(f(p * j)), eur(f(p * j, v=.022))] for p, j in mis]))
    body += section("Ce qui change au 1er janvier 2027", "Une plateforme qui encaisse le paiement de votre client doit retenir vos cotisations, les verser à l'Urssaf et déclarer votre chiffre d'affaires. Malt a prévenu ses freelances qu'elle l'appliquerait en janvier.",
                    "Le total ne change pas : ce qui est retenu, vous n'avez plus à le payer ensuite. En revanche, votre trésorerie change. Vous ne disposez plus de cet argent entre le paiement du client et la déclaration.")
    body += section("Le piège de la commission", f"Vous cotisez sur ce que paie le client, pas sur ce que vous recevez. Pour une mission à {eur(2000)} avec 10 % de commission, la plateforme garde {eur(200)}, l'Urssaf {eur(2000 * t)}, et il vous reste {eur(f(2000))}. La commission n'est pas déductible en micro-entreprise.",
                    f"Pour toucher autant qu'avec un client direct, relevez votre tarif : avec 10 % de commission, il faut facturer environ {pct(.742 / .642 - 1)} de plus. <a href=\"../tarif-journalier-freelance/\">Calculer votre tarif journalier</a>.")
    body += section("Ce que vous devez encore déclarer", "  " + R(["<strong>Vos clients directs</strong>, hors plateforme, à déclarer et à payer vous-même à l'Urssaf.", "<strong>Les missions payées avant le premier prélèvement</strong>, comme d'habitude.", "<strong>Vos revenus au printemps</strong>, sur la déclaration 2042-C-PRO."]),
                    'Facturez un client sans passer par la plateforme : <a href="../facture-auto-entrepreneur/">créer une facture gratuite</a>.')
    faq = [("Malt déclare-t-il à ma place à l'Urssaf ?", "Oui pour les missions payées par la plateforme à partir du 1er janvier 2027 : elle déclare le chiffre d'affaires et prélève les cotisations. Vos autres clients restent à déclarer."),
           ("Sur quel montant les cotisations sont-elles calculées ?", "Sur le montant payé par le client, avant la commission de la plateforme."),
           ("Et si je ne suis pas micro-entrepreneur ?", "Ce prélèvement vise les micro-entrepreneurs. Une société ou une entreprise individuelle au réel continue de déclarer et de payer comme avant."),
           ("L'ACRE est-elle prise en compte ?", "Oui. L'Urssaf transmet votre taux à la plateforme, avec l'ACRE et le versement libératoire si vous les avez."),
           ("La TVA est-elle concernée ?", "Non. Si vous facturez la TVA, vous la déclarez toujours vous-même.")]
    script = """function render(){
  var m=val('tjm')*val('j'),c=m*Math.min(val('com'),40)/100,a=MICRO.activites[$('act').value],u=m*(tauxCotis($('act').value,$('acre').value)+a.cfp),v=$('vl').checked?m*a.vl:0,n=m-c-u-v;
  put({vir:eur.format(n),virS:m?pc.format(n/m)+' de ce que paie le client':'',pj:eur.format(val('j')?n/val('j'):0),pjS:'contre '+eur.format(val('tjm'))+' facturés',rM:eur2.format(m),rC:'− '+eur2.format(c),rU:'− '+eur2.format(u),rV:'− '+eur2.format(v),rN:eur2.format(n)});
  var d=m-u-v;$('verdict').textContent=c?'Avec un client direct, la même mission vous laisserait '+eur.format(d)+', soit '+eur.format(d-n)+' de plus.':'';
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("malt-urssaf-2027", "Malt et Urssaf 2027 : votre virement après prélèvement", "Freelance sur Malt en 2027 : calculez ce que vous recevrez après commission et cotisations Urssaf, prélevées par la plateforme. Exemples et déclaration.",
         "Malt et Urssaf en 2027 : combien allez-vous recevoir ?", "Au 1er janvier 2027, la plateforme retient vos cotisations avant de vous payer. Entrez votre tarif et vos jours pour connaître le montant du virement.",
         body, faq, f"{TNS}, {SPE}. Page sans lien avec Malt", "Moins dépendre des plateformes, c'est trouver ses clients.", ("micro.js",), script)


def main():
    for f in (acre, plafond, livreurs, malt):
        f()
    sitemap(["acre-auto-entrepreneur/", "plafond-auto-entrepreneur/", "uber-eats-urssaf-2027/", "malt-urssaf-2027/"])
    print("4 pages micro-entrepreneur générées")


if __name__ == "__main__":
    main()
