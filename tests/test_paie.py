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

# prime d'activité : tableau Service-Public (vérifié le 01/12/2026) et exemple au SMIC de budgetperso.fr (SMIC à 12,31 €)
ok("forfait seul 1 enfant", B.pa_forfait(False, 1), 957.42, 0.01)
ok("forfait couple 1 enfant", B.pa_forfait(True, 1), 1148.90, 0.01)
ok("forfait seul 2 enfants", B.pa_forfait(False, 2), 1148.90, 0.01)
ok("forfait couple 2 enfants", B.pa_forfait(True, 2), 1340.39, 0.01)
ok("forfait couple 3 enfants", B.pa_forfait(True, 3), 1340.39 + 255.31, 0.01)
ok("forfait parent isolé 1 enfant", B.pa_forfait(False, 1, True), 1092.84, 0.01)
ok("forfait parent isolé 2 enfants", B.pa_forfait(False, 2, True), 1366.05, 0.01)
ok("seuils de bonification", 59 * B.SMIC_H, 738.09, 0.005); ok("seuil haut", 138 * B.SMIC_H, 1726.38, 0.005)
ok("prime d'activité au SMIC de juin 2026", B.prime_activite([1477.93], smic_h=12.31), 231, 1)
# chômage : montants nets publiés par moicombien.fr et opcodirect.fr
for sal, net in ((1897.35, 1095), (2000, 1133), (2500, 1331), (3500, 1830), (5000, 2488), (8000, 3980)):
    ok(f"ARE nette pour {sal} brut", B.are(sal)["net"], net, 1)
ok("intérim 13 €/h, total brut (brefservice.fr)", B.precarite(1971.71)[2], 1971.71 + 197.17 + 216.89, 0.02)

bruts = [1200, 1897.35, 2500, 4075, 4076, 5000, 9000, 17000, 40000]
foyers = [(r, c, e, i) for r in (12000, 21000, 45000, 120000, 250000) for c, i in ((0, 0), (1, 0), (0, 1)) for e in (0, 1, 2, 3, 4)]
js = f"""const p=require('{R}/assets/paie.js');console.log(JSON.stringify([
{json.dumps(bruts)}.map(b=>[p.salairePrive(b,false).net,p.salairePrive(b,true).net,p.salaireTitulaire(b,.2).net,p.salairePrive(b,false).imposable,p.salairePrive(p.brutDepuisNet(p.salairePrive(b,true).net,x=>p.salairePrive(x,true)),true).net]),
{json.dumps(foyers)}.map(f=>p.impotRevenu(...f).net), p.heuresSup(15,8,2).net,
{json.dumps([23000, 35000, 48900, 60000, 120000])}.map(a=>[p.salaireAnnuel(a,'nc').net,p.salaireAnnuel(a,'ca').net,p.salaireAnnuel(a,'fp').net,p.primeNette(a/12,1000,'nc'),p.primeNette(a/12,1000,'fp')]),
{json.dumps([1500, 1897.35, 2500, 3400, 3700, 5000, 20000])}.map(a=>[p.allocation(a,0).net,p.allocation(a,3000).jour]),
[[[1501.94],0,0,0,0,0],[[1501.94],0,1,1,0,1],[[1400,900],1,2,0,148,0],[[1800],1,3,0,0,1],[[500],0,0,0,0,0],[[2400],0,0,0,0,0]].map(x=>p.primeActivite(x[0],!!x[1],x[2],!!x[3],x[4],!!x[5]).montant)]))"""
sal, imp, hs, ans, all_, pas = json.loads(subprocess.check_output(["node", "-e", js]))
for b, l in zip(bruts, sal):
    att = [B.prive(b)["net"], B.prive(b, True)["net"], B.titulaire(b)["net"], B.prive(b)["imposable"], B.prive(b, True)["net"]]  # aller-retour sur le net : au seuil de 4 075 € (CET), deux bruts donnent le même net
    assert all(abs(x - y) < 0.01 for x, y in zip(l, att)), (b, l, att)
for f, v in zip(foyers, imp):
    assert abs(v - B.impot(f[0], bool(f[1]), f[2], bool(f[3]))["net"]) < 0.01, f
assert abs(hs - B.heures_sup(15, 8, 2)[1]) < 0.01
for a, l in zip([23000, 35000, 48900, 60000, 120000], ans):
    att = [B.annuel(a, "nc")["net"], B.annuel(a, "ca")["net"], B.annuel(a, "fp")["net"], B.prime(a / 12, 1000), B.prime(a / 12, 1000, "fp")]
    assert all(abs(x - y) < 0.01 for x, y in zip(l, att)), (a, l, att)
