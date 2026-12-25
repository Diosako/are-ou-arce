"""Pages facturation : générateur de factures et de devis, mention de TVA 2027, seuils de TVA.  À relancer avant tools/seo.py."""
import datetime as dt

import bareme as B
from build_brut_net_pages import eur, num
from build_outils_2027 import check, field, make, select, sitemap, tool
from build_salaire_pages import rows, section, table

SPE = '<a href="https://entreprendre.service-public.gouv.fr/vosdroits/F31808" target="_blank" rel="noopener">Service-Public Entreprendre (mentions des factures)</a>'
SPT = '<a href="https://entreprendre.service-public.gouv.fr/vosdroits/F21746" target="_blank" rel="noopener">Service-Public Entreprendre (franchise en base de TVA)</a>'
IMP = '<a href="https://www.impots.gouv.fr/" target="_blank" rel="noopener">impots.gouv.fr</a>'
MENTION = "TVA non applicable, art. L. 233-3 du CIBS"
ANCIENNE = "TVA non applicable, art. 293 B du CGI"


def texte(id, label, type="text", hint="", auto="", si="", ph=""):
    a = f' autocomplete="{auto}"' if auto else ""
    h = f'\n        <span class="hint">{hint}</span>' if hint else ""
    s = f' data-si="{si}"' if si else ""
    p = f' placeholder="{ph}"' if ph else ""
    return f'      <div class="field"{s}>\n        <label for="{id}">{label}</label>\n        <input id="{id}" name="{id}" type="{type}"{a}{p}>{h}\n      </div>'


def zone(id, label, hint="", auto="", lignes=3):
    a = f' autocomplete="{auto}"' if auto else ""
    h = f'\n        <span class="hint">{hint}</span>' if hint else ""
    return f'      <div class="field">\n        <label for="{id}">{label}</label>\n        <textarea id="{id}" name="{id}" rows="{lignes}"{a}></textarea>{h}\n      </div>'


def seg(name, opts, label):
    r = "".join(f'<label><input type="radio" name="{name}" value="{v}"{" checked" if i == 0 else ""}><span>{t}</span></label>' for i, (v, t) in enumerate(opts))
    return f'      <div class="seg" role="radiogroup" aria-label="{label}">{r}</div>'


def generateur():
    def bloc(titre, *l):
        return f'    <fieldset>\n      <legend>{titre}</legend>\n' + "\n".join(l) + "\n    </fieldset>"
    duo = lambda *l: '      <div class="duo">\n' + "\n".join(l) + "\n      </div>"
    sel = lambda id, label, opts, si="": select(id, label, opts).replace('<div class="field">', f'<div class="field"{f" data-si={chr(34)}{si}{chr(34)}" if si else ""}>')
    nb = lambda id, label, val="", lid="", si="": f'      <div class="field"{f" data-si={chr(34)}{si}{chr(34)}" if si else ""}>\n        <label for="{id}"{f" id={chr(34)}{lid}{chr(34)}" if lid else ""}>{label}</label>\n        <input type="number" id="{id}" min="0" step="any" value="{val}" inputmode="decimal">\n      </div>'
    return "\n".join([
        '<div class="fac">\n  <form class="panel" id="form" autocomplete="on">',
        seg("type", [("facture", "Facture"), ("devis", "Devis")], "Type de document"),
        bloc("Vous", texte("nom", "Prénom et nom", auto="name", hint="« EI » s'ajoute tout seul : la mention est obligatoire."), texte("enseigne", "Nom commercial (facultatif)", auto="organization"),
             zone("adresse", "Adresse", auto="street-address"), texte("siret", "SIRET", hint="14 chiffres. À défaut, votre SIREN de 9 chiffres."),
             duo(texte("mail", "Mail (facultatif)", "email", auto="email"), texte("tel", "Téléphone (facultatif)", "tel", auto="tel")),
             '      <div class="field">\n        <label for="logo">Logo (facultatif)</label>\n        <input id="logo" type="file" accept="image/*">\n      </div>'),
        bloc("Votre client", seg("cl", [("pro", "Professionnel"), ("part", "Particulier")], "Type de client"), texte("client", "Nom ou raison sociale"), zone("clientAdr", "Adresse"),
             texte("clientSiren", "SIREN du client", si="pro", hint="Obligatoire à partir du 1er septembre 2027, conseillé dès maintenant.")),
        bloc("Le document", duo('      <div class="field">\n        <label for="numero" id="lNumero">Numéro de la facture</label>\n        <input id="numero" type="text">\n      </div>', texte("date", "Date d'émission", "date")),
             '      <div class="field">\n        <label for="presta" id="lPresta">Date de la prestation</label>\n        <input id="presta" type="text" placeholder="Le 8 janvier 2027, ou du 4 au 8 janvier 2027">\n      </div>',
             sel("nature", "Nature de l'opération", [("s", "Prestation de services"), ("b", "Livraison de biens"), ("m", "Les deux")]),
             sel("delai", "Délai de paiement", [("30", "30 jours"), ("0", "À réception"), ("15", "15 jours"), ("45", "45 jours"), ("60", "60 jours")], "facture"),
             sel("validite", "Durée de validité", [("30", "30 jours"), ("60", "60 jours"), ("90", "90 jours")], "devis")),
        bloc("Ce que vous vendez", '      <div id="lignes"></div>', '      <button type="button" class="lien" id="ajout">Ajouter une ligne</button>'),
        bloc("TVA et paiement", seg("tva", [("non", "Sans TVA"), ("oui", "Avec TVA")], "TVA"),
             '      <p class="hint" data-si="sans">Mention ajoutée : « <span id="mention"></span> ».</p>',
             duo(nb("taux", "Taux de TVA (%)", 20), texte("numTva", "N° de TVA")).replace('<div class="duo">', '<div class="duo" data-si="tva">'),
             sel("moyen", "Moyen de paiement", [("virement", "Virement"), ("carte", "Carte bancaire"), ("chèque", "Chèque"), ("espèces", "Espèces")], "facture"),
             texte("iban", "IBAN (facultatif)", si="virement"), texte("bic", "BIC (facultatif)", si="virement"),
             nb("acompte", "Acompte déjà reçu (€)", "", "lAcompte"), zone("notes", "Autres mentions (facultatif)", "Assurance décennale, médiateur de la consommation, référence de commande…", lignes=2)),
        '  </form>\n\n  <div class="apercu">\n    <div class="sheet-head"><strong>Aperçu</strong><span id="pages"></span></div>\n    <div id="feuilles"></div>\n    <div class="verdict" id="verdict" aria-live="polite"></div>',
        '    <div class="check">\n      <input type="checkbox" id="retenir">\n      <label for="retenir">Retenir mes coordonnées sur cet appareil pour la prochaine fois</label>\n    </div>',
        '    <div class="actions">\n      <button type="button" id="dl">Télécharger la facture en PDF</button>\n      <button type="button" class="sec" id="env" hidden>Envoyer ou enregistrer autrement</button>\n    </div>',
        '    <p class="note">Le PDF est fabriqué dans votre navigateur. Rien n\'est envoyé, sans compte ni filigrane.</p>\n  </div>\n</div>\n',
        '<section id="suite" hidden>\n  <h2>C\'est téléchargé. La suite ?</h2>\n  <p>Gardez une copie de chaque facture pendant 10 ans et notez son numéro : la prochaine devra suivre. Quand le client paie, déclarez la somme à l\'Urssaf au titre du mois ou du trimestre où vous l\'encaissez.</p>\n</section>\n',
        '<section>\n  <h2>Combien vous reste-t-il sur ce montant ?</h2>\n' + select("act", "Votre activité", [("bicCom", "Services commerciaux (BIC)"), ("bicArt", "Services artisanaux (BIC)"), ("bnc", "Activité libérale (BNC)"), ("cipav", "Profession libérale Cipav"), ("vente", "Vente de marchandises")])
        + '\n  <p id="part" aria-live="polite"></p>\n  <p><a href="../revenu-net-micro-entrepreneur/">Calculer votre revenu net avec l\'impôt et l\'ACRE</a>.</p>\n</section>\n'])


