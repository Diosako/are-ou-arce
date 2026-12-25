"""Vérifie les barèmes contre des valeurs publiées, puis que paie.js et bareme.py donnent le même résultat.
Lancer : python3 tests/test_paie.py"""
import json, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import bareme as B

def ok(nom, a, b, tol):
    assert abs(a - b) <= tol, f"{nom} : {a:.2f} au lieu de {b}"
    print("ok", nom, round(a, 2))

ok("SMIC brut mensuel (décret)", B.SMIC_M, 1897.35, 0.005)
ok("SMIC net (Service-Public)", B.prive(B.SMIC_M)["net"], 1501.94, 0.02)
ok("cadre 5 000 € (Comptanoo, janvier 2027)", B.prive(5000, True)["net"], 3960.79, 0.02)
ok("titulaire sans prime IM 386 (fonctionnaires.com)", B.titulaire(1900.19, 0)["net"], 1508.18, 0.02)
# impôt 2027, exemples publiés par baissemonimpot.fr
ok("impôt seul 30 000", B.impot(30000)["net"], 1984, 1)
ok("impôt couple 60 000", B.impot(60000, True)["net"], 3992, 1)
ok("impôt couple 2 enfants 100 000", B.impot(100000, True, 2)["net"], 12211, 1)
ok("impôt seul 100 000", B.impot(100000)["net"], 24444, 1)
ok("impôt couple 1 enfant 90 000", B.impot(90000, True, 1)["net"], 11058, 1)

bruts = [1200, 1897.35, 2500, 4075, 4076, 5000, 9000, 17000, 40000]
foyers = [(r, c, e, i) for r in (12000, 21000, 45000, 120000, 250000) for c, i in ((0, 0), (1, 0), (0, 1)) for e in (0, 1, 2, 3, 4)]
js = f"""const p=require('{R}/assets/paie.js');console.log(JSON.stringify([
{json.dumps(bruts)}.map(b=>[p.salairePrive(b,false).net,p.salairePrive(b,true).net,p.salaireTitulaire(b,.2).net,p.salairePrive(b,false).imposable,p.salairePrive(p.brutDepuisNet(p.salairePrive(b,true).net,x=>p.salairePrive(x,true)),true).net]),
{json.dumps(foyers)}.map(f=>p.impotRevenu(...f).net), p.heuresSup(15,8,2).net]))"""
sal, imp, hs = json.loads(subprocess.check_output(["node", "-e", js]))
for b, l in zip(bruts, sal):
    att = [B.prive(b)["net"], B.prive(b, True)["net"], B.titulaire(b)["net"], B.prive(b)["imposable"], B.prive(b, True)["net"]]  # aller-retour sur le net : au seuil de 4 075 € (CET), deux bruts donnent le même net
    assert all(abs(x - y) < 0.01 for x, y in zip(l, att)), (b, l, att)
for f, v in zip(foyers, imp):
    assert abs(v - B.impot(f[0], bool(f[1]), f[2], bool(f[3]))["net"]) < 0.01, f
assert abs(hs - B.heures_sup(15, 8, 2)[1]) < 0.01
print("ok paie.js = bareme.py sur", len(bruts) * 5 + len(foyers) + 1, "cas")
