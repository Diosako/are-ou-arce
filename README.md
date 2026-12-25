# ARE ou ARCE

Simulateur gratuit pour comparer le capital ARCE et le maintien mensuel de l'ARE lors de la création d'une micro-entreprise (règles 2026).

En ligne : https://combien-net.fr/

## Régénérer les pages

Les taux 2027 des salariés et de l'impôt sont dans `tools/bareme.py` et `assets/paie.js` (à changer ensemble, les tests comparent les deux).
Les taux des micro-entrepreneurs sont dans `assets/micro.js` et `tools/build_net_pages.py`.

```
tools/regenerer.sh             # régénère tout le site dans le bon ordre, puis lance les tests
tools/regenerer.sh sans-test   # sans les tests
python3 tests/test_facture.py  # factures et devis PDF (Playwright + Chrome)
```

`tools/rubriques.py` définit les cinq rubriques (menu, pages de rubrique, accueil, pied de page, recherche).
`tools/seo.py` passe toujours en dernier : navigation, maillage, données structurées.
Pour ajouter une page : la créer dans un générateur, puis l'ajouter à `PAGES` dans `tools/seo.py`, à un groupe de `tools/rubriques.py` et à `llms.txt`.
