"""Note des pages clés avec Lighthouse. Échoue si une note passe sous le seuil.
Lancer un serveur local (python3 -m http.server 8123), puis : python3 tests/qualite.py --lighthouse chemin/vers/lighthouse"""
import argparse, json, subprocess, sys, tempfile, os
PAGES = ["", "net-en-brut/", "are-ou-arce/", "revenu-net-micro-entrepreneur/", "prime-activite/", "brut-annuel/30000-euros/"]
SEUILS = {"performance": 85, "accessibility": 90, "seo": 95}
a = argparse.ArgumentParser(); a.add_argument("--lighthouse", default="lighthouse"); a.add_argument("--base", default="http://localhost:8123/")
o = a.parse_args(); ko = []
for p in PAGES:
    f = os.path.join(tempfile.mkdtemp(), "r.json")
    subprocess.run([o.lighthouse, o.base + p, "--quiet", "--chrome-flags=--headless=new --no-sandbox", "--output=json", f"--output-path={f}"], check=True)
    c = json.load(open(f))["categories"]
    n = {k: round((c[k]["score"] or 0) * 100) for k in SEUILS}
    print(f"/{p:36}", n, flush=True)
    ko += [f"/{p} {k} : {n[k]} (minimum {s})" for k, s in SEUILS.items() if n[k] < s]
print("\n".join(["ÉCHEC"] + ko) if ko else "OK")
sys.exit(bool(ko))
