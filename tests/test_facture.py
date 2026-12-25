"""Parcours complet du générateur : saisie, PDF téléchargé et relu, passage devis/facture, mémoire de l'appareil."""
import functools, http.server, pathlib, re, subprocess, sys, tempfile, threading
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(R))); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def lire(p): return re.sub(r"[\s\u00a0\u202f]+", " ", subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout)
with sync_playwright() as pw, tempfile.TemporaryDirectory() as t:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); c = b.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True, locale="fr-FR")
    c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort()); pg = c.new_page(); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
    pg.goto(f"http://127.0.0.1:{P}/facture-auto-entrepreneur/")
    assert "À remplir" in pg.inner_text("#verdict"), pg.inner_text("#verdict")
    for k, v in dict(nom="Zoé Lefèvre", adresse="3 rue de l'Œuvre\n37000 Tours", siret="732 829 320 00074", client="Été & Fils", clientAdr="1 place\n75001 Paris", clientSiren="732829320", numero="2027-007", date="2027-01-05", presta="4 janvier 2027", iban="FR7630006000011234567890189", acompte="100").items(): pg.fill("#" + k, v)
    pg.fill(".ligne .ld", "Création d’un site"); pg.fill(".ligne .lp", "450.50"); pg.click("#ajout"); pg.fill(".ligne:nth-child(2) .ld", "Heures de conseil"); pg.fill(".ligne:nth-child(2) .lq", "2.5"); pg.fill(".ligne:nth-child(2) .lp", "40"); pg.select_option(".ligne:nth-child(2) .lu", "h")
    assert "Toutes les mentions" in pg.inner_text("#verdict"), pg.inner_text("#verdict")
    pg.check("#retenir")
    def dl(n):
        with pg.expect_download() as d: pg.click("#dl")
        p = f"{t}/{n}.pdf"; d.value.save_as(p); return d.value.suggested_filename, lire(p)
    nom, x = dl("f")
    assert nom == "facture-2027-007.pdf", nom
    for a in ("Zoé Lefèvre EI", "SIRET 732 829 320 00074", "Facture", "N° 2027-007", "Échéance : 4 février 2027", "Création d’un site", "2,5 h", "550,50 €", "- 100,00 €", "Net à payer 450,50 €", "TVA non applicable, art. L. 233-3 du CIBS", "FR76 3000 6000 0112 3456 7890 189", "40 €", "3 rue de l'Œuvre"): assert a in x, (a, x)
    pg.fill("#date", "2026-12-30"); assert "293 B" in dl("a")[1]; pg.fill("#date", "2027-01-05")
    pg.click("text=Avec TVA"); pg.fill("#numTva", "FR32732829320"); x = dl("t")[1]; assert "TVA 20 % 110,10 €" in x and "660,60 €" in x and "Net à payer 560,60 €" in x and "non applicable" not in x, x
    pg.click("text=Sans TVA"); pg.click(".seg >> text=Devis"); assert "Télécharger le devis" in pg.inner_text("#dl"); x = dl("d")[1]; assert "Valable jusqu'au" in x and "bon pour accord" in x and "Total du devis 550,50 €" in x and "IBAN" not in x, x
    pg.reload(); assert pg.input_value("#nom") == "Zoé Lefèvre" and pg.input_value("#numero") == "2027-008", pg.input_value("#numero")
    pg.uncheck("#retenir"); pg.reload(); assert pg.input_value("#nom") == ""
    pg.goto(f"http://127.0.0.1:{P}/devis-auto-entrepreneur/"); assert "Télécharger le devis" in pg.inner_text("#dl")
    assert pg.evaluate("document.documentElement.scrollWidth") <= 391
    pg.goto(f"http://127.0.0.1:{P}/seuil-tva-auto-entrepreneur/")
    def s(**v):
        for k, w in v.items(): (pg.select_option if pg.locator("#" + k).evaluate("e=>e.tagName") == "SELECT" else pg.fill)("#" + k, w)
        return pg.inner_text("#tva"), re.sub(r"\s", " ", pg.inner_text("#rB")), re.sub(r"\s", " ", pg.inner_text("#an"))
    print(s(), s(prec="38000"), s(prec="30000", par="4000"), s(par="3000"), s(act="v", par="7500"), s(act="s", creation="7", mois="7", par="3000"), s(par="4000"))
    assert not err, err; b.close()
print("ok générateur de factures et seuils de TVA")
