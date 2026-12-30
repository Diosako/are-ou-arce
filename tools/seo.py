"""Passe SEO sur toutes les pages : navigation, fil d'Ariane, maillage interne et données structurées.

À relancer après build_net_pages.py ou build_guide.py :  python3 tools/seo.py
Le script est idempotent : il remplace ce qu'il a déjà inséré (entre les marqueurs <!--seo:...-->).
"""
import hashlib
import json
import pathlib
import re

from rubriques import POPULAIRES, RUB, rubrique

_VUES = {}


def empreinte(nom):
    """Numéro de version d'un fichier : change avec son contenu, pour que le navigateur ne garde pas l'ancien en cache."""
    if nom not in _VUES:
        d = pathlib.Path(__file__).resolve().parent.parent / "assets"
        brut = (d / nom).read_bytes() + ((d / "recherche.js").read_bytes() if nom == "site.js" else b"")
        _VUES[nom] = hashlib.sha1(brut).hexdigest()[:8]
    return _VUES[nom]


BASE = "https://combien-net.fr/"
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Pages principales : slug -> (nom court, description courte, type)
PAGES = {
    "are-ou-arce/": ("ARE ou ARCE", "Capital ARCE ou maintien de l'ARE à la création", "outil"),
    "revenu-net-micro-entrepreneur/": ("Revenu net micro-entrepreneur", "Ce qu'il reste après cotisations et impôt", "outil"),
    "tarif-journalier-freelance/": ("Tarif journalier (TJM)", "Le prix par jour à facturer pour votre revenu visé", "outil"),
    "net/": ("Net selon le chiffre d'affaires", "Tableaux de 500 € à 10 000 € par mois", "guide"),
    "brut-net-auto-entrepreneur/": ("Brut / net auto-entrepreneur", "Du chiffre d'affaires au revenu net", "guide"),
    "taux-horaire-freelance/": ("Taux horaire freelance", "Calculer son prix de l'heure", "guide"),
    "combien-facturer-freelance/": ("Combien facturer en freelance", "La méthode en 4 étapes", "guide"),
    "jours-factures-freelance/": ("Jours facturés par an", "Combien de jours facturables réellement", "guide"),
    "versement-liberatoire-micro-entreprise/": ("Versement libératoire", "Faut-il choisir cette option ?", "guide"),
    "tjm/": ("Net selon le TJM", "Le revenu mensuel de 150 € à 1 000 € par jour", "guide"),
    "tjm-ht-ou-ttc/": ("TJM HT ou TTC", "Ce qu'il faut annoncer et facturer", "guide"),
    "micro-bnc/": ("Micro-BNC 2027", "Le net et l'impôt en activité libérale", "guide"),
    "salaire-brut-net/": ("Salaire brut en net", "Non-cadre, cadre, fonction publique", "outil"),
    "brut-net/": ("Brut en net par montant", "Tableau de 1 500 € à 10 000 € brut par mois", "guide"),
    "net-en-brut/": ("Net en brut", "Le brut à demander pour le net voulu", "outil"),
    "brut-annuel/": ("Salaire annuel brut en net", "De 23 à 120 k€, sur 12, 13 ou 14 mois", "outil"),
    "augmentation-net/": ("Augmentation : le gain réel", "Après cotisations, impôt et prime d'activité", "outil"),
    "cdi-ou-freelance/": ("CDI ou freelance", "Le tarif par jour pour vivre pareil", "outil"),
    "smic-net/": ("SMIC net 2027", "Temps plein, temps partiel et 39 heures", "guide"),
    "prime-brut-net/": ("Prime brute en net", "13e mois, prime exceptionnelle, prime Macron", "outil"),
    "salaire-interim-net/": ("Salaire intérim net", "Avec IFM et congés payés", "outil"),
    "prime-precarite-cdd/": ("Prime de précarité CDD", "Le net versé à la fin du contrat", "outil"),
    "prime-activite/": ("Prime d'activité 2027", "Montant et salaire maximum", "outil"),
    "allocation-chomage/": ("Allocation chômage", "Montant net et durée selon votre salaire", "outil"),
    "taux-horaire-brut-net/": ("Taux horaire brut en net", "Le net de l'heure et du mois", "outil"),
    "heures-supplementaires-net/": ("Heures supplémentaires", "Le net avec majoration et exonération", "outil"),
    "impot-2027/": ("Impôt 2027", "Barème, décote et quotient familial", "outil"),
    "baremes-2027/": ("Barèmes 2027", "SMIC, cotisations, impôt, TVA : tout sur une page", "guide"),
    "cotisations-plateformes-2027/": ("Plateformes 2027", "Le virement après commission et Urssaf", "outil"),
    "uber-eats-urssaf-2027/": ("Uber Eats et Urssaf 2027", "Le virement et le revenu de l'heure", "outil"),
    "malt-urssaf-2027/": ("Malt et Urssaf 2027", "Le virement après commission et cotisations", "outil"),
    "acre-auto-entrepreneur/": ("ACRE 2027", "Taux, durée et cotisations économisées", "outil"),
    "plafond-auto-entrepreneur/": ("Plafond micro-entreprise 2027", "83 600 € ou 203 100 €, au prorata", "outil"),
    "micro-entrepreneur-2027/": ("Micro-entrepreneur 2027", "Ce qui change au 1er janvier", "guide"),
    "facture-auto-entrepreneur/": ("Facture gratuite", "PDF, Excel ou Word, sans compte", "outil"),
    "devis-auto-entrepreneur/": ("Devis gratuit", "PDF, Excel ou Word, prêt à signer", "outil"),
    "tva-non-applicable-cibs/": ("Mention TVA 2027", "Art. L. 233-3 du CIBS, à copier", "guide"),
    "seuil-tva-auto-entrepreneur/": ("Seuil de TVA 2027", "Quand devrez-vous la facturer ?", "outil"),
    "logiciel-facturation-gratuit-auto-entrepreneur/": ("Logiciels de facturation gratuits", "6 plateformes agréées comparées", "guide"),
    "facturation-electronique-micro-entrepreneur/": ("Facturation électronique", "Dates et obligations 2026-2027", "guide"),
    "compte-pro-micro-entrepreneur/": ("Compte pro micro-entrepreneur", "Obligatoire ou pas, et quelle offre", "guide"),
    "salaire-auto-entrepreneur/": ("Salaire auto-entrepreneur", "Le net par mois et le maximum possible", "guide"),
}

