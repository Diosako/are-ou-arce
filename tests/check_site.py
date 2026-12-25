"""Contrôle du site : liens internes, JSON-LD, titres, sitemap, restes de 2026, puis exécution de chaque simulateur dans Chrome.
Lancer : python3 tests/check_site.py"""
import functools, http.server, json, pathlib, re, threading
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
B = "https://combien-net.fr/"
pages = sorted(p for p in R.rglob("index.html") if ".git" not in p.parts)
err, titres = [], {}
sm = set(re.findall(r"<loc>(.*?)</loc>", (R / "sitemap.xml").read_text()))
for p in pages:
    s = p.read_text(); n = p.parent.relative_to(R).as_posix()
    if "Content-Security-Policy" not in s: err.append(f"{n} protection absente")
    for h in re.findall(r'<script[^>]+src="(https?:[^"]+)"', s):
        if not h.startswith("https://pagead2.googlesyndication.com/"): err.append(f"{n} script externe inattendu {h}")
    if re.search(r'(?:src|href)="http://', s): err.append(f"{n} lien non sécurisé")
    for h in re.findall(r'(?:href|src)="([^"#]*)"', s):
        if h.startswith(("http", "mailto", "data:")) or not h: continue
        t = (p.parent / h.split("?")[0]).resolve()
        if not (t.is_file() or (t / "index.html").is_file()): err.append(f"{n} lien cassé {h}")
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(j)
        except Exception as e: err.append(f"{n} JSON-LD {e}")
    t = re.search(r"<title>(.*?)</title>", s).group(1); d = re.search(r'name="description" content="([^"]*)"', s)
    if t in titres: err.append(f"{n} titre en double avec {titres[t]}")
    titres[t] = n
    if len(t) > 65: err.append(f"{n} titre long {len(t)}")
    if d and len(d.group(1)) > 170: err.append(f"{n} description longue {len(d.group(1))}")
    if s.count("<h1") != 1: err.append(f"{n} h1 x{s.count('<h1')}")
    u = B + ("" if n == "." else n + "/")
    if u not in sm and "http-equiv" not in s and n != "confidentialite": err.append(f"absent du sitemap {u}")
