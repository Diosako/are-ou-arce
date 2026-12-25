# ARE ou ARCE

Simulateur gratuit pour comparer le capital ARCE et le maintien mensuel de l'ARE lors de la création d'une micro-entreprise (règles 2026).

En ligne : https://combien-net.fr/

## Régénérer les pages

Les taux 2027 des salariés et de l'impôt sont dans `tools/bareme.py` et `assets/paie.js` (à changer ensemble, les tests comparent les deux).
Les taux des micro-entrepreneurs sont dans `assets/micro.js` et `tools/build_net_pages.py`.

```
python3 tools/build_net_pages.py        # tableaux /net/
python3 tools/build_brut_net_pages.py   # /brut-net/ et /smic-net/
python3 tools/build_tjm_pages.py        # /tjm/
python3 tools/build_outils_2027.py      # simulateurs salariés, impôt, plateformes, guide 2027
python3 tools/seo.py                    # navigation, maillage, données structurées (toujours en dernier)
python3 tests/test_paie.py              # calculs comparés à des valeurs publiées
python3 tests/check_site.py             # liens, balises et simulateurs (Playwright + Chrome)
```