# Rubriques du bas de page et de l'accueil : (titre, pages dans l'ordre)
RUBRIQUES = [(d["nom"], [p for _, g in d["groupes"] for p in g]) for d in RUB.values()]
assert sorted(p for _, l in RUBRIQUES for p in l) == sorted(PAGES), set(PAGES) ^ {p for _, l in RUBRIQUES for p in l}

# Partenaires recommandés. « aff » = lien affilié (None tant que le programme n'est pas validé).
# Les pages guides citent le lien officiel en attendant ; l'encart sous les simulateurs n'apparaît qu'avec un lien affilié.
PARTNERS = {
    "shine":    {"nom": "Shine", "cat": "banque", "url": "https://www.shine.fr/", "aff": None,
                 "desc": "Compte pro en ligne avec une offre gratuite (Shine Free) et une plateforme agréée gratuite pour recevoir les factures électroniques."},
    "qonto":    {"nom": "Qonto", "cat": "banque", "url": "https://qonto.com/fr", "aff": "https://lb.affilae.com/r/?p=5ce4f2a2b6302009e29d84f3&amp;af=3726&amp;lp=https%3A%2F%2Fqonto.com%2Ffr%3Futm_medium%3Daffilaefr%26utm_source%3Daffiliate%26utm_campaign%3Dcombien-net-fr",
                 "desc": "Compte pro en ligne à partir de 9 € HT par mois (paiement annuel), 30 jours d'essai gratuits, facturation et pré-comptabilité."},
    "tide":     {"nom": "Tide", "cat": "banque", "url": "https://www.tide.co/fr-FR/", "aff": None,
                 "desc": "Compte pro en ligne pour indépendants et petites entreprises, ouverture depuis l'application."},
    "indy":     {"nom": "Indy", "cat": "facturation", "url": "https://www.indy.fr/", "aff": "https://www.indy.fr/?ae=2396",
                 "desc": "Offre à 0 € avec devis et factures illimités, comptabilité automatisée et compte pro. Plateforme agréée pour les factures électroniques."},
    "fraispro": {"nom": "Fraispro Micro", "cat": "facturation", "url": None, "aff": None,
                 "desc": "Logiciel de devis et factures pour auto-entrepreneurs, facturation électronique et e-reporting, dès 9 € par mois, 20 jours d'essai."},
}
OFFRES = {  # marqueur dans la page -> partenaires affichés
    "offres-banque": ["shine", "qonto", "tide", "indy"],
    "offres-facturation": ["indy", "shine", "qonto", "fraispro"],
}
OUTILS_PAGES = ["acre-auto-entrepreneur/", "plafond-auto-entrepreneur/", "malt-urssaf-2027/", "uber-eats-urssaf-2027/", "seuil-tva-auto-entrepreneur/", "tva-non-applicable-cibs/", "devis-auto-entrepreneur/", "micro-entrepreneur-2027/", "cotisations-plateformes-2027/", "revenu-net-micro-entrepreneur/", "tarif-journalier-freelance/", "are-ou-arce/", "brut-net-auto-entrepreneur/",
                "micro-bnc/", "versement-liberatoire-micro-entreprise/", "combien-facturer-freelance/", "net/", "tjm/", "salaire-auto-entrepreneur/", "taux-horaire-freelance/", "jours-factures-freelance/", "tjm-ht-ou-ttc/"]


def partner_link(p, label):
    if p["aff"]:
        return f'<a href="{p["aff"]}" target="_blank" rel="sponsored noopener">{label}</a>'
    return f'<a href="{p["url"]}" target="_blank" rel="noopener nofollow">{label}</a>'


def offres_html(keys):
    keys = [k for k in keys if PARTNERS[k]["aff"] or PARTNERS[k]["url"]]  # sans lien vérifié, pas d'affichage
    cards = "\n".join(
        f'    <div class="offre"><strong>{PARTNERS[k]["nom"]}</strong><span>{PARTNERS[k]["desc"]}</span>'
        f'{partner_link(PARTNERS[k], "Voir l\'offre " + PARTNERS[k]["nom"])}</div>'
        for k in keys)
    note = ('\n  <p class="note">Certains liens sont des liens partenaires : combien-net.fr peut recevoir une commission, sans surcoût pour vous.</p>'
            if any(PARTNERS[k]["aff"] for k in keys) else "")
    return f'<div class="offres">\n{cards}\n  </div>{note}'


def outils_html(depth):
    actifs = [k for k, p in PARTNERS.items() if p["aff"]]
    if not actifs:
        return ""
    banque = [k for k in actifs if PARTNERS[k]["cat"] == "banque"][:2]
    fact = [k for k in actifs if PARTNERS[k]["cat"] == "facturation"][:2]
    cards = "\n".join(
        f'    <div class="offre"><strong>{PARTNERS[k]["nom"]}</strong><span>{PARTNERS[k]["desc"]}</span>{partner_link(PARTNERS[k], "Voir l\'offre")}</div>'
        for k in banque + fact)
    return (f'<section class="outils">\n  <h2>Les outils pour gérer votre micro-entreprise</h2>\n'
            f'  <p>Compte dédié obligatoire au-delà de 10 000 € de chiffre d\'affaires deux ans de suite, factures électroniques depuis septembre 2026 : '
            f'voir <a href="{"../" * depth}compte-pro-micro-entrepreneur/">quel compte choisir</a> et <a href="{"../" * depth}facturation-electronique-micro-entrepreneur/">les obligations de facturation</a>.</p>\n'
            f'  <div class="offres">\n{cards}\n  </div>\n'
            f'  <p class="note">Liens partenaires : combien-net.fr peut recevoir une commission, sans surcoût pour vous.</p>\n</section>')

# Google AdSense : renseigner l'identifiant éditeur (ex. "ca-pub-1234567890123456") pour activer les annonces automatiques
# sur toutes les pages et générer ads.txt. None = aucune publicité, ads.txt supprimé.
ADSENSE_ID = "ca-pub-8619584213276132"