for u in sm:
    if not (R / u[len(B):] / "index.html").is_file(): err.append(f"sitemap sans page {u}")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8765), functools.partial(H, directory=str(R)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    c = b.new_context(viewport={"width": 390, "height": 844})
    c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
    pg = c.new_page(); js = []
    pg.on("pageerror", lambda e: js.append(f"{pg.url} {e}"))
    for p in pages:
        n = p.parent.relative_to(R).as_posix(); pg.goto(f"http://127.0.0.1:8765/{'' if n == '.' else n + '/'}")
        w = pg.evaluate("document.documentElement.scrollWidth")
        if w > 391: err.append(f"{n} déborde sur mobile ({w}px)")
        t = pg.inner_text("body")
        if re.search(r"NaN|undefined|Infinity", t): err.append(f"{n} affiche NaN/undefined")
    def go(slug, vals, ids):
        pg.goto(f"http://127.0.0.1:8765/{slug}")
        for k, v in vals:
            el = pg.locator("#" + k)
            if v is True: el.check()
            elif el.evaluate("e=>e.tagName") == "SELECT": el.select_option(v)
            else: el.fill(str(v))
        return [re.sub(r"\s", " ", pg.inner_text("#" + i)) for i in ids]
    for a in [("", [("amt", 5000)], ["net", "t-out"]),
              ("salaire-brut-net/", [("statut", "ca"), ("brut", 5000)], ["rNet", "rVerse"]),
              ("salaire-brut-net/", [("netIn", 2000), ("mut", 30)], ["rBrut", "rNet"]),
              ("taux-horaire-brut-net/", [("taux", 12.51), ("heures", 39)], ["rBrut", "rNet", "th"]),
              ("heures-supplementaires-net/", [("taux", 15), ("h25", 8)], ["r25", "net"]),
              ("impot-2027/", [("mode", "rni"), ("rev", 100000), ("sit", "c"), ("enf", "2")], ["imp", "tmi", "parts"]),
              ("impot-2027/", [("mode", "brut"), ("rev", 1897.35)], ["rRni", "imp"]),
              ("brut-annuel/", [("annuel", 45000), ("mois", "13"), ("foyer", "c2")], ["netM", "rN", "rI"]),
              ("brut-annuel/35000-euros/", [], ["netM", "apres", "rI"]),
              ("brut-annuel/", [("annuel", 60000), ("statut", "ca"), ("foyer", "d2"), ("mut", 40)], ["netM", "rI", "rA"]),
              ("prime-brut-net/", [("montant", 1000), ("tmi", "0.11")], ["net", "apres"]),
              ("prime-brut-net/", [("montant", 2000), ("type", "ppvi"), ("tmi", "0.3")], ["net", "apres"]),
              ("salaire-interim-net/", [("taux", 13)], ["rI", "rC", "rT", "net"]),
              ("salaire-interim-net/", [("taux", 12.51), ("h25", 17.33)], ["rT", "net"]),
              ("prime-precarite-cdd/", [("sal", 2000), ("mois", 6), ("jours", 5)], ["net", "rC", "rN"]),
              ("cdi-ou-freelance/", [("avant", 0), ("frais", 0)], ["tjm", "sur", "rC", "rCa", "rU", "rI", "rR", "verdict"]),
              ("cdi-ou-freelance/", [("brut", 4500), ("mois", "13"), ("sit", "c"), ("conj", 2500), ("enf", "2"), ("act", "bicCom")], ["tjm", "rCa", "rI", "rR", "verdict"]),
              ("augmentation-net/", [], ["garde", "gardeS", "pour", "rC", "rI", "rP", "rG", "verdict"]),
              ("augmentation-net/", [("brut", 3000), ("aug", 5), ("unite", "p"), ("sit", "c"), ("conj", 1900), ("enf", "2"), ("cadre", True)], ["garde", "pour", "rP", "verdict"]),
              ("prime-activite/", [("n1", 1501.94)], ["pa", "tot"]),
              ("prime-activite/", [("sit", "c"), ("enf", "2"), ("n1", 1400), ("n2", 900), ("autres", 148)], ["pa", "rF", "rR"]),
              ("allocation-chomage/", [("sal", 3000)], ["net", "dur", "rJ"]),
              ("allocation-chomage/", [("sal", 2500), ("mois", 24), ("motif", "rc")], ["net", "dur", "durS"]),
              ("net-en-brut/", [("net", 2000)], ["brut", "an", "rA"]),
              ("net-en-brut/", [("net", 2500), ("quand", "apres"), ("foyer", "c2"), ("mut", 40), ("mois", "13")], ["brut", "an", "rN", "rI", "rA"]),
              ("net-en-brut/3000-euros/", [("statut", "fp")], ["brut", "an"]),
              ("acre-auto-entrepreneur/", [("ca", 2000)], ["gain", "fin", "rA", "rE"]),
              ("acre-auto-entrepreneur/", [("act", "vente"), ("debut", "2027-03-20"), ("ca", 3000)], ["gain", "gainS", "fin", "rA", "verdict"]),
              ("acre-auto-entrepreneur/", [("act", "cipav"), ("debut", "2026-06-15")], ["fin", "finS", "rA"]),
              ("plafond-auto-entrepreneur/", [("creation", "7"), ("mois", "9"), ("ca", 12000)], ["plaf", "reste", "rM", "verdict"]),
              ("plafond-auto-entrepreneur/", [("act", "m"), ("ca", 120000), ("serv", 90000)], ["plaf", "reste", "verdict"]),
              ("uber-eats-urssaf-2027/", [("ca", 300), ("h", 20), ("frais", 15)], ["vir", "net", "netS"]),
              ("uber-eats-urssaf-2027/", [("ca", 900), ("acre", "apres"), ("vl", True)], ["vir", "virS", "verdict"]),
              ("malt-urssaf-2027/", [("tjm", 400), ("j", 5)], ["vir", "pj", "verdict"]),
              ("malt-urssaf-2027/", [("tjm", 500), ("j", 10), ("act", "cipav"), ("acre", "avant"), ("vl", True)], ["vir", "rU", "rV"]),
              ("cotisations-plateformes-2027/", [("ca", 600), ("com", 16.6667), ("act", "bicCom"), ("vl", True), ("direct", 100)], ["rVir", "pre", "rDirU"])]:
        print(a[0] or "accueil", a[1], "→", go(*a))
    # Recherche et changement de profil sur l'accueil
    pg.goto("http://127.0.0.1:8765/"); pg.locator("input[value=ae]").check(force=True); pg.fill("#amt", "3000")
    if re.sub(r"\s", " ", pg.inner_text("#net")) != "2 361 €": err.append("accueil auto-entrepreneur : " + pg.inner_text("#net"))
    for q, attendu in [("35 000 brut par an", "brut-annuel/35000-euros/"), ("2000 net en brut", "net-en-brut/2000-euros/"), ("35k", "brut-annuel/35000-euros/"), ("chomage", "allocation-chomage/"), ("faire une facture", "facture-auto-entrepreneur/"),
                       ("caf", "prime-activite/"), ("tjm 400", "tjm/400-euros/"), ("smic", "smic-net/"), ("livreur", "uber-eats-urssaf-2027/"), ("impot", "impot-2027/"), ("salaire net", "salaire-brut-net/"), ("fiche de paie", "salaire-brut-net/")]:
        pg.fill(".accueil-cherche input", q); pg.wait_for_timeout(120)
        r = pg.eval_on_selector_all(".accueil-cherche .trouve a", "l=>l.map(a=>a.getAttribute('href'))")
        print("recherche", q, "→", [x.split("8765/")[1] for x in r[:3]])
        if not r or not r[0].endswith("/" + attendu): err.append(f"recherche {q} : {r[:1]}")
    pg.goto("http://127.0.0.1:8765/salarie/"); pg.click(".chercher"); pg.fill("dialog input", "devis"); pg.wait_for_timeout(150); pg.keyboard.press("Enter"); pg.wait_for_url("**/devis-auto-entrepreneur/")
    pg.goto("http://127.0.0.1:8765/widget/net.html"); w = pg.text_content("#n"); pg.goto("http://127.0.0.1:8765/widget/net.html?profil=ae"); w2 = pg.text_content("#n")
    if [re.sub(r"\D", "", x) for x in (w, w2)] != ["1979", "1968"]: err.append(f"widget {w} {w2}")
    err += js; b.close()
print(len(pages), "pages contrôlées,", len(err), "problème(s)"); print("\n".join(err[:60]))
