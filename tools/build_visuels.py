"""Visuels du site, avec les montants calculés par les barèmes :
- assets/partage/<page>.png (1200 x 630) : aperçu quand un lien est partagé ;
- assets/epingles/janvier-2027/NN-<page>.png (1000 x 1500) : épingles Pinterest.
Lancer : python3 tools/build_visuels.py <fichier .woff2 de Schibsted Grotesk>  (Playwright + Chrome), puis tools/seo.py."""
import base64
import io
import pathlib
import re
import sys

import bareme as B
from build_brut_net_pages import SMIC_M, eur, pct
from build_net_en_brut_pages import brut

ROOT = pathlib.Path(__file__).resolve().parent.parent
prv = lambda b: B.prive(b)["net"]
arce = lambda s: B.are(s)["brut_jour"] * 548 * 0.6 * 0.97
interim = lambda t: prv(t * SMIC_M / B.SMIC_H * 1.21)
heures = {20: 858, 24: 1030, 30: 1287, 35: round(prv(SMIC_M)), 39: 1747}  # pages /smic-net/, contrôlées ci-dessous
for h, v in heures.items():
    if h != 35:
        page = re.sub(r"<[^>]+>", "", (ROOT / f"smic-net/{h}-heures/index.html").read_text()).replace("\u202f", " ").replace("\u00a0", " ")
        assert f"{h} heures par semaine donnent {eur(v)}".replace("\u202f", " ").replace("\u00a0", " ") in page, h

