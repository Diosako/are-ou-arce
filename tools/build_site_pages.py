"""Pages de confiance : À propos et Contact.  À relancer avant tools/seo.py."""
from build_brut_net_pages import BASE, HEAD, write
from build_outils_2027 import sitemap
from build_salaire_pages import section

GIT = "https://github.com/Diosako/are-ou-arce"


def page(slug, title, desc, h1, lead, body):
    write(slug, HEAD.format(title=title, desc=desc, canon=f"{BASE}{slug}/", rel="../") + f'\n<header>\n  <h1>{h1}</h1>\n  <p class="lead">{lead}</p>\n</header>\n{body}\n<footer>\n  <span>Site indépendant, sans lien avec l\'Urssaf, France Travail, la CAF ou les impôts.</span>\n</footer>\n</div>\n</body>\n</html>\n')


def main():
    page("a-propos", "À propos de Combien Net : méthode, sources et financement", "Qui fait combien-net.fr, d'où viennent les chiffres, comment les calculs sont vérifiés et comment le site gratuit est financé.",
         "À propos de combien-net.fr", "Un site gratuit qui répond à une seule question : combien il vous reste vraiment.",
         section("À quoi sert ce site", "Un salaire annoncé en brut, un chiffre d'affaires, une prime, une allocation : le montant affiché n'est presque jamais celui qui arrive sur votre compte. Combien Net fait le calcul pour les salariés, les micro-entrepreneurs, les freelances et les personnes au chômage, et montre chaque ligne.",
                 'Le site a commencé en 2026 par un simulateur pour ceux qui quittent un emploi et hésitent entre <a href="../are-ou-arce/">ARE et ARCE</a>. Il s\'est agrandi à partir des questions que les gens se posent.')
         + section("D'où viennent les chiffres", '  <ol class="steps">\n    <li><strong>Des sources officielles.</strong> Urssaf, Service-Public, impots.gouv.fr, Unédic et France Travail, CAF, Agirc-Arrco, Insee. Elles sont citées en bas de chaque page.</li>\n'
                   "    <li><strong>Des calculs comparés à des montants publiés.</strong> Par exemple, le SMIC net du site doit tomber sur celui de Service-Public, au centime près.</li>\n"
                   "    <li><strong>Une date sur chaque page.</strong> Les barèmes sont revus quand ils changent : SMIC, plafond de la Sécurité sociale, impôt, chômage, micro-entreprise.</li>\n"
                   f'    <li><strong>Un code ouvert.</strong> Toutes les formules sont <a href="{GIT}" target="_blank" rel="noopener">publiques sur GitHub</a>. Chacun peut les lire et les corriger.</li>\n  </ol>')
         + section("Ce que les simulateurs ne font pas", "Ils donnent une estimation à partir de cas courants. Votre convention collective, votre mutuelle, votre foyer ou votre parcours peuvent changer le résultat. Seuls votre fiche de paie, votre avis d'impôt ou la décision de l'organisme font foi. Ce site ne donne pas de conseil fiscal, juridique ou financier personnalisé.")
         + section("Comment le site est financé", "L'accès est gratuit et sans compte. Le site peut afficher de la publicité et contient des liens partenaires, vers Indy et Qonto notamment : si vous ouvrez un compte en passant par eux, le site touche une commission, sans surcoût pour vous. Ces liens sont signalés. Il propose aussi un kit payant pour trouver ses premiers clients.",
                   "Les partenaires n'ont aucun droit de regard sur les calculs ni sur les textes, et ne voient pas ce que vous saisissez.")
         + section("Vos données", 'Les montants que vous entrez restent dans votre navigateur. <a href="../confidentialite/">Lire la page confidentialité</a>.')
         + section("Une erreur, une idée ?", 'Dites-le : <a href="../contact/">nous contacter</a>.'))
    page("contact", "Contacter Combien Net : erreur, question ou idée d'outil", "Signaler une erreur de calcul, poser une question ou proposer un simulateur à combien-net.fr.",
         "Contact", "Une erreur dans un calcul, une question sur un résultat, un outil qui vous manque ? Écrivez-nous.",
         section("Écrire au site", f'  <p>Ouvrez un message sur la page GitHub du site. Il faut un compte GitHub, gratuit. Votre message sera public : n\'y mettez ni nom, ni adresse, ni fiche de paie.</p>\n  <p><a class="btn" href="{GIT}/issues/new" target="_blank" rel="noopener">Écrire un message</a></p>',
                 "Pour une erreur de calcul, donnez l'adresse de la page, les montants entrés, le résultat affiché et celui que vous attendiez, avec sa source si possible.")
         + section("Ce que nous ne pouvons pas faire", "Combien Net n'a pas accès à votre dossier. Pour votre situation, adressez-vous à l'organisme concerné :",
                   '  <div class="rows">\n    <div class="row"><a href="https://www.autoentrepreneur.urssaf.fr/" target="_blank" rel="noopener">Cotisations de micro-entrepreneur</a><span>Urssaf</span></div>\n    <div class="row"><a href="https://www.francetravail.fr/" target="_blank" rel="noopener">Allocation chômage, ARCE</a><span>France Travail</span></div>\n'
                   '    <div class="row"><a href="https://www.caf.fr/" target="_blank" rel="noopener">Prime d\'activité</a><span>CAF</span></div>\n    <div class="row"><a href="https://www.impots.gouv.fr/" target="_blank" rel="noopener">Impôt, TVA</a><span>Service des impôts</span></div>\n  </div>'))
    sitemap(["a-propos/", "contact/"])
    print("pages À propos et Contact générées")


if __name__ == "__main__":
    main()
