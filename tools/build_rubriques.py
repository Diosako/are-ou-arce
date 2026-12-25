"""Pages de rubrique, blocs de l'accueil et index de recherche (assets/recherche.js). À lancer après les autres générateurs, avant tools/seo.py."""
import json
import re

from build_brut_net_pages import BASE, HEAD, ROOT, write
from build_outils_2027 import sitemap
from rubriques import MOTS, POPULAIRES, RUB
from seo import PAGES

import pathlib
R = pathlib.Path(ROOT)


def lien(p, rel):
    return f'<li><a href="{rel}{p}"><strong>{PAGES[p][0]}</strong><span>{PAGES[p][1]}</span></a></li>'


def main():
    for slug, d in RUB.items():
        body = "\n".join(f'<section>\n  <h2>{t}</h2>\n  <ul class="outils-liste">\n' + "\n".join("    " + lien(p, "../") for p in g) + "\n  </ul>\n</section>" for t, g in d["groupes"])
        write(slug.strip("/"), HEAD.format(title=d["title"], desc=d["desc"], canon=BASE + slug, rel="../")
              + f'\n<header>\n  <h1>{d["h1"]}</h1>\n  <p class="lead">{d["lead"]}</p>\n</header>\n\n{body}\n\n<footer>\n  <span>Calculs gratuits, sans compte. Aucune donnée saisie ne quitte votre navigateur.</span>\n</footer>\n</div>\n</body>\n</html>\n')
    sitemap(list(RUB))
    # Accueil
    n = lambda d: sum(len(g) for _, g in d["groupes"])
    fam = "\n".join(f'    <div class="famille">\n      <h3><a href="{s}">{d["nom"]}</a></h3>\n      <ul>' + "".join(f'<li><a href="{p}">{PAGES[p][0]}</a></li>' for p in d["vedettes"])
                    + "</ul>\n" + (f'      <a class="tout" href="{s}">Voir les {n(d)} outils</a>\n' if n(d) > len(d["vedettes"]) else "") + "    </div>" for s, d in RUB.items())
    p = R / "index.html"
    s = p.read_text(encoding="utf-8")
    s, k = re.subn(r"<!--gen:familles-->.*?<!--/gen:familles-->", lambda m: f"<!--gen:familles-->\n{fam}\n    <!--/gen:familles-->", s, flags=re.S)
    assert k == 1
    p.write_text(s, encoding="utf-8")
    # Recherche
    val = lambda dos: sorted(int(re.match(r"\d+", x.name).group()) for x in (R / dos).iterdir() if x.is_dir() and x.name.endswith("-euros"))
    data = {"outils": [dict(t=t, d=de, u=u, k=MOTS.get(u, ""), **({"top": 1} if u in POPULAIRES else {})) for u, (t, de, _) in PAGES.items()],
            "montants": [dict(id="bn", titre="% brut par mois en net", desc="Net mensuel et annuel, cadre ou non", url="brut-net/%-euros/", valeurs=val("brut-net")),
                         dict(id="nb", titre="% net par mois en brut", desc="Le salaire à demander", url="net-en-brut/%-euros/", valeurs=val("net-en-brut")),
                         dict(id="an", titre="% brut par an en net", desc="Net par mois, sur 12 ou 13 mois", url="brut-annuel/%-euros/", valeurs=val("brut-annuel")),
                         dict(id="tjm", titre="Tarif de % par jour", desc="Le revenu net du freelance", url="tjm/%-euros/", valeurs=val("tjm")),
                         dict(id="ca", titre="% de chiffre d'affaires par mois", desc="Ce qu'il reste en services, vente et libéral", url="net/%-euros-prestation-de-services/", valeurs=sorted({int(re.match(r"\d+", x.name).group()) for x in (R / "net").iterdir() if x.is_dir()}))]}
    (R / "assets/recherche.js").write_text("window.RECHERCHE=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(len(RUB), "rubriques, accueil et recherche générés")


if __name__ == "__main__":
    main()
