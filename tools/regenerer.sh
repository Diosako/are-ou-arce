#!/bin/sh
# Régénère tout le site dans le bon ordre, puis lance les tests.
set -e
cd "$(dirname "$0")/.."
for g in net brut_net tjm; do python3 tools/build_${g}_pages.py; done
python3 tools/build_outils_2027.py
python3 tools/build_salaire_pages.py
python3 tools/build_net_en_brut_pages.py
python3 tools/build_micro_pages.py
python3 tools/build_facture_pages.py
python3 tools/build_site_pages.py
python3 tools/build_augmentation.py
python3 tools/build_cdi_freelance.py
python3 tools/build_reference_pages.py
python3 tools/build_rubriques.py
python3 tools/seo.py
[ "$1" = "sans-test" ] || { python3 tests/test_paie.py | tail -1; node tests/test_net_en_brut.js; python3 tests/check_site.py; }