def adsense_tag():
    return (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_ID}" '
            f'crossorigin="anonymous"></script>')


def write_ads_txt():
    f = ROOT / "ads.txt"
    if ADSENSE_ID:
        f.write_text(f"google.com, {ADSENSE_ID.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    elif f.exists():
        f.unlink()


def polices(depth):
    return f'<link rel="preload" href="{rel(depth, "")}assets/schibsted-latin.woff2" as="font" type="font/woff2" crossorigin>'

# Simulateurs où le résultat parle d'une activité indépendante : une ligne partenaire juste sous la fiche,
# au moment où le visiteur voit son net (c'est là qu'il se demande comment se lancer).
AFF_PAGES = ["cdi-ou-freelance/", "acre-auto-entrepreneur/", "plafond-auto-entrepreneur/", "malt-urssaf-2027/", "seuil-tva-auto-entrepreneur/", "cotisations-plateformes-2027/", "revenu-net-micro-entrepreneur/", "tarif-journalier-freelance/", "are-ou-arce/", "micro-bnc/"]


def aff_html():
    q, i = PARTNERS["qonto"], PARTNERS["indy"]
    return ('<p class="aff">Pour encaisser vos clients, un compte dédié devient vite obligatoire : '
            f'{partner_link(q, "Qonto, 30 jours d\'essai")} pour le compte pro, '
            f'{partner_link(i, "Indy, offre à 0 €")} pour les devis, les factures et la comptabilité. '
            '<small>Liens partenaires, sans surcoût pour vous.</small></p>')


APPS = {
    "are-ou-arce/": "Simulateur ARE ou ARCE 2027",
    "revenu-net-micro-entrepreneur/": "Simulateur de revenu net micro-entrepreneur 2027",
    "tarif-journalier-freelance/": "Calculateur de tarif journalier freelance 2027",
    "salaire-brut-net/": "Simulateur salaire brut en net 2027",
    "micro-bnc/": "Simulateur micro-BNC 2027",
    "taux-horaire-brut-net/": "Convertisseur taux horaire brut en net 2027",
    "heures-supplementaires-net/": "Calculateur d'heures supplémentaires net 2027",
    "impot-2027/": "Simulateur impôt sur le revenu 2027",
    "cotisations-plateformes-2027/": "Simulateur de virement des plateformes 2027",
    "net-en-brut/": "Convertisseur salaire net en brut 2027",
    "acre-auto-entrepreneur/": "Simulateur ACRE auto-entrepreneur 2027",
    "plafond-auto-entrepreneur/": "Simulateur de plafond auto-entrepreneur 2027",
    "uber-eats-urssaf-2027/": "Simulateur de revenus de livreur après Urssaf 2027",
    "malt-urssaf-2027/": "Simulateur de virement freelance après Urssaf 2027",
    "brut-annuel/": "Simulateur salaire annuel brut en net 2027",
    "prime-brut-net/": "Simulateur prime brute en net 2027",
    "salaire-interim-net/": "Simulateur salaire intérim net 2027",
    "prime-precarite-cdd/": "Calculateur de prime de précarité CDD 2027",
    "cdi-ou-freelance/": "Simulateur CDI ou freelance 2027",
    "augmentation-net/": "Simulateur d'augmentation de salaire 2027",
    "prime-activite/": "Simulateur de prime d'activité 2027",
    "allocation-chomage/": "Simulateur d'allocation chômage 2027",
    "facture-auto-entrepreneur/": "Générateur de facture auto-entrepreneur 2027",
    "devis-auto-entrepreneur/": "Générateur de devis auto-entrepreneur 2027",
    "seuil-tva-auto-entrepreneur/": "Simulateur de seuil de TVA auto-entrepreneur 2027",
}
# Étiquette de la fiche de calcul quand ce n'est pas « Barèmes 2027 »
FICHES = {"are-ou-arce/": "Règles France Travail 2027", "impot-2027/": "Barème de l'impôt 2027", "prime-activite/": "Barème CAF en vigueur", "allocation-chomage/": "Règles Unédic en vigueur"}


MAJ = "2026-12-25"
SANS_BAREME = ("facture-auto-entrepreneur/", "devis-auto-entrepreneur/", "logiciel-facturation-gratuit-auto-entrepreneur/", "facturation-electronique-micro-entrepreneur/", "compte-pro-micro-entrepreneur/", "tva-non-applicable-cibs/")
SITE = ("confidentialite/", "a-propos/", "contact/", "integrer/")  # pages sans barème ni maillage
MAJ_TXT = "25 décembre 2026"
# Pages non revues lors du passage aux barèmes 2027 : slug -> (date ISO, date en toutes lettres)
MAJ_PAGES = {
    
}

# Réponse courte placée juste sous le titre : format visé par l'encadré « position zéro » de Google et par les réponses IA.
ANSWERS = {
    "cdi-ou-freelance/": ("Quel TJM pour gagner autant qu'en CDI ?",
         "<p>Pour garder autant qu'avec <strong>3 000 € brut</strong> par mois en CDI, une personne seule doit facturer environ <strong>212 € par jour</strong> en activité libérale ou 191 € en services, sur 180 jours par an. Comptez 176 € pour 2 500 € brut et 279 € pour 4 000 €. Frais et avantages perdus en plus.</p>"),
    "augmentation-net/": ("Combien reste-t-il d'une augmentation ?",
         "<p>Sur 100 € brut d'augmentation, une personne seule garde environ <strong>67 € au SMIC</strong>, <strong>36 € entre 2 200 € et 2 600 € brut</strong> par mois et 67 € à 3 000 €, une fois retirés les cotisations, l'impôt et la baisse de la prime d'activité. Aide au logement non comptée.</p>"),
    "net-en-brut/": ("Comment passer du net au brut ?",
         "<p>Dans le privé, divisez le net avant impôt par <strong>0,79</strong> tant que le brut ne dépasse pas 4 075 € par mois. Pour 2 000 € net : 2 000 ÷ 0,7916 = <strong>2 527 € brut par mois</strong>, soit 30 318 € brut par an. Pour un fonctionnaire titulaire, il faut environ 2 476 € brut.</p>"),
    "acre-auto-entrepreneur/": ("Que donne l'ACRE en 2027 ?",
         "<p>L'ACRE retire <strong>25 % des cotisations sociales</strong> pendant 9 à 12 mois. Le taux passe de 21,2 % à <strong>15,9 % en services</strong>, de 25,6 % à <strong>19,2 % en libéral</strong> et de 12,3 % à <strong>9,3 % en vente</strong>. Il faut la demander à l'Urssaf dans les 60 jours après le début d'activité.</p>"),
    "plafond-auto-entrepreneur/": ("Quel est le plafond de chiffre d'affaires en 2027 ?",
         "<p><strong>83 600 € par an</strong> pour les services et les activités libérales, <strong>203 100 €</strong> pour la vente, la restauration et l'hôtellerie. La première année, le plafond se calcule au prorata des jours d'activité. Le statut n'est perdu qu'après deux années de suite au-dessus.</p>"),
    "uber-eats-urssaf-2027/": ("Combien reste-t-il après l'Urssaf chez Uber Eats ?",
         "<p>Il reste <strong>78,6 % de vos courses</strong> : la plateforme retient 21,2 % de cotisations et 0,2 % de formation. Pour 300 € de courses, le virement est de <strong>236 €</strong>, ou 252 € avec l'ACRE obtenue depuis juillet 2026. Vos frais (essence, vélo, téléphone) restent à votre charge.</p>"),
    "malt-urssaf-2027/": ("Combien reçoit un freelance Malt après l'Urssaf ?",
         "<p>En activité libérale avec 10 % de commission, il reste <strong>64,2 % du montant payé par le client</strong>. Pour une mission à 2 000 € : 200 € de commission, 516 € de cotisations et formation, donc un virement de <strong>1 284 €</strong>. Les cotisations portent sur les 2 000 €, commission comprise.</p>"),
    "brut-annuel/": ("Comment calculer le net mensuel d'un salaire annuel ?",
         "<p>Divisez le brut annuel par le nombre de salaires, puis multipliez par <strong>0,79</strong>. Pour 35 000 € brut par an : 35 000 ÷ 12 × 0,79 donne environ <strong>2 309 € net par mois</strong> avant impôt, ou 2 131 € sur 13 mois.</p>"),
    "prime-brut-net/": ("Combien reste-t-il d'une prime brute ?",
         "<p>Dans le privé, il reste environ <strong>79 % de la prime</strong> avant impôt : 1 000 € brut donnent <strong>792 € net</strong>. Un fonctionnaire titulaire garde environ 85 %. La prime de partage de la valeur peut, elle, être versée sans aucune retenue.</p>"),
    "salaire-interim-net/": ("Comment calculer un salaire net en intérim ?",
         "<p>Multipliez le taux horaire par les heures, ajoutez <strong>10 % d'indemnité de fin de mission</strong>, puis <strong>10 % de congés payés</strong> sur le tout, et retirez environ 21 % de cotisations. En une fois : <strong>brut de base × 1,21 × 0,79</strong>, soit environ 96 % du brut de base.</p>"),
    "prime-precarite-cdd/": ("Comment calculer la prime de fin de CDD ?",
         "<p>Additionnez tous vos salaires bruts du contrat et prenez <strong>10 %</strong> (6 % dans certaines branches). Pour 6 mois à 2 000 € brut : 12 000 × 10 % = <strong>1 200 € brut, soit 950 € net</strong> avant impôt. Les congés non pris s'ajoutent.</p>"),
    "prime-activite/": ("Quel montant de prime d'activité en 2027 ?",
         "<p>Une personne seule au SMIC, sans aide au logement, touche environ <strong>221 € par mois</strong>. La prime s'arrête vers <strong>2 150 € net par mois</strong> pour une personne seule et vers 2 950 € pour un couple avec un seul salaire. Elle dépend de tous les revenus du foyer.</p>"),
    "allocation-chomage/": ("Combien touche-t-on au chômage ?",
         "<p>L'allocation brute vaut au moins <strong>57 % du salaire brut</strong>, un peu plus pour les petits salaires. Après un emploi stable à temps plein : environ <strong>1 095 € net par mois après un SMIC</strong>, 1 332 € après 2 500 € brut et 1 830 € après 3 500 € brut.</p>"),
    "salaire-auto-entrepreneur/": ('Quel salaire net pour un auto-entrepreneur ?',
         "<p>Le salaire net d'un auto-entrepreneur correspond à son chiffre d'affaires moins les cotisations (12,4 % en vente, 21,4 % en services, 25,8 % en libéral, formation professionnelle comprise). Pour 3 000 € encaissés par mois, il reste avant impôt <strong>2 628 € en vente</strong>, <strong>2 358 € en services</strong> et <strong>2 226 € en libéral</strong>. Le salaire net maximum, au plafond du régime, tourne autour de <strong>5 476 € par mois en services</strong> et <strong>5 170 € en libéral</strong>.</p>"),
    "are-ou-arce/": ("ARE ou ARCE : laquelle choisir ?",
         "<p><strong>L'ARCE</strong> vous verse en capital 60 % de vos droits au chômage restants (moins 3 % de participation aux retraites complémentaires), en deux fois : à la création puis six mois plus tard. Pour 2 500 € brut par mois, cela fait environ 14 900 € après un licenciement et 12 400 € après une rupture conventionnelle. "
         "<strong>Le maintien de l'ARE</strong> continue de vous verser votre allocation chaque mois, réduite de 70 % de votre revenu (chiffre d'affaires après abattement). "
         "L'ARCE convient si vous avez besoin d'argent pour lancer l'activité ou si vous visez vite un bon chiffre d'affaires ; le maintien de l'ARE protège mieux si vos revenus démarrent lentement.</p>"),
    "revenu-net-micro-entrepreneur/": ("Combien reste-t-il net à un micro-entrepreneur en 2027 ?",
         "<p>Après cotisations sociales, formation professionnelle et versement libératoire, un micro-entrepreneur garde environ <strong>72 % de son chiffre d'affaires en activité libérale</strong>, <strong>77 % en prestation de services</strong> et <strong>87 % en vente de marchandises</strong>, avant ses frais professionnels.</p>"
         "<table class=\"answer-table\"><thead><tr><th>Activité</th><th>Prélèvements</th><th>Net pour 1 000 € encaissés</th></tr></thead><tbody>"
         "<tr><td>Libéral (BNC)</td><td>28 %</td><td>720 €</td></tr><tr><td>Services (BIC)</td><td>23,1 %</td><td>769 €</td></tr><tr><td>Vente</td><td>13,4 %</td><td>866 €</td></tr></tbody></table>"),
    "tarif-journalier-freelance/": ("Comment calculer son tarif journalier (TJM) en freelance ?",
         "<p><strong>TJM = (revenu net mensuel visé + frais mensuels) × 12 ÷ (1 − taux de prélèvement) ÷ nombre de jours facturés par an.</strong> "
         "Exemple : pour toucher 2 000 € net par mois en prestation de services (23,1 % de prélèvements avec versement libératoire) sur 180 jours facturés, il faut 31 209 € de chiffre d'affaires, soit <strong>environ 173 € par jour</strong>.</p>"
         "<div class=\"table-wrap\"><table class=\"answer-table\"><caption>TJM minimum selon le net visé (180 jours facturés par an, versement libératoire, sans frais)</caption>"
         "<thead><tr><th>Net visé par mois</th><th>Prestation de services (BIC)</th><th>Activité libérale (BNC)</th></tr></thead><tbody>"
         "<tr><td>1 500 €</td><td>130 €</td><td>139 €</td></tr>"
         "<tr><td>2 000 €</td><td>173 €</td><td>185 €</td></tr>"
         "<tr><td>2 500 €</td><td>216 €</td><td>231 €</td></tr>"
         "<tr><td>3 000 €</td><td>260 €</td><td>278 €</td></tr>"
         "<tr><td>4 000 €</td><td>346 €</td><td>370 €</td></tr></tbody></table></div>"
         "<p>Vous connaissez déjà votre tarif ? Les tableaux <a href=\"../tjm/\">net mensuel selon le TJM</a> donnent le résultat de 150 € à 1 000 € par jour.</p>"),
    "taux-horaire-freelance/": ("Comment calculer son taux horaire en freelance ?",
         "<p>Calculez d'abord votre tarif journalier, puis divisez-le par le nombre d'heures facturées dans une journée (souvent 7). "
         "Exemple : 2 000 € net visés par mois en prestation de services, 180 jours facturés par an, donnent un TJM d'environ 173 €, soit <strong>un taux horaire d'environ 25 €</strong>.</p>"),
    "combien-facturer-freelance/": ("Combien facturer en freelance ?",
         "<ol><li>Fixez le revenu net mensuel que vous voulez toucher, frais compris.</li>"
         "<li>Comptez vos jours réellement facturés par an (135 à 180 pour 3 à 4 jours par semaine).</li>"
         "<li>Calculez votre prix plancher en ajoutant cotisations et impôt (23 % à 28 % du chiffre d'affaires selon l'activité).</li>"
         "<li>Comparez avec les tarifs de votre marché et ajustez vers le haut si possible.</li></ol>"),
    "jours-factures-freelance/": ("Combien de jours facture un freelance par an ?",
         "<p>Un freelance qui facture <strong>4 jours par semaine</strong> et s'arrête 7 semaines dans l'année (congés, jours fériés, creux) facture <strong>180 jours par an</strong>. "
         "À 3 jours facturés par semaine, on tombe à 135 jours. Le reste du temps part en prospection, devis, administratif et formation.</p>"),
    "brut-net-auto-entrepreneur/": ("Comment passer du brut au net en auto-entrepreneur ?",
         "<p>En micro-entreprise, le « brut » est votre chiffre d'affaires encaissé. Retirez-en les cotisations sociales (12,3 % en vente, 21,2 % en services, 25,6 % en libéral) et la formation professionnelle (0,1 % à 0,3 %). "
         "Pour 2 000 € encaissés, il reste avant impôt <strong>1 752 € en vente</strong>, <strong>1 574 € en services</strong> et <strong>1 484 € en libéral</strong>.</p>"),
    "versement-liberatoire-micro-entreprise/": ("Le versement libératoire est-il intéressant ?",
         "<p>En général, <strong>oui si votre foyer est imposable</strong> (tranche à 11 % ou plus) : le versement libératoire coûte 1 % du chiffre d'affaires en vente, 1,7 % en services et 2,2 % en libéral, moins que l'impôt au barème dans la plupart des cas. "
         "<strong>Non si vous êtes non imposable</strong> : vous paieriez un impôt que vous ne devriez pas. L'option est réservée aux foyers sous un plafond de revenu fiscal de référence.</p>"),
    "salaire-brut-net/": ("Comment calculer son salaire net à partir du brut ?",
         "<p>Dans le privé, multipliez le brut par <strong>0,79</strong> : les cotisations légales prennent environ 20,8 % du salaire tant qu'il ne dépasse pas 4 075 € par mois. Retirez ensuite votre part de mutuelle. "
         "Exemple : <strong>2 500 € brut donnent 1 979 € net</strong> avant impôt en 2027, que vous soyez cadre ou non-cadre à un euro près.</p>"),
    "facturation-electronique-micro-entrepreneur/": ("La facturation électronique est-elle obligatoire pour un micro-entrepreneur ?",
         "<p><strong>Oui.</strong> Depuis le <strong>1er septembre 2026</strong>, toute micro-entreprise doit pouvoir <strong>recevoir</strong> les factures électroniques de ses fournisseurs via une plateforme agréée, y compris en franchise de TVA. "
         "À partir du <strong>1er septembre 2027</strong>, elle devra aussi <strong>émettre</strong> ses factures aux clients professionnels en format électronique et transmettre ses données de vente (e-reporting).</p>"),
    "compte-pro-micro-entrepreneur/": ("Le compte pro est-il obligatoire pour un micro-entrepreneur ?",
         "<p><strong>Non, une offre bancaire « pro » n'est pas obligatoire.</strong> Un <strong>compte dédié</strong> à l'activité (qui peut être un second compte personnel) devient obligatoire quand le chiffre d'affaires dépasse <strong>10 000 € pendant 2 années civiles consécutives</strong>. "
         "Pour une activité commerciale (vente, achat-revente), le compte dédié est obligatoire dès le départ.</p>"),
    "net/": ("Combien reste-t-il net selon le chiffre d'affaires ?",
         "<p>Pour <strong>1 000 € de chiffre d'affaires mensuel</strong>, un micro-entrepreneur garde environ <strong>720 € en activité libérale</strong>, <strong>769 € en prestation de services</strong> et <strong>866 € en vente de marchandises</strong>, après cotisations, formation et versement libératoire (barèmes 2027). Les tableaux ci-dessous donnent le résultat de 500 € à 7 000 € par mois.</p>"),
}


# Image affichée quand un lien est partagé (assets/partage/, créées par build_visuels.py). Pages sans visuel propre -> visuel le plus proche, sinon celui de l'accueil.
VISUELS = {"net": "revenu-net-micro-entrepreneur", "brut-net-auto-entrepreneur": "revenu-net-micro-entrepreneur", "salaire-auto-entrepreneur": "revenu-net-micro-entrepreneur",
           "micro-bnc": "revenu-net-micro-entrepreneur", "versement-liberatoire-micro-entreprise": "revenu-net-micro-entrepreneur", "cotisations-plateformes-2027": "revenu-net-micro-entrepreneur",
           "tjm": "tarif-journalier-freelance", "tjm-ht-ou-ttc": "tarif-journalier-freelance", "taux-horaire-freelance": "tarif-journalier-freelance",
           "combien-facturer-freelance": "tarif-journalier-freelance", "jours-factures-freelance": "tarif-journalier-freelance",
           "devis-auto-entrepreneur": "facture-auto-entrepreneur", "logiciel-facturation-gratuit-auto-entrepreneur": "facture-auto-entrepreneur", "facturation-electronique-micro-entrepreneur": "facture-auto-entrepreneur",
           "seuil-tva-auto-entrepreneur": "plafond-auto-entrepreneur", "micro-entrepreneur-2027": "plafond-auto-entrepreneur"}


def visuel(slug):
    n = slug.split("/")[0] or "accueil"
    n = VISUELS.get(n, n)
    return n if (ROOT / "assets" / "partage" / f"{n}.png").exists() else "accueil"


def block(name, content):
    return f"<!--seo:{name}-->{content}<!--/seo:{name}-->"


def put(html, name, content, anchor, before=True):
    """Remplace le bloc s'il existe, sinon l'insère avant/après l'ancre."""
    pat = re.compile(rf"<!--seo:{name}-->.*?<!--/seo:{name}-->", re.S)
    b = block(name, content)
    if pat.search(html):
        return pat.sub(lambda m: b, html)
    if anchor not in html:
        return html
    return html.replace(anchor, b + "\n" + anchor if before else anchor + "\n" + b, 1)


def rel(depth, slug):
    return "../" * depth + slug if slug else ("../" * depth or "./")


def crumbs(slug, title):
    """Liste (nom, slug) du fil d'Ariane pour une page."""
    items = [("Accueil", "")]
    for hub in ("net/", "tjm/", "brut-net/", "net-en-brut/", "brut-annuel/", "smic-net/"):
        if slug.startswith(hub) and slug != hub:
            items.append((PAGES[hub][0], hub))
    rub = rubrique(slug) if slug else None
    if rub and rub != slug:
        items.insert(1, (RUB[rub]["nom"], rub))
    if slug in RUB:
        title = RUB[slug]["nom"]
    if slug:
        items.append((PAGES.get(slug, (title,))[0], slug))
    return items


def typo_texte(t):
    t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u202f", t)
    t = re.sub(r"(?<=\S) (?=[:?!»€%;])", "\u00a0", t).replace("« ", "«\u00a0")
    return re.sub(r"(?<![\w-])L\.[ \u00a0](2[23]3-3)", '<span class="nb">L.\u00a0\\1</span>', t)


def typo_titre(m):
    """Dans un titre, les mots à trait d'union ne sont pas coupés en fin de ligne."""
    dedans = re.sub(r"(<[^>]+>)|(?<![\w-])([^\W\d]\w*(?:-\w+)+)(?![\w-])", lambda x: x.group(1) or (f'<span class="nb">{x.group(2)}</span>' if len(x.group(2)) < 21 else x.group(2)), m.group(2))
    return m.group(1) + dedans + m.group(3)


def typo(html):
    """Agit sur le texte visible du corps de page, jamais sur les scripts, les styles ni les attributs."""
    i = html.index("<body")
    parts = re.split(r"(<script.*?</script>|<style.*?</style>)", html[i:], flags=re.S)
    for k, p in enumerate(parts):
        if p.startswith(("<script", "<style")):
            continue
        p = re.sub(r'(?:<span class="nb">)+([^<]*)(?:</span>)+', r"\1", p)
        p = re.sub(r"(<h[12]>)(.*?)(</h[12]>)", typo_titre, p, flags=re.S)
        parts[k] = re.sub(r">([^<]+)(?=<)", lambda m: ">" + typo_texte(m.group(1)), p)
    return html[:i] + "".join(parts)


def process(path):
    html = path.read_text(encoding="utf-8")
    html = html.replace('<div class="wrap" role="main">', '<div class="wrap">')  # remis à la fin
    if 'http-equiv="refresh"' in html or '<div class="wrap">' not in html:
        return False
    slug = path.parent.relative_to(ROOT).as_posix() + "/"
    slug = "" if slug == "./" else slug
    depth = slug.count("/")
    title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
    h1 = re.search(r"<h1>(.*?)</h1>", html, re.S)
    h1 = re.sub("<[^>]+>", "", h1.group(1)) if h1 else title
    h1 = h1.replace("\u00a0", " ").split(" : ")[0]  # libellé court pour le fil d'Ariane

    # Typographie : espaces insécables devant « : ? ! » € et %, dans les nombres, et mots à trait d'union non coupés dans les titres
    html = typo(html)

    # 00. Normalisations du gabarit (refonte bulletin de paie) : polices allégées, pas d'étiquette au-dessus du titre
    html = re.sub(r'<link rel="preconnect" href="https://fonts\.[^>]*>\s*', "", html)
    html = re.sub(r'<link href="https://fonts.googleapis.com/css2\?[^"]*" rel="stylesheet">', lambda m: polices(depth), html)
    html = re.sub(r'\s*<span class="tag">.*?</span>', "", html)
    if '<div class="results" aria-live="polite">' in html:
        html = put(html, "sheet", '<div class="sheet-head"><strong>Détail du calcul</strong><span>' + FICHES.get(slug, "Barèmes 2027") + '</span></div>',
                   '<div class="results" aria-live="polite">', before=False)
    if slug in AFF_PAGES:
        m = re.search(r'<div class="verdict" id="verdict"></div>\s*(<p class="note">[^<]{12})', html)
        html = put(html, "aff", aff_html(), next((a for a in ('<p class="note">Estimation', '<p class="note">Montants bruts') if a in html), m.group(1) if m else '<p class="note">Les cotisations se calculent'))

    # 0a. Balises Open Graph / Twitter (aperçu des liens partagés)
    dm = re.search(r'<meta name="description" content="([^"]*)"', html)
    ogt = re.sub(r"\s+", " ", title).strip().replace('"', "&quot;")
    ogd = dm.group(1) if dm else ""
    og = (f'<meta property="og:type" content="website"><meta property="og:site_name" content="Combien Net">'
          f'<meta property="og:locale" content="fr_FR"><meta property="og:title" content="{ogt}">'
          f'<meta property="og:description" content="{ogd}"><meta property="og:url" content="{BASE + slug}">'
          f'<meta property="og:image" content="{BASE}assets/partage/{visuel(slug)}.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
          f'<meta name="twitter:card" content="summary_large_image"><meta name="robots" content="max-image-preview:large">')
    html = put(html, "og", og, "</head>")

    # 0a. Protection : pas de module externe, pas de formulaire envoyé ailleurs, pas d'adresse de base détournée, tout en https
    if 'http-equiv="Content-Security-Policy"' not in html:
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="object-src \'none\'; base-uri \'none\'; form-action \'self\'; upgrade-insecure-requests">', 1)

    # 0b. Annonces Google AdSense (automatiques), seulement si l'identifiant éditeur est renseigné
    if ADSENSE_ID:
        html = put(html, "adsense", adsense_tag(), "</head>")
    else:
        html = re.sub(r"<!--seo:adsense-->.*?<!--/seo:adsense-->\n?", "", html, flags=re.S)

    # 1. En-tête du site : marque, cinq rubriques, recherche
    html = re.sub(r"<!--seo:nav-->.*?<!--/seo:nav-->\n?", "", html, flags=re.S)
    ici = rubrique(slug) if slug else None
    nav = (f'<div class="tete"><div class="in"><a class="brand" href="{rel(depth, "")}">combien-<b>net</b>.fr</a><nav class="menu" aria-label="Navigation principale">'
           + "".join(f'<a href="{rel(depth, r)}"{" aria-current=\"true\"" if r == ici else ""}>{d["menu"]}</a>' for r, d in RUB.items())
           + f'</nav><a class="chercher" href="{rel(depth, "")}#outils"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="9" r="6"/><path d="m14 14 4 4"/></svg>Rechercher</a></div></div>')
    html = html.replace('<div class="wrap">', block("nav", nav) + '\n<div class="wrap">', 1)
    html = put(html, "js", f'<script defer src="{rel(depth, "")}assets/site.js"></script>', "</head>")

    # 2. Fil d'Ariane visible + JSON-LD (sauf accueil)
    items = crumbs(slug, h1)
    if slug:
        vis = " › ".join(
            f'<a href="{rel(depth, s)}">{n}</a>' if i < len(items) - 1 else f'<span aria-current="page">{n if s in PAGES or s in RUB else h1}</span>'
            for i, (n, s) in enumerate(items))
        html = put(html, "crumbs", f'<nav class="crumbs" aria-label="Fil d\'Ariane">{vis}</nav>', "<header>")
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": (n if (s in PAGES or s in RUB or i < len(items) - 1) else h1), "item": BASE + s}
        for i, (n, s) in enumerate(items)]}] if slug else []

    # 3. Données structurées : site (accueil) et outils
    if not slug:
        ld.append({"@context": "https://schema.org", "@type": "WebSite", "name": "Combien Net", "alternateName": ["combien-net.fr", "Combien-Net", "CombienNet"], "url": BASE, "inLanguage": "fr-FR"})
    if slug in APPS:
        desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        ld.append({"@context": "https://schema.org", "@type": "WebApplication", "name": APPS[slug], "url": BASE + slug,
                   "description": desc, "applicationCategory": "FinanceApplication", "operatingSystem": "Tous navigateurs",
                   "inLanguage": "fr-FR", "isAccessibleForFree": True,
                   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}})

    # 3 bis. Date de mise à jour visible et dans les données structurées
    maj, maj_txt = MAJ_PAGES.get(slug, (MAJ, MAJ_TXT))
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    ld.append({"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": BASE + slug, "inLanguage": "fr-FR",
               "description": desc.group(1) if desc else "", "dateModified": maj,
               "publisher": {"@type": "Organization", "name": "combien-net.fr", "url": BASE}})
    payload = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    html = put(html, "ld", payload, "</head>")
    if slug in SITE:
        html = re.sub(r"<!--seo:maj-->.*?<!--/seo:maj-->\n?", "", html, flags=re.S)
    else:
        html = put(html, "maj", f'<p class="maj">Mis à jour le <time datetime="{maj}">{maj_txt}</time>{", barèmes 2027" if slug not in MAJ_PAGES and slug not in SANS_BAREME else ""}</p>', "</header>")

    # 3 ter. Réponse courte sous le titre
    if slug in ANSWERS:
        q, a = ANSWERS[slug]
        bloc = f'<section class="answer" aria-label="Réponse courte">\n  <h2>{q}</h2>\n  {a}\n</section>'
        if slug in APPS:  # sur les simulateurs, l'outil reste en haut : la réponse vient juste après
            html = re.sub(r"<!--seo:answer-->.*?<!--/seo:answer-->\n?", "", html, flags=re.S)
            html = html.replace("\n<section>", "\n" + block("answer", bloc) + "\n<section>", 1)
        else:
            html = put(html, "answer", bloc, "</header>", before=False)

    # 3 quater. Offres partenaires dans les guides, encart outils sous les simulateurs
    for name, keys in OFFRES.items():
        full = re.compile(rf"<!--seo:{name}-->.*?<!--/seo:{name}-->", re.S)
        if full.search(html):
            html = full.sub(lambda m: block(name, offres_html(keys)), html)
        elif f"<!--seo:{name}-->" in html:
            html = html.replace(f"<!--seo:{name}-->", block(name, offres_html(keys)), 1)
    if slug in OUTILS_PAGES or slug.startswith(("net/", "tjm/")):  # pages par montant : les mieux classées sur Google
        o = outils_html(depth)
        if o:
            html = put(html, "outils", o, '<div class="cta">')
        else:
            html = re.sub(r"<!--seo:outils-->.*?<!--/seo:outils-->\n?", "", html, flags=re.S)

    # 4. Corps de page : sommaire à gauche, contenu à droite
    html = re.sub(r"<!--seo:(all|corps|fincorps|pied|legal)-->.*?<!--/seo:\1-->\n?", "", html, flags=re.S)
    html = re.sub(r'<h2 id="s-\d+">', "<h2>", html)
    if re.match(r"(net|tjm)/.", slug):  # une ligne partenaire après le résultat, avant la troisième partie de la page
        html = re.sub(r"<!--seo:affligne-->.*?<!--/seo:affligne-->\n?", "", html, flags=re.S)
        debuts = [m.start() for m in re.finditer(r"<section>", html)]
        html = html[:debuts[2]] + block("affligne", aff_html()) + "\n" + html[debuts[2]:]
    if slug:  # remplacé par « Calculs proches »
        html = re.sub(r"<section>\s*<h2>(?:Autres simulateurs|Autres outils)[^<]*</h2>(?:(?!</section>).)*</section>\n*", "", html, flags=re.S)

    def aligner(m):  # colonnes de texte : alignées à gauche, seuls les montants vont à droite
        cel = [re.sub("<[^>]+>", "", c) for r in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S) for c in re.findall(r"<td>(.*?)</td>", r, re.S)[1:]]
        return ('<table class="answer-table gauche">' if any(len(c) > 32 for c in cel) else '<table class="answer-table">') + m.group(1) + "</table>"
    html = re.sub(r'<table class="answer-table">(.*?)</table>', aligner, html, flags=re.S)
    if slug and slug not in RUB:
        proches = ""
        if slug not in SITE:
            r = rubrique(slug)
            hub = slug.split("/")[0] + "/"
            groupe = next(g for _, g in RUB[r]["groupes"] if hub in g)
            tous = [p for _, g in RUB[r]["groupes"] for p in g]
            choix = [p for p in dict.fromkeys(groupe + RUB[r]["vedettes"] + tous) if p != slug][:4]
            if r == "salarie/" and slug != "augmentation-net/" and "augmentation-net/" not in choix:  # simulateur sans autre lien entrant
                choix.insert(2, "augmentation-net/")
            proches = ('<section class="proches">\n  <h2>Calculs proches</h2>\n  <ul class="outils-liste">\n'
                       + "\n".join(f'    <li><a href="{rel(depth, p)}"><strong>{PAGES[p][0]}</strong><span>{PAGES[p][1]}</span></a></li>' for p in choix)
                       + f'\n  </ul>\n  <p><a class="tout" href="{rel(depth, r)}">Tous les outils « {RUB[r]["nom"]} »</a></p>\n</section>\n')
        deb = re.search(r"\n(?:<!--seo:answer-->)?<section", html)
        fin = html.index("<footer>")
        avant, corps, apres = html[:deb.start() + 1], html[deb.start() + 1:fin], html[fin:]
        k, liens = [0], []

        def ancre(m):
            k[0] += 1
            liens.append((k[0], re.sub("<[^>]+>", "", m.group(2))))
            return f'{m.group(1)}<h2 id="s-{k[0]}">{m.group(2)}</h2>'
        corps = re.sub(r'(<section(?: class="(?:faq|outils)")?>\s*)<h2>(.*?)</h2>', ancre, corps, flags=re.S)
        som = ('<nav class="sommaire" aria-label="Sur cette page"><p>Sur cette page</p>' + "".join(f'<a href="#s-{i}">{x}</a>' for i, x in liens) + "</nav>") if len(liens) > 1 else '<div class="sommaire"></div>'
        html = avant + block("corps", f'<div class="corps">{som}<div class="contenu">') + "\n" + corps + block("fincorps", proches + "</div></div>") + "\n" + apres

    # 5. Pied de page du site
    ul = lambda l: "<ul>" + "".join(f'<li><a href="{rel(depth, p)}">{n}</a></li>' for p, n in l) + "</ul>"
    pied = ('<div class="pied"><div class="in"><div class="mot"><a class="brand" href="' + rel(depth, "") + '">combien-<b>net</b>.fr</a><p>Site indépendant, sans lien avec l\'administration. Estimations indicatives, calculées dans votre navigateur.</p></div>'
            + "<div><h2>Rubriques</h2>" + ul([(r, d["nom"]) for r, d in RUB.items()]) + "</div>"
            + "<div><h2>Les plus utiles</h2>" + ul([(p, PAGES[p][0]) for p in POPULAIRES]) + "</div>"
            + "<div><h2>Le site</h2>" + ul([("baremes-2027/", "Barèmes 2027"), ("integrer/", "Simulateur pour votre site"), ("a-propos/", "À propos"), ("contact/", "Contact"), ("confidentialite/", "Confidentialité et cookies")]) + "</div></div></div>")
    html = re.sub(r"</footer>\s*</div>\n?", lambda m: "</footer>\n</div>\n" + block("pied", pied) + "\n", html, count=1)

    # Zone principale de la page, pour les lecteurs d'écran et les robots
    html = html.replace('<div class="wrap">', '<div class="wrap" role="main">', 1)

    html = re.sub(r'(assets/)([\w-]+\.(?:css|js))(?:\?v=\w+)?(?=")', lambda m: m.group(1) + m.group(2) + "?v=" + empreinte(m.group(2)), html)
    path.write_text(typo(html), encoding="utf-8")
    return True


def main():
    write_ads_txt()
    n = sum(process(p) for p in sorted(ROOT.rglob("index.html")) if ".git" not in p.parts)
    print(n, "pages traitées")


if __name__ == "__main__":
    main()