ELEC = """
<section>
  <h2>Facture PDF ou facture électronique ?</h2>
  <p>Jusqu'au 31 août 2027, vous pouvez envoyer vos factures en PDF par mail, à des clients professionnels ou particuliers. À partir du <strong>1er septembre 2027</strong>, les factures aux clients professionnels établis en France devront être émises par une plateforme agréée. Un PDF envoyé par mail ne suffira plus pour eux. Pour un particulier, le PDF reste possible, mais vos ventes devront être transmises par la plateforme.</p>
  <p>Vous devez déjà avoir une plateforme agréée pour recevoir les factures de vos fournisseurs depuis le 1er septembre 2026. Plusieurs ont une offre gratuite : <a href="../logiciel-facturation-gratuit-auto-entrepreneur/">comparer les 6 offres à 0 €</a>.</p>
  <!--seo:offres-facturation-->
</section>
"""


def facture():
    m = [["Le mot « facture », un numéro unique et la date d'émission", "Numéros qui se suivent, sans trou"], ["Vos nom et prénom, suivis de « EI » ou « Entrepreneur individuel »", "Camille Martin EI"], ["Votre adresse et votre SIREN ou SIRET", "Le nom commercial est en plus"],
         ["Le nom et l'adresse du client", "SIREN du client à partir du 1er septembre 2027"], ["La date de la prestation ou de la vente", "Ou la période"], ["Pour chaque ligne : désignation, quantité, prix unitaire", "Matériaux et main-d'œuvre séparés si besoin"],
         ["Les réductions éventuelles et le total à payer", "En euros, acompte déduit"], [f"« {MENTION} »", "Si vous ne facturez pas la TVA"], ["La date limite de paiement et les conditions d'escompte", "« Escompte : néant » si vous n'en proposez pas"],
         ["Le taux des pénalités de retard", "Au moins trois fois le taux d'intérêt légal entre professionnels"], ["L'indemnité forfaitaire de 40 €", "Clients professionnels seulement"], ["La nature de l'opération : services, biens ou les deux", "À partir du 1er septembre 2027"], ["L'assurance professionnelle", "Artisans du bâtiment : assureur et zone couverte"]]
    body = generateur() + ELEC
    body += section("Modèles gratuits à télécharger", '  <div class="modeles">\n    <a href="../modeles/facture-auto-entrepreneur-2027.xlsx" download>Modèle de facture Excel <span>.xlsx</span></a>\n    <a href="../modeles/facture-auto-entrepreneur-2027.docx" download>Modèle de facture Word <span>.docx</span></a>\n  </div>',
                    "Le modèle Excel calcule les totaux et choisit la bonne mention de TVA selon la date de la facture. Les deux s'ouvrent aussi avec Google Sheets, Google Docs et LibreOffice.")
    body += section("Exemple de facture d'auto-entrepreneur sans TVA", '  <img class="exemple" src="../modeles/exemple-facture-auto-entrepreneur-2027.png" width="794" height="1123" loading="lazy" alt="Exemple de facture d\'auto-entrepreneur 2027 sans TVA, avec numéro, SIRET, client, prestations, mention de TVA et conditions de paiement">')
    body += section("Les mentions obligatoires en 2027", table("", ["Mention", "À savoir"], m).replace('class="answer-table"', 'class="answer-table gauche"'),
                    "Une mention oubliée ou fausse peut coûter 15 € d'amende fiscale, dans la limite du quart du montant de la facture. Entre professionnels, l'amende administrative peut aller beaucoup plus loin.",
                    '<a href="../tva-non-applicable-cibs/">Pourquoi la mention de TVA change en 2027</a>.')
    body += section("Numéroter ses factures", "Chaque facture porte un numéro unique, dans une suite continue. Le plus simple : l'année puis un rang, par exemple 2027-001, 2027-002, 2027-003. Vous pouvez repartir à 001 chaque année si l'année figure dans le numéro.",
                    "Une facture envoyée ne se modifie pas et ne se supprime pas. En cas d'erreur, faites une facture d'avoir du même montant, puis une nouvelle facture.")
    faq = [("Peut-on faire une facture sans logiciel ?", "Oui, avec ce générateur, un modèle Excel ou Word, ou même un carnet à souches. À partir du 1er septembre 2027, une plateforme agréée devient obligatoire pour facturer des clients professionnels."),
           ("Quel numéro mettre sur sa première facture ?", "2027-001 convient très bien. L'important est que les suivantes se suivent sans trou ni doublon."),
           ("Un auto-entrepreneur facture-t-il en HT ou en TTC ?", f"S'il ne facture pas la TVA, le prix affiché est le prix à payer. Il ajoute la mention « {MENTION} »."),
           ("La facture est-elle obligatoire pour un particulier ?", "Oui s'il la demande, pour une vente à distance et pour certains travaux. Pour une prestation de services d'au moins 25 € TTC, une note est obligatoire. Entre professionnels, la facture l'est toujours."),
           ("Combien de temps garder ses factures ?", "10 ans, comme les autres pièces comptables."),
           ("Mes données sont-elles enregistrées ?", "Non, sauf si vous cochez « Retenir mes coordonnées ». Elles restent alors dans la mémoire de votre navigateur, sur votre appareil. Décochez la case pour les effacer.")]
    make("facture-auto-entrepreneur", "Facture auto-entrepreneur gratuite 2027 : PDF, Excel, Word",
         "Créez une facture d'auto-entrepreneur en PDF, gratuitement et sans compte. Mentions obligatoires 2027, sans TVA ou avec, modèles Excel et Word, exemple.",
         "Facture auto-entrepreneur : créez-la gratuitement", "Remplissez, vérifiez l'aperçu, téléchargez le PDF. Les mentions obligatoires de 2027 s'ajoutent seules, y compris la nouvelle mention de TVA.",
         body, faq, f"{SPE}, article L. 441-9 du Code de commerce, articles 242 nonies A de l'annexe II et 1737 du Code général des impôts", "Une facture suppose un client.", ("micro.js", "facture.js", "facture-page.js"), "initFacture('facture');")


