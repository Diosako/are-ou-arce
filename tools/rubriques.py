"""Les cinq rubriques du site : menu, pages de rubrique, accueil, pied de page et recherche. Les noms et descriptions des outils viennent de seo.PAGES."""
RUB = {
    "salarie/": dict(menu="Salarié", nom="Salarié", h1="Calculer votre salaire net", lead="Du brut au net, à l'heure, au mois ou à l'année, avec vos primes, vos heures en plus et l'impôt.",
        title="Simulateurs de salaire 2027 : brut, net, primes, impôt", desc="Tous les calculs de salaire 2027 : brut en net, net en brut, salaire annuel, SMIC, primes, heures supplémentaires, intérim, fin de CDD et impôt.",
        vedettes=["salaire-brut-net/", "net-en-brut/", "brut-annuel/", "smic-net/"],
        groupes=[("Convertir un salaire", ["salaire-brut-net/", "net-en-brut/", "brut-annuel/", "taux-horaire-brut-net/", "smic-net/", "brut-net/"]),
                 ("Négocier et comparer", ["augmentation-net/"]), ("Primes et heures en plus", ["prime-brut-net/", "heures-supplementaires-net/"]),
                 ("Intérim et fin de contrat", ["salaire-interim-net/", "prime-precarite-cdd/"]), ("Impôt et barèmes", ["impot-2027/", "baremes-2027/"])]),
    "auto-entrepreneur/": dict(menu="Auto-entrepreneur", nom="Auto-entrepreneur", h1="Auto-entrepreneur : calculer ce qu'il vous reste", lead="Cotisations, impôt, ACRE, plafonds et plateformes, avec les règles de 2027.",
        title="Simulateurs auto-entrepreneur 2027 : net, ACRE, plafonds", desc="Tous les calculs de l'auto-entrepreneur en 2027 : revenu net, cotisations, ACRE, plafond, versement libératoire, prélèvement Uber Eats et Malt.",
        vedettes=["revenu-net-micro-entrepreneur/", "acre-auto-entrepreneur/", "plafond-auto-entrepreneur/", "micro-entrepreneur-2027/"],
        groupes=[("Votre revenu", ["revenu-net-micro-entrepreneur/", "salaire-auto-entrepreneur/", "brut-net-auto-entrepreneur/", "net/", "micro-bnc/"]),
                 ("Aides, plafonds et impôt", ["acre-auto-entrepreneur/", "plafond-auto-entrepreneur/", "versement-liberatoire-micro-entreprise/", "micro-entrepreneur-2027/"]),
                 ("Plateformes", ["cotisations-plateformes-2027/", "uber-eats-urssaf-2027/", "malt-urssaf-2027/"])]),
    "facturation/": dict(menu="Factures", nom="Factures et TVA", h1="Factures, devis et TVA", lead="Créez une facture ou un devis gratuitement, et vérifiez vos règles de TVA pour 2027.",
        title="Facture, devis et TVA de l'auto-entrepreneur en 2027", desc="Créez une facture ou un devis gratuit en PDF, vérifiez votre seuil de TVA, la nouvelle mention 2027 et les règles de la facture électronique.",
        vedettes=["facture-auto-entrepreneur/", "devis-auto-entrepreneur/", "tva-non-applicable-cibs/"],
        groupes=[("Créer un document", ["facture-auto-entrepreneur/", "devis-auto-entrepreneur/"]), ("TVA", ["tva-non-applicable-cibs/", "seuil-tva-auto-entrepreneur/"]),
                 ("Bien s'équiper", ["logiciel-facturation-gratuit-auto-entrepreneur/", "facturation-electronique-micro-entrepreneur/", "compte-pro-micro-entrepreneur/"])]),
    "freelance/": dict(menu="Freelance", nom="Freelance", h1="Freelance : fixer votre prix", lead="Trouvez le tarif à demander pour gagner ce que vous voulez, à la journée ou à l'heure.",
        title="Tarif freelance 2027 : TJM, taux horaire et revenu net", desc="Calculez votre tarif journalier ou votre taux horaire de freelance selon le revenu voulu, et le net qu'il vous reste selon votre TJM.",
        vedettes=["cdi-ou-freelance/", "tarif-journalier-freelance/", "tjm/"],
        groupes=[("Fixer votre tarif", ["cdi-ou-freelance/", "tarif-journalier-freelance/", "taux-horaire-freelance/", "combien-facturer-freelance/"]), ("Estimer votre revenu", ["tjm/", "jours-factures-freelance/", "tjm-ht-ou-ttc/"])]),
    "aides-chomage/": dict(menu="Aides", nom="Aides et chômage", h1="Aides et chômage : combien allez-vous toucher ?", lead="Estimez votre allocation, votre prime d'activité ou l'aide à la création d'entreprise.",
        title="Chômage, prime d'activité et ARCE : simulateurs 2027", desc="Estimez votre allocation chômage, votre prime d'activité et comparez ARE et ARCE si vous créez votre entreprise, avec les règles de 2027.",
        vedettes=["prime-activite/", "allocation-chomage/", "are-ou-arce/"],
        groupes=[("Vos simulateurs", ["prime-activite/", "allocation-chomage/", "are-ou-arce/"])]),
}
POPULAIRES = ["salaire-brut-net/", "net-en-brut/", "revenu-net-micro-entrepreneur/", "facture-auto-entrepreneur/", "prime-activite/", "allocation-chomage/"]
MOTS = {  # synonymes pour la recherche
    "cdi-ou-freelance/": "salarie ou independant quitter demissionner comparer equivalent tjm salaire portage",
    "augmentation-net/": "augmenter hausse salaire negocier negociation gain reel promotion",
    "baremes-2027/": "taux plafond securite sociale pmss smic urssaf cotisations bareme tableau",
    "salaire-brut-net/": "paie fiche de paie cadre non cadre fonctionnaire cotisations mutuelle", "net-en-brut/": "convertir negociation embauche demander salaire", "brut-annuel/": "k€ par an 13e mois treizieme embauche",
    "smic-net/": "salaire minimum temps partiel 20h 24h 30h 35h 39h", "prime-brut-net/": "13e mois treizieme ppv partage valeur macron exceptionnelle bonus", "heures-supplementaires-net/": "heures sup majoration 25 50",
    "taux-horaire-brut-net/": "heure horaire", "salaire-interim-net/": "ifm iccp mission interimaire agence", "prime-precarite-cdd/": "fin de contrat indemnite conges", "impot-2027/": "impots revenu tranches bareme quotient familial decote",
    "revenu-net-micro-entrepreneur/": "auto-entrepreneur urssaf cotisations chiffre d'affaires charges", "acre-auto-entrepreneur/": "creation reduction cotisations premiere annee urssaf", "plafond-auto-entrepreneur/": "chiffre d'affaires maximum depassement seuil",
    "cotisations-plateformes-2027/": "deliveroo uber stuart vtc prelevement airbnb vinted", "uber-eats-urssaf-2027/": "livreur livraison deliveroo courses", "malt-urssaf-2027/": "commission mission freelance", "facture-auto-entrepreneur/": "modele facturer pdf excel word gratuit",
    "devis-auto-entrepreneur/": "modele pdf excel word", "tva-non-applicable-cibs/": "293 b mention franchise l. 233-3", "seuil-tva-auto-entrepreneur/": "franchise depassement 37500 85000", "tarif-journalier-freelance/": "tjm prix jour consultant",
    "prime-activite/": "caf aide salaire parent isole", "allocation-chomage/": "are france travail pole emploi licenciement rupture conventionnelle", "are-ou-arce/": "creation entreprise capital france travail", "compte-pro-micro-entrepreneur/": "banque qonto compte bancaire",
    "logiciel-facturation-gratuit-auto-entrepreneur/": "indy abby tiime shine henrri", "versement-liberatoire-micro-entreprise/": "impot option", "micro-bnc/": "liberal profession abattement",
}


def rubrique(slug):
    """Rubrique d'une page, à partir de son premier dossier."""
    s = slug.split("/")[0] + "/"
    return next((r for r, d in RUB.items() if s == r or any(s in g for _, g in d["groupes"])), None)