for a, l in zip([1500, 1897.35, 2500, 3400, 3700, 5000, 20000], all_):
    assert abs(l[0] - B.are(a)["net"]) < 0.01 and abs(l[1] - B.are(a, 3000)["brut_jour"]) < 0.01, (a, l)
for x, v in zip([([1501.94], 0, 0, 0, 0, 0), ([1501.94], 0, 1, 1, 0, 1), ([1400, 900], 1, 2, 0, 148, 0), ([1800], 1, 3, 0, 0, 1), ([500], 0, 0, 0, 0, 0), ([2400], 0, 0, 0, 0, 0)], pas):
    assert abs(v - B.prime_activite(x[0], bool(x[1]), x[2], bool(x[3]), x[4], bool(x[5]))) < 0.01, x
print("ok paie.js = bareme.py sur", len(bruts) * 5 + len(foyers) + 1 + 25 + 14 + 6, "cas")

# augmentation : étude moicombien.fr (barèmes 2026, célibataire non cadre), paliers inchangés par les barèmes 2027
for b, gain in ((2300, 35.57), (2500, 35.57), (3000, 67.36), (3600, 57.00)):
    ok(f"gardé sur 100 € d'augmentation à {b} € brut", B.augmentation(b), gain, 0.1)
cas = [(b, ca, co, e, cj, au, lo) for b in (1500, 1897.35, 2300, 2700, 3400, 5000, 9000) for ca, co, e, cj, au, lo in
       ((0, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 1), (0, 0, 1, 0, 0, 0), (0, 1, 0, 0, 0, 0), (0, 1, 2, 1900, 150, 0), (0, 1, 3, 2600, 0, 1))]
js = f"const p=require('{R}/assets/paie.js');console.log(JSON.stringify({json.dumps(cas)}.map(x=>p.disponible(x[0],{{cadre:!!x[1],couple:!!x[2],enfants:x[3],conjoint:x[4],autres:x[5],logement:!!x[6]}}).reste)))"
for x, v in zip(cas, json.loads(subprocess.check_output(["node", "-e", js]))):
    assert abs(v - B.disponible(x[0], bool(x[1]), bool(x[2]), x[3], x[4], x[5], bool(x[6]))["reste"]) < 0.01, x
h = json.loads(subprocess.check_output(["node", "-e", f"const p=require('{R}/assets/paie.js');console.log(p.haussePour(2300,100,{{enfants:0}}))"]))
assert abs(B.augmentation(2300, h) - 100) < 0.01, h
print("ok revenu disponible sur", len(cas), "foyers")

# CDI ou freelance : comparer.js = build_cdi_freelance.py
import build_cdi_freelance as C
cas = [(b, k, a, fr, co, e, cj) for b in (1900, 3000, 4500) for k, a in (("bnc", C.LIB), ("bicCom", C.SER)) for fr, co, e, cj in ((0, 0, 0, 0), (150, 0, 1, 0), (100, 1, 2, 2500))]
src = "".join((R / "assets" / f).read_text().replace('if (typeof module', 'if (false && typeof module') for f in ("paie.js", "micro.js", "comparer.js"))
js = src + ";console.log(JSON.stringify(" + json.dumps([[c[0], c[1]] + list(c[3:]) for c in cas]) + ".map(x=>{const o={act:x[1],frais:x[2],couple:!!x[3],enfants:x[4],conjoint:x[5]};return caEquivalent(resteCdi(x[0]*12,o).reste+1200,o)/180})))"
for c, v in zip(cas, json.loads(subprocess.check_output(["node", "-e", js]))):
    assert abs(v - C.tjm(c[0], c[2], avantages=100, frais=c[3], couple=bool(c[4]), enfants=c[5], conjoint=c[6])) < 0.01, (c[0], c[1], v)
print("ok CDI ou freelance sur", len(cas), "cas")
for b, l, s in ((2500, 176, 162), (3000, 212, 191), (3500, 246, 221), (4000, 279, 248), (4500, 314, 275)):  # montants écrits à la main (réponse courte, image, llms.txt)
    assert (round(C.tjm(b)), round(C.tjm(b, C.SER))) == (l, s), (b, C.tjm(b))