def devis():
    body = generateur().replace('value="facture" checked', 'value="facture"').replace('value="devis"', 'value="devis" checked')
    body += section("Modèles de devis gratuits", '  <div class="modeles">\n    <a href="../modeles/devis-auto-entrepreneur-2027.xlsx" download>Modèle de devis Excel <span>.xlsx</span></a>\n    <a href="../modeles/devis-auto-entrepreneur-2027.docx" download>Modèle de devis Word <span>.docx</span></a>\n  </div>',
                    "Le client accepte ? Revenez ici, passez de « Devis » à « Facture » en haut du formulaire : les lignes restent, seules les mentions changent.")
    body += section("Ce que doit contenir un devis d'auto-entrepreneur", '  <ol class="steps">\n    <li><strong>Vous et votre client.</strong> Nom suivi de « EI », adresse et SIRET pour vous, nom et adresse pour lui.</li>\n    <li><strong>La date et la durée de validité.</strong> 30 jours est courant. Passé ce délai, vous pouvez changer vos prix.</li>\n'
                    "    <li><strong>Le détail.</strong> Chaque prestation ou produit, avec la quantité, le prix unitaire et le total. Précisez aussi ce qui n'est pas compris.</li>\n    <li><strong>La date de début et la durée estimée.</strong></li>\n"
                    f"    <li><strong>La mention de TVA.</strong> « {MENTION} » si vous ne la facturez pas.</li>\n    <li><strong>Les conditions de paiement.</strong> Acompte, délais, moyens acceptés.</li>\n    <li><strong>La signature.</strong> Date et « bon pour accord » écrits par le client.</li>\n  </ol>")
    body += section("Un devis signé engage les deux parties", "Tant qu'il n'est pas signé, le client ne vous doit rien. Une fois signé, le devis devient un contrat : vous devez réaliser la prestation au prix prévu, et le client doit la payer.",
                    "Pour un particulier qui signe à distance ou chez lui, un droit de rétractation de 14 jours s'applique le plus souvent. Attendez la fin du délai avant de commencer, ou faites-lui demander par écrit un début immédiat.")
    body += section("Quand le devis est-il obligatoire ?", "Il l'est pour les travaux et le dépannage chez un particulier, le déménagement, et les services à la personne au-delà d'un certain montant ou dès que le client le demande. Partout ailleurs, il reste la meilleure façon d'éviter un désaccord sur le prix.",
                    "Un devis est gratuit, sauf si vous annoncez son prix avant de le faire.")
    faq = [("Un auto-entrepreneur peut-il faire un devis sans TVA ?", f"Oui. S'il est en franchise de TVA, il écrit « {MENTION} » et le prix du devis est le prix à payer."),
           ("Quelle durée de validité mettre ?", "Vous choisissez. 30 jours conviennent à la plupart des métiers ; 60 ou 90 jours pour des travaux plus lourds."),
           ("Peut-on demander un acompte ?", "Oui, 30 % est courant. Écrivez le montant sur le devis, puis faites une facture d'acompte quand vous le recevez."),
           ("Faut-il numéroter ses devis ?", "Ce n'est pas une obligation, mais un numéro aide à les retrouver. Gardez une suite différente de celle de vos factures."),
           ("Le devis devient-il automatiquement une facture ?", "Non. Il faut établir une vraie facture après la prestation, avec son propre numéro.")]
    make("devis-auto-entrepreneur", "Devis auto-entrepreneur gratuit 2027 : PDF, Excel et Word",
         "Créez un devis d'auto-entrepreneur en PDF, gratuit et sans compte. Mentions obligatoires 2027, sans TVA ou avec, modèles Excel et Word à télécharger.",
         "Devis auto-entrepreneur : créez-le gratuitement", "Ajoutez vos prestations, vérifiez l'aperçu et téléchargez un devis prêt à signer. Une fois accepté, transformez-le en facture sans rien ressaisir.",
         body, faq, f"{SPE}, Code de la consommation", "Un devis envoyé, puis dix autres.", ("micro.js", "facture.js", "facture-page.js"), "initFacture('devis');")


