"""Note des pages clés avec Lighthouse. Échoue si une note passe sous le seuil.
Lancer un serveur local (python3 -m http.server 8123), puis : python3 tests/qualite.py --lighthouse chemin/vers/lighthouse"""
import argparse, json, subprocess, sys, tempfile, os
PAGES = ["", "net-en-brut/", "are-ou-arce/", "revenu-net-micro-entrepreneur/", "prime-activite/", "brut-annuel/30000-euros/"]
SEUILS = {"performance": 85, "accessibility": 90, "seo": 95}
a = argparse.ArgumentParser(); a.add_argument("--lighthouse", default="lighthouse"); a.add_argument("--base", default="http://localhost:8123/")
o = a.parse_args(); ko = []
MESURES = {"LCP": "largest-contentful-paint", "TBT": "total-blocking-time", "CLS": "cumulative-layout-shift"}
for p in PAGES:
    essais = []
    for _ in range(3):  # une seule mesure varie trop : on garde l'essai médian
        f = os.path.join(tempfile.mkdtemp(), "r.json")
        subprocess.run([o.lighthouse, o.base + p, "--quiet", "--chrome-flags=--headless=new --no-sandbox", "--output=json", f"--output-path={f}"], check=True)
        essais.append(json.load(open(f)))
    essais.sort(key=lambda d: d["categories"]["performance"]["score"] or 0)
    d = essais[1]
    n = {k: round((d["categories"][k]["score"] or 0) * 100) for k in SEUILS}
    print(f"/{p:33}", n, {k: d["audits"][v].get("displayValue") for k, v in MESURES.items()}, "essais", [round((e["categories"]["performance"]["score"] or 0) * 100) for e in essais], flush=True)
    if n["performance"] < 95:
        for x in d["audits"].get("layout-shifts", {}).get("details", {}).get("items", [])[:3]: print("   décalage", round(x.get("score", 0), 3), x.get("node", {}).get("snippet", "")[:160])
        for x in d["audits"].get("bootup-time", {}).get("details", {}).get("items", [])[:3]: print("   script", round(x["total"]), "ms", x["url"][:110])
    ko += [f"/{p} {k} : {n[k]} (minimum {s})" for k, s in SEUILS.items() if n[k] < s]
print("\n".join(["ÉCHEC"] + ko) if ko else "OK")
sys.exit(bool(ko))