# page, titre, sous-titre, en-têtes, lignes, ligne mise en avant
V = [
    ("tva-non-applicable-cibs", "Auto-entrepreneur : changez cette mention au 1er janvier", "Sur toutes vos factures sans TVA", ("Facture", "Mention à écrire"),
     [("Avant", "art. 293 B du CGI"), ("En 2027", "art. L. 233-3 du CIBS")], 1),
    ("smic-net", "SMIC net 2027 selon vos heures", "Par mois, avant impôt", ("Par semaine", "Net par mois"), [(f"{h} heures", eur(v)) for h, v in heures.items()], 3),
    ("net-en-brut", "2 000 € net, combien en brut ?", "Le salaire à demander en 2027, dans le privé", ("Net par mois", "Brut à demander"), [(eur(n), eur(brut(n))) for n in (1500, 1800, 2000, 2500, 3000)], 2),
    ("prime-activite", "Prime d'activité 2027 : combien pour vous ?", "Personne seule, sans enfant ni aide au logement", ("Salaire net", "Prime par mois"),
     [(eur(n) + (" (SMIC)" if n == 1501.94 else ""), eur(B.prime_activite([n]))) for n in (1200, 1400, 1501.94, 1700, 1900)], 2),
    ("acre-auto-entrepreneur", "ACRE 2027 : vos cotisations baissent de 25 %", "La première année d'auto-entrepreneur", ("Activité", "Taux avec l'ACRE"),
     [("Vente", "9,3 %"), ("Services", "15,9 %"), ("Libéral", "19,2 %"), ("Libéral Cipav", "17,4 %")], 1),
    ("brut-annuel", "35 000 € brut par an, combien par mois ?", "Net avant impôt, sur 12 mois", ("Brut par an", "Net par mois"), [(eur(a), eur(B.annuel(a)["net"] / 12)) for a in (25000, 30000, 35000, 40000, 45000)], 2),
    ("plafond-auto-entrepreneur", "Auto-entrepreneur : les plafonds de 2027", "Chiffre d'affaires encaissé sur l'année", ("Limite", "Montant"),
     [("Services et libéral", "83 600 €"), ("Vente", "203 100 €"), ("TVA, services", "37 500 €"), ("TVA, vente", "85 000 €")], 0),
    ("allocation-chomage", "Combien touche-t-on au chômage ?", "Après un emploi stable à temps plein", ("Ancien brut", "Allocation nette"),
     [(eur(s) + (" (SMIC)" if s == SMIC_M else ""), eur(B.are(s)["net"])) for s in (SMIC_M, 2000, 2500, 3000, 3500)], 2),
    ("uber-eats-urssaf-2027", "Uber Eats : combien après l'Urssaf ?", "Le virement reçu, sans ACRE", ("Courses", "Virement"), [(eur(c), eur(c * .787)) for c in (100, 200, 300, 500, 800)], 2),
    ("prime-brut-net", "1 000 € de prime brute, combien en net ?", "Salarié du privé, avant impôt", ("Prime brute", "Prime nette"), [(eur(m), eur(B.prime(2500, m))) for m in (500, 1000, 1500, 2000, 3000)], 1),
    ("malt-urssaf-2027", "Freelance sur Malt : combien recevrez-vous ?", "Après 10 % de commission et cotisations, en libéral", ("Mission", "Virement"), [(eur(m), eur(m * .642)) for m in (1500, 2000, 3000, 4500, 6000)], 1),
    ("salaire-interim-net", "Intérim : 13 € de l'heure, combien par mois ?", "35 heures, IFM et congés payés compris", ("Taux horaire", "Net par mois"),
     [(("SMIC" if t == B.SMIC_H else eur(t)) + "", eur(interim(t))) for t in (B.SMIC_H, 13, 14, 15, 16)], 1),
    ("are-ou-arce", "ARCE : quel capital pour lancer votre activité ?", "Montant brut après un licenciement, versé en deux fois", ("Ancien brut", "Capital"), [(eur(s) + (" (SMIC)" if s == SMIC_M else ""), eur(arce(s))) for s in (SMIC_M, 2000, 2500, 3000, 3500)], 2),
    ("revenu-net-micro-entrepreneur", "3 000 € encaissés : combien gardez-vous ?", "Auto-entrepreneur, avant impôt et frais", ("Activité", "Il vous reste"), [("Vente", eur(3000 * .876)), ("Services", eur(3000 * .787)), ("Libéral", eur(3000 * .742))], 1),
]
PARTAGE = V + [
    ("cdi-ou-freelance", "CDI ou freelance : quel tarif pour vivre pareil ?", "Personne seule en libéral, 180 jours facturés, après impôt", ("Brut en CDI", "Tarif par jour"), [("2 500 €", "176 €"), ("3 000 €", "212 €"), ("3 500 €", "246 €"), ("4 000 €", "279 €"), ("4 500 €", "314 €")], 1),
    ("augmentation-net", "100 € brut d'augmentation : combien vous gardez ?", "Personne seule, après cotisations, impôt et prime d'activité", ("Salaire brut", "Vous gardez"), [(eur(b) + (" (SMIC)" if b == SMIC_M else ""), eur(B.augmentation(b))) for b in (SMIC_M, 2300, 2500, 3000, 3500)], 1),
    ("accueil", "Combien il vous reste en net", "Simulateurs gratuits 2027 : salaire, auto-entrepreneur, freelance", ("Brut par mois", "Net par mois"), [(eur(b), eur(prv(b))) for b in (SMIC_M, 2500, 3000, 4000)], 1),
    ("facture-auto-entrepreneur", "Facture gratuite pour auto-entrepreneur", "PDF, Excel ou Word, sans compte", ("Facture", "2027-001"), [("Prestation", "500,00 €"), ("TVA non applicable", "0,00 €"), ("Total à payer", "500,00 €")], 2),
    ("tarif-journalier-freelance", "Freelance : quel tarif par jour ?", "Pour 180 jours facturés par an, en services", ("Net voulu", "Tarif par jour"), [("1 500 €", "130 €"), ("2 000 €", "173 €"), ("2 500 €", "216 €"), ("3 000 €", "260 €")], 1),
]
CSS = """@font-face{font-family:SG;src:url(data:font/woff2;base64,__FONT__);font-weight:400 900}
*{box-sizing:border-box;margin:0}body{font-family:SG;color:#18222f;background:#ecefe9;letter-spacing:-.01em}
.v{position:relative;overflow:hidden;display:flex}.brand{font-weight:700}.brand b{color:#0b7a55}
h1{font-weight:750;letter-spacing:-.03em;line-height:1.04;text-wrap:balance}.sub{color:#4d5a66;line-height:1.25;text-wrap:balance}
.slip{background:#fbfcfa;border:3px solid #18222f;box-shadow:10px 10px 0 #cfd5cc}
.slip div{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px dotted #c3cac0;white-space:nowrap;gap:24px}.slip div:last-child{border:0}
.slip .h{background:#e1e5de;border-bottom:3px solid #18222f;color:#4d5a66;font-weight:500}.slip span:last-child{font-weight:700}.slip .h span:last-child{font-weight:500}
.slip .hl span:last-child{background:linear-gradient(98deg,transparent .1em,#f2e35c .14em,#f2e35c calc(100% - .14em),transparent calc(100% - .1em)) 0 60%/100% 72% no-repeat;padding:0 .18em;margin-right:-.18em}
.pin{width:1000px;height:1500px;flex-direction:column;padding:72px 70px 64px}.pin .brand{font-size:44px}.pin h1{font-size:__T__px;margin-top:64px}.pin .sub{font-size:41px;margin-top:26px}
.pin .slip{margin:auto 10px auto 0}.pin .slip div{padding:__P__px 38px;font-size:52px}.pin .slip .h{font-size:35px;padding:20px 38px}.pin .foot{display:flex;justify-content:space-between;align-items:center;font-size:36px;border-top:4px solid #18222f;padding-top:34px}.pin .foot b{font-size:42px}
.og{width:1200px;height:630px;align-items:center;gap:56px;padding:56px 66px 56px 60px}.og .l{flex:1;min-width:0;display:flex;flex-direction:column;height:100%}.og .brand{font-size:32px}.og h1{font-size:57px;margin-top:auto}.og .sub{font-size:28px;margin:20px 0 auto}
.og .slip{width:500px;flex:none;box-shadow:7px 7px 0 #cfd5cc}.og .slip div{padding:15px 24px;font-size:30px}.og .slip .h{font-size:22px;padding:12px 24px}"""