# ------------------------------------------------------------------ mention de TVA 2027
def mention():
    cop = lambda t: f'  <div class="copie"><span>{t}</span><button type="button" data-copie="{t}">Copier</button></div>'
    body = section("La mention à écrire", cop(MENTION), "En toutes lettres, si vous avez la place :", cop("TVA non applicable, article L. 233-3 du Code des impositions sur les biens et services"),
                   "Cette mention concerne toutes les entreprises en franchise en base de TVA, dont la plupart des micro-entrepreneurs. Elle va sur les factures, les devis et les avoirs.")
    body += section("Quelle mention selon la date de la facture ?", table("", ["Facture émise", "Mention"], [["Jusqu'au 31 décembre 2026", f"« {ANCIENNE} »"], ["Du 1er janvier 2027 au 30 juin 2028", f"« {MENTION} ». L'ancienne reste acceptée."], ["À partir du 1er juillet 2028", f"« {MENTION} » uniquement"]]).replace('class="answer-table"', 'class="answer-table gauche"'),
                    "C'est la date d'émission qui compte, pas celle du paiement. Une facture de décembre 2026 payée en janvier 2027 garde l'ancienne mention. Vous n'avez rien à refaire sur vos anciennes factures.")
    body += section("L. 233-3 ou L. 223-3 ? Attention à l'erreur", "Beaucoup de sites affichent encore « art. L. 223-3 du CIBS ». C'était le numéro prévu par la première version de la réforme. Une ordonnance du 27 juillet 2026 a renuméroté ce chapitre et repoussé l'entrée en vigueur du 1er septembre 2026 au 1er janvier 2027.",
                    "Au 1er janvier 2027, l'article L. 223-3 parle de la déduction partielle de la TVA, un tout autre sujet. Le bon numéro pour la franchise est donc <strong>L. 233-3</strong>. Si vous avez déjà modifié vos modèles, vérifiez-les.")
    body += section("Pourquoi la référence change", "Les règles de TVA quittent le Code général des impôts (CGI) pour un nouveau code, le Code des impositions sur les biens et services (CIBS). L'article 293 B du CGI devient l'article L. 233-3 du CIBS. Rien ne change sur le fond : mêmes seuils, mêmes conditions, même absence de TVA sur vos factures.",
                    f'Les seuils restent à {eur(37500)} pour les services et {eur(85000)} pour la vente : <a href="../seuil-tva-auto-entrepreneur/">vérifier si vous allez les dépasser</a>.')
    body += section("Où mettre à jour la mention", '  <ol class="steps">\n    <li><strong>Vos modèles de facture et de devis.</strong> Word, Excel, Canva ou carnet : remplacez la phrase.</li>\n    <li><strong>Votre logiciel de facturation.</strong> La plupart le font seuls. Vérifiez la première facture de janvier.</li>\n    <li><strong>Vos conditions générales et votre site.</strong> Si la phrase y figure.</li>\n    <li><strong>Les plateformes qui facturent pour vous.</strong> Elles s\'en chargent, mais un coup d\'œil ne coûte rien.</li>\n  </ol>',
                    'Pas encore de modèle ? <a href="../facture-auto-entrepreneur/">Créez votre facture gratuitement</a> : la bonne mention s\'ajoute selon la date.')
    faq = [("Quelle est la nouvelle mention de TVA en 2027 ?", f"« {MENTION} ». Elle remplace « {ANCIENNE} » à partir du 1er janvier 2027."),
           ("Peut-on encore écrire « art. 293 B du CGI » en 2027 ?", "Oui, l'ancienne référence reste acceptée jusqu'au 30 juin 2028. Autant prendre la nouvelle dès janvier pour ne pas oublier."),
           ("Faut-il corriger les factures de 2026 ?", "Non. Une facture émise en 2026 garde la mention en vigueur à sa date."),
           ("Que risque-t-on si la mention est fausse ou absente ?", "Une amende de 15 € par mention manquante ou inexacte, plafonnée au quart du montant de la facture. L'administration peut aussi vous demander de corriger."),
           ("La mention change-t-elle pour un client étranger ?", "Elle ne vaut que pour la franchise. Pour un client professionnel étranger, d'autres mentions s'appliquent, comme l'autoliquidation. Vérifiez le cas avec votre service des impôts.")]
    script = """document.querySelectorAll('[data-copie]').forEach(function(b){b.addEventListener('click',function(){
  var t=b.getAttribute('data-copie'),ok=function(){b.textContent='Copié';setTimeout(function(){b.textContent='Copier'},1800)};
  if(navigator.clipboard)navigator.clipboard.writeText(t).then(ok,function(){});else{var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();ok()}
})});"""
    make("tva-non-applicable-cibs", "TVA non applicable 2027 : art. L. 233-3 du CIBS, pas L. 223-3",
         f"Nouvelle mention 2027 pour les factures sans TVA : « {MENTION} ». Copiez-la, voyez les dates et évitez le mauvais article L. 223-3.",
         "« TVA non applicable » : la bonne mention en 2027", f"À partir du 1er janvier 2027, écrivez <strong>« {MENTION} »</strong> sur vos factures sans TVA. L'ancienne référence, l'article 293 B du CGI, reste acceptée jusqu'au 30 juin 2028.",
         body, faq, f"{IMP}, {SPT}, ordonnance n° 2026-671 du 27 juillet 2026", "Vos factures sont prêtes. Et vos clients ?", (), script)