def fiche(tetes, lignes, hl):
    return ('<div class="slip"><div class="h"><span>%s</span><span>%s</span></div>' % tetes
            + "".join(f'<div class="{"hl" if i == hl else ""}"><span>{a}</span><span>{b}</span></div>' for i, (a, b) in enumerate(lignes)) + "</div>")


def nbsp(t):
    t = re.sub(r"[^\W\d]\w*(?:-\w+)+", lambda m: f'<span style="white-space:nowrap">{m.group(0)}</span>', t)  # pas de coupure sur un trait d'union
    return t.replace(" €", "\u00a0€").replace(" %", "\u00a0%").replace(" ?", "\u00a0?").replace(" :", "\u00a0:")


def main():
    from PIL import Image
    from playwright.sync_api import sync_playwright
    css = CSS.replace("__FONT__", base64.b64encode(pathlib.Path(sys.argv[1]).read_bytes()).decode())
    brand = '<div class="brand">combien-<b>net</b>.fr</div>'
    ep, pa = ROOT / "assets/epingles/janvier-2027", ROOT / "assets/partage"
    ep.mkdir(parents=True, exist_ok=True); pa.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1200, "height": 1500})

        def rendre(corps, chemin, w, h, t=92, p=30):
            pg.set_content(f"<style>{css.replace("__T__", str(t)).replace("__P__", str(p))}</style>{corps}")
            pg.evaluate("document.fonts.ready")
            trop = pg.evaluate("[...document.querySelectorAll('.v,.slip')].some(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1)")
            assert not trop, ("texte trop long", chemin)
            im = Image.open(io.BytesIO(pg.screenshot(clip={"x": 0, "y": 0, "width": w, "height": h}))).convert("RGB")
            im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(chemin)

        for i, (s, t, st, te, l, hl) in enumerate(V, 1):
            rendre(f'<div class="v pin">{brand}<h1>{nbsp(t)}</h1><p class="sub">{nbsp(st)}</p>{fiche(te, l, hl)}<div class="foot"><span>Simulateur gratuit, sans compte</span><b>combien-net.fr</b></div></div>',
                   ep / f"{i:02d}-{s}.png", 1000, 1500, 92 if len(t) < 42 else 82, 30 if len(l) > 3 else 44)
        for s, t, st, te, l, hl in PARTAGE:
            rendre(f'<div class="v og"><div class="l">{brand}<h1>{nbsp(t)}</h1><p class="sub">{nbsp(st)}</p></div>{fiche(te, l, hl)}</div>', pa / f"{s}.png", 1200, 630)
        b.close()
    print(len(V), "épingles et", len(PARTAGE), "images de partage")


if __name__ == "__main__":
    main()