# ------------------------------------------------------------------ seuils de TVA
def seuils():
    jours = lambda m, j=1: (dt.date(2027, 12, 31) - dt.date(2027, m, j)).days + 1
    mois = [("1er janvier", 1), ("1er mars", 3), ("1er avril", 4), ("1er juin", 6), ("1er juillet", 7), ("1er septembre", 9), ("1er octobre", 10)]
    body = tool("Votre activité en 2027", [
        select("act", "Type d'activité", [("s", "Services ou activité libérale"), ("v", "Vente de marchandises, hébergement")]),
        select("creation", "Début d'activité", [("0", "Avant 2027")] + [(str(i), "En " + n + " 2027") for i, n in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"], 1)]),
        field("prec", "Chiffre d'affaires encaissé en 2026 (€)", 30000), field("deja", "Déjà encaissé depuis le 1er janvier 2027 (€)", 0),
        select("mois", "Vous êtes en", [(str(i), n) for i, n in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"], 1)]),
        field("par", "Chiffre d'affaires prévu par mois (€)", 3200),
    ], ("Chiffre d'affaires prévu en 2027", "an", "anS"), ("TVA à facturer", "tva", "tvaS"), [
        ("Seuil de base pour cette année", "rB", 0), ("Seuil majoré pour cette année", "rM", 0), ("Marge avant le seuil de base", "rR", 0), ("Plafond de la micro-entreprise", "rP", 0), ("Part du plafond utilisée", "rU", 1)],
        "Estimation pour une activité régulière. Pour une activité mixte, les deux seuils se combinent : demandez confirmation à votre service des impôts.")
    body += section("Les seuils de TVA en 2027", table("Chiffre d'affaires encaissé, sans TVA", ["Activité", "Seuil de base", "Seuil majoré"], [["Services, activité libérale", eur(37500), eur(41250)], ["Vente, hébergement", eur(85000), eur(93500)]]),
                    '  <ol class="steps">\n    <li><strong>Sous le seuil de base</strong> : vous ne facturez pas la TVA.</li>\n    <li><strong>Entre les deux</strong> : rien ne change cette année, mais vous facturez la TVA à partir du 1er janvier suivant.</li>\n    <li><strong>Au-dessus du seuil majoré</strong> : vous facturez la TVA dès le jour du dépassement.</li>\n  </ol>',
                    f"Conséquence pour janvier 2027 : si votre chiffre d'affaires 2026 a dépassé {eur(37500)} en services ou {eur(85000)} en vente, vous devez facturer la TVA dès votre première facture de l'année. Le projet de seuil unique à {eur(25000)} a été abandonné.")
    body += section("La première année, les seuils sont réduits", table("Seuils selon la date de création en 2027, pour des services", ["Début d'activité", "Seuil de base", "Seuil majoré", "Plafond micro"], [[n + " 2027", eur(37500 * jours(m) / 365), eur(41250 * jours(m) / 365), eur(83600 * jours(m) / 365)] for n, m in mois]),
                    f"Le calcul se fait au nombre de jours : seuil × jours d'activité ÷ 365. Avec un début le 1er juillet, {eur(20000)} encaissés en six mois comptent comme {eur(20000 * 365 / 184)} sur une année entière : vous passez à la TVA au 1er janvier suivant.")
    body += section("Passer à la TVA : ce qui change", '  <ol class="steps">\n    <li><strong>Demandez un numéro de TVA</strong> à votre service des impôts, par la messagerie de votre espace professionnel sur impots.gouv.fr.</li>\n    <li><strong>Retirez la mention « TVA non applicable »</strong> et ajoutez la TVA, 20 % dans la plupart des cas.</li>\n    <li><strong>Déclarez la TVA</strong> chaque trimestre ou chaque mois, et récupérez celle de vos achats.</li>\n    <li><strong>Revoyez vos prix.</strong> Un client professionnel récupère la TVA. Un particulier, non : à prix affiché égal, votre recette baisse d\'un sixième.</li>\n  </ol>',
                    'Vous restez micro-entrepreneur : vos cotisations se calculent toujours sur le chiffre d\'affaires hors TVA. <a href="../facture-auto-entrepreneur/">Créer une facture avec TVA</a>.')
    faq = [("Quel est le seuil de TVA d'un auto-entrepreneur en 2027 ?", f"{eur(37500)} pour les services et les activités libérales, {eur(85000)} pour la vente. Les seuils majorés sont de {eur(41250)} et {eur(93500)}."),
           ("Que se passe-t-il si je dépasse 37 500 € en cours d'année ?".replace("37 500 €", eur(37500)), f"Rien tout de suite si vous restez sous {eur(41250)} : vous facturez la TVA à partir du 1er janvier suivant. Au-dessus, c'est dès le jour du dépassement."),
           ("Le chiffre d'affaires se compte-t-il encaissé ou facturé ?", "Encaissé pour un micro-entrepreneur prestataire de services : c'est la date du paiement qui compte."),
           ("Le seuil de TVA est-il le même que le plafond de la micro-entreprise ?", f"Non. En services, la TVA commence à {eur(37500)} et le plafond du régime est de {eur(83600)}. Entre les deux, vous êtes micro-entrepreneur et vous facturez la TVA."),
           ("Peut-on revenir en franchise de TVA ?", "Oui. Si votre chiffre d'affaires d'une année repasse sous le seuil de base, la franchise s'applique à nouveau l'année suivante, sauf si vous avez opté pour la TVA.")]
    script = """var NOMS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
function render(){
  var s=$('act').value==='s',B=s?37500:85000,M=s?41250:93500,P=s?83600:203100,c=parseInt($('creation').value,10),m=parseInt($('mois').value,10);
  if(c&&m<c){m=c;$('mois').value=String(c)}
  $('prec').closest('.field').style.display=c?'none':'';
  var j=c?Math.round((Date.UTC(2028,0,1)-Date.UTC(2027,c-1,1))/864e5):365,k=j/365,b=B*k,x=M*k,p=P*k,deja=val('deja'),par=val('par'),an=deja+par*(13-m),prec=c?0:val('prec');
  function quand(seuil){if(deja>seuil)return'déjà dépassé';if(!par)return'';for(var i=m,t=deja;i<=12;i++){t+=par;if(t>seuil)return NOMS[i-1]+' 2027'}return''}
  var qM=quand(x),qB=quand(b),t,d,w=true;
  if(!c&&prec>B){t='dès janvier';d='Votre chiffre d\\'affaires 2026 dépasse '+eur.format(B)+'.'}
  else if(qM){t=qM==='déjà dépassé'?'maintenant':'vers '+qM.replace(' 2027','');d='Vous passez au-dessus du seuil majoré : la TVA s\\'applique dès le jour du dépassement.'}
  else if(qB){t='en 2028';d='Vous dépassez le seuil de base'+(qB==='déjà dépassé'?'':' vers '+qB)+' : la TVA s\\'applique au 1er janvier 2028.'}
  else{t='non';d='Vous restez sous le seuil de base toute l\\'année.';w=false}
  put({an:eur.format(an),anS:c?'sur '+j+' jours d\\'activité':'du 1er janvier au 31 décembre',tva:t,tvaS:w?'à prévoir':'franchise conservée',rB:eur.format(b),rM:eur.format(x),rR:an<b?eur.format(b-an):'dépassé de '+eur.format(an-b),rP:eur.format(p),rU:pc.format(an/p)});
  $('verdict').className='verdict'+(w?' warn':'');$('verdict').textContent=d+(an>p?' Vous dépassez aussi le plafond de la micro-entreprise : après deux années de suite au-dessus, vous sortez du régime.':'');
}
$('form').addEventListener('input',render);$('form').addEventListener('change',render);render();"""
    make("seuil-tva-auto-entrepreneur", "Seuil TVA auto-entrepreneur 2027 : simulateur et montants",
         f"Seuils de TVA 2027 : {eur(37500)} en services, {eur(85000)} en vente. Simulez quand vous passerez à la TVA, avec le calcul au prorata la première année.",
         "Seuil de TVA 2027 : quand devrez-vous la facturer ?", "Entrez votre activité et votre chiffre d'affaires. Le simulateur dit si vous restez en franchise, et à partir de quand la TVA s'applique.",
         body, faq, f"{SPT}, bulletin officiel des finances publiques", "Dépasser un seuil, c'est d'abord avoir des clients.", (), script)


# ------------------------------------------------------------------ comparatif des logiciels gratuits
def logiciels():
    from seo import PARTNERS, partner_link
    lien = lambda k, nom, url: partner_link(PARTNERS[k], nom) if k else f'<a href="{url}" target="_blank" rel="noopener nofollow">{nom}</a>'
    T = [(None, "Abby", "https://abby.fr/", "Basique", "Pas d'envoi des factures par mail ni de déclaration Urssaf", "Annoncée avant septembre 2027", "9 € HT par mois, à l'année"),
         ("indy", "Indy", "", "Essentiel", "Devis et factures illimités, comptabilité, compte pro avec carte", "Annoncée avant septembre 2027", "9 € HT par mois, à l'année"),
         (None, "Pennylane", "https://www.pennylane.com/fr/", "Free, réservée aux micro-entreprises", "1 utilisateur, 1 200 factures par an", "Sur demande", "7 € HT par mois"),
         ("qonto", "Qonto", "", "Qonto Facturation", "Sans compte bancaire obligatoire", "Déjà ouverte", "9 € HT par mois avec le compte pro"),
         (None, "Shine", "https://www.shine.fr/", "Free", "Avec ou sans compte pro", "Annoncée", "9 € HT par mois, à l'année"),
         (None, "Tiime", "https://www.tiime.fr/", "Free", "Pas de limite de factures annoncée", "Déjà ouverte", "À partir de 9,99 € HT par mois")]
    body = section("Les 6 offres gratuites comparées", table("Par ordre alphabétique. Toutes reçoivent les factures électroniques gratuitement.", ["Outil", "Offre à 0 €", "Bon à savoir", "Émission électronique", "Première offre payante"],
                   [[lien(k, n, u), o, l, e, p] for k, n, u, o, l, e, p in T]).replace('class="answer-table"', 'class="answer-table gauche large"'),
                   f"Tarifs Indy vérifiés sur leur site le {B.MAJ_TXT}. Pour les autres, informations relevées à l'automne 2026 sur leurs pages de tarifs et d'aide, recoupées entre plusieurs comparatifs. Ces offres changent souvent : confirmez avant de vous inscrire.",
                   '<small>Les liens vers Indy et Qonto sont des liens partenaires : combien-net.fr peut recevoir une commission, sans surcoût pour vous. Les autres liens ne nous rapportent rien.</small>')
    body += section("Ce qui est obligatoire, et quand", '  <ol class="steps">\n    <li><strong>Depuis le 1er septembre 2026</strong> : pouvoir recevoir des factures électroniques, par une plateforme agréée. Les six le font gratuitement.</li>\n    <li><strong>À partir du 1er septembre 2027</strong> : émettre vos factures aux clients professionnels par la plateforme, et transmettre vos ventes aux particuliers.</li>\n  </ol>',
                    "Vous avez donc le temps de changer d'outil avant septembre 2027. Vérifiez à ce moment-là que l'émission est bien ouverte, et toujours gratuite, dans l'offre que vous avez choisie.",
                    '<a href="../facturation-electronique-micro-entrepreneur/">Le calendrier complet et les amendes</a>.')
    body += section("Laquelle choisir selon votre situation", table("", ["Vous voulez", "Regardez plutôt"], [["Seulement être en règle, sans rien payer", "N'importe laquelle des six"], ["Émettre des factures électroniques dès maintenant", "Qonto Facturation ou Tiime"], ["Factures, comptabilité et compte pro au même endroit, à 0 €", "Indy"],
                    ["Déclarer à l'Urssaf depuis l'outil", "Une offre payante, comme Abby Start"], ["Passer bientôt en société avec un expert-comptable", "Pennylane"], ["Une ou deux factures par an à des particuliers", "Un simple PDF suffit pour l'instant"]]).replace('class="answer-table"', 'class="answer-table gauche"'),
                    'Pour une facture tout de suite, sans inscription, utilisez notre <a href="../facture-auto-entrepreneur/">générateur de facture gratuit</a>. Il ne remplace pas une plateforme agréée.')
    body += section("Indy ou Abby ?", "Les deux sont des plateformes agréées avec une offre à 0 €. Chez Indy, l'offre gratuite comprend les devis et factures illimités, la comptabilité automatisée et un compte pro. Chez Abby, l'offre gratuite permet de facturer, mais l'envoi des factures par mail et la déclaration Urssaf passent par l'offre payante, à partir de 9 € HT par mois.")
    body += section("Indy ou Tiime ?", "Tiime permet déjà d'émettre des factures électroniques, alors qu'Indy l'annonçait encore pour plus tard à l'automne 2026. Indy ajoute la comptabilité et le compte pro dans son offre gratuite. Si vous facturez surtout des entreprises, l'émission compte plus ; si vous voulez suivre toute votre activité, regardez la comptabilité.")
    body += section("Qonto ou Shine ?", "Les deux sont d'abord des comptes pro en ligne. Leur outil de facturation existe à 0 € sans y ouvrir de compte. Le compte pro de Qonto commence à 9 € HT par mois avec un paiement annuel, après 30 jours d'essai. Shine a une offre de compte gratuite, Shine Free. En franchise de TVA, vous ne récupérez pas la TVA sur ces abonnements : 9 € HT vous coûtent 10,80 €.",
                    '<a href="../compte-pro-micro-entrepreneur/">Un compte pro est-il obligatoire pour vous ?</a>')
    body += section("Et Henrri, Excel ou Word ?", "Henrri est gratuit mais n'est pas lui-même une plateforme agréée : il passe par un partenaire. Excel, Word ou un carnet à souches restent utilisables pour créer une facture jusqu'au 31 août 2027. Après, ils ne suffiront plus pour vos clients professionnels.")
    faq = [("Quel logiciel de facturation gratuit pour un auto-entrepreneur ?", "Abby, Indy, Pennylane, Qonto, Shine et Tiime ont une offre à 0 € et sont des plateformes agréées. Tiime et Qonto permettaient déjà d'émettre des factures électroniques à l'automne 2026."),
           ("Le logiciel de facturation est-il obligatoire ?", "Pas le logiciel lui-même. Ce qui est obligatoire, c'est d'avoir une plateforme agréée pour recevoir vos factures depuis septembre 2026, puis pour émettre celles destinées aux professionnels à partir de septembre 2027."),
           ("Existe-t-il un logiciel de facturation gratuit de l'État ?", "Non. Le portail public gratuit a été abandonné : il faut passer par une plateforme agréée privée. La liste officielle est publiée sur impots.gouv.fr."),
           ("Peut-on changer de plateforme agréée ?", "Oui. Vous pouvez changer quand vous voulez. Exportez vos factures avant de partir : vous devez les garder 10 ans."),
           ("Une offre gratuite peut-elle devenir payante ?", "Oui, rien ne l'interdit. Choisissez un outil qui permet d'exporter vos clients et vos factures.")]
    make("logiciel-facturation-gratuit-auto-entrepreneur", "Logiciel de facturation gratuit 2027 : 6 plateformes agréées",
         "Abby, Indy, Pennylane, Qonto, Shine, Tiime : les offres à 0 € pour auto-entrepreneur comparées. Limites, émission électronique, premier prix payant.",
         "Logiciel de facturation gratuit : 6 plateformes agréées comparées", "Un auto-entrepreneur doit avoir une plateforme agréée pour ses factures électroniques. Six ont une offre à 0 €. Voici ce que chacune inclut vraiment, et ce qu'elle garde pour l'offre payante.",
         body, faq, f"{IMP}, sites des éditeurs, comparatifs consultés en décembre 2026", "Un bon outil de facturation, et des clients à facturer.")


def exemple_png():
    """Image d'exemple, dessinée à partir du même moteur que le générateur."""
    import json, pathlib, subprocess, tempfile
    r = pathlib.Path(__file__).resolve().parent.parent
    d = dict(type="facture", nom="Camille Martin", enseigne="Studio Martin", adresse="12 rue des Exemples\n37000 Tours", siret="73282932000074", mail="camille@exemple.fr", tel="", client="Boulangerie Exemple SARL", clientAdr="8 place du Marché\n37000 Tours", pro=True, clientSiren="732829320",
             numero="2027-001", date="2027-01-12", echeance="2027-02-11", delai="30", presta="du 4 au 8 janvier 2027", nature="s", tva=False, taux=20, numTva="", moyen="virement", iban="", bic="", acompte=0, notes="",
             lignes=[dict(d="Création d'un logo, deux allers-retours compris", q=1, u="forfait", p=450), dict(d="Affiche A3 pour la vitrine", q=2, u="pièce(s)", p=80), dict(d="Conseil sur place", q=1.5, u="h", p=45)])
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["node", "-e", f"const f=require({json.dumps(str(r / 'assets/facture.js'))});require('fs').writeFileSync({json.dumps(t + '/e.pdf')},f.pdf(f.miseEnPage({json.dumps(d)}),null,'Exemple'))"], check=True)
        subprocess.run(["pdftoppm", "-r", "96", "-png", "-singlefile", t + "/e.pdf", t + "/e"], check=True)
        from PIL import Image
        Image.open(t + "/e.png").convert("P", palette=Image.ADAPTIVE, colors=32).save(r / "modeles" / "exemple-facture-auto-entrepreneur-2027.png")


def main():
    exemple_png()
    for f in (facture, devis, mention, seuils, logiciels):
        f()
    sitemap(["facture-auto-entrepreneur/", "devis-auto-entrepreneur/", "tva-non-applicable-cibs/", "seuil-tva-auto-entrepreneur/", "logiciel-facturation-gratuit-auto-entrepreneur/"])
    print("5 pages facturation générées")


if __name__ == "__main__":
    main()
