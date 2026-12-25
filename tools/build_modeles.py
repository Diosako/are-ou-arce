"""Modèles Excel de facture et de devis (modeles/*.xlsx).  Les modèles Word viennent de tools/build_modeles.js."""
import datetime as dt
import pathlib

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

R = pathlib.Path(__file__).resolve().parent.parent / "modeles"
ENCRE, GRIS = "18222F", "596472"
F = lambda **k: Font(name="Arial", **{"size": 10, "color": ENCRE, **k})
FIN, GROS = Side(style="thin", color="C9CFC6"), Side(style="medium", color=ENCRE)
JAUNE = PatternFill("solid", bgColor="FFF6BF")
BANDE = PatternFill("solid", fgColor="E1E5DE")
EURO = '#,##0.00\\ "€"'
N = 14  # lignes de prestations


def feuille(ws, devis, ex):
    """ex = dictionnaire d'exemple, ou None pour la feuille vierge."""
    ws.sheet_view.showGridLines = False
    for c, w in zip("ABCDEF", (30, 14, 11, 11, 14, 15)):
        ws.column_dimensions[c].width = w
    v = lambda k: ex.get(k) if ex else None
    saisies = []

    def lib(cell, t, **k):
        ws[cell] = t
        ws[cell].font = F(**{"color": GRIS, "size": 9, **k})

    def champ(cell, k, fmt=None, fusion=None, **f):
        ws[cell] = v(k)
        ws[cell].font = F(**f)
        ws[cell].alignment = Alignment(wrap_text=True, vertical="top")
        if fmt:
            ws[cell].number_format = fmt
        if fusion:
            ws.merge_cells(fusion)
        saisies.append(cell)
    mot = "Devis" if devis else "Facture"
    ws["F1"] = mot
    ws["F1"].font, ws["F1"].alignment = F(size=22, bold=True), Alignment(horizontal="right")
    ws.row_dimensions[1].height = 32
    lib("A1", "Vos nom et prénom, suivis de « EI »")
    champ("A2", "nom", bold=True, size=12)
    for i, (t, k) in enumerate((("Adresse", "adr"), ("Code postal et ville", "ville"), ("SIRET", "siret"), ("Mail ou téléphone", "mail"))):
        lib(f"A{3 + 2 * i}", t)
        champ(f"A{4 + 2 * i}", k, fmt="@" if k == "siret" else None)
    for i, (t, k, fmt) in enumerate(((f"Numéro", "num", "@"), ("Date d'émission", "date", "DD/MM/YYYY"), ("Validité (jours)" if devis else "Délai de paiement (jours)", "delai", "0"))):
        lib(f"D{3 + i}", t)
        champ(f"F{3 + i}", k, fmt=fmt)
        ws[f"F{3 + i}"].alignment = Alignment(horizontal="right")
    lib("D6", "Valable jusqu'au" if devis else "Échéance")
    ws["F6"] = '=IF(OR(F4="",F5=""),"",F4+F5)'
    ws["F6"].number_format, ws["F6"].font, ws["F6"].alignment = "DD/MM/YYYY", F(bold=True), Alignment(horizontal="right")
    lib("D8", "Client")
    champ("D9", "client", fusion="D9:F9", bold=True, size=11)
    champ("D10", "cadr", fusion="D10:F10")
    champ("D11", "cville", fusion="D11:F11")
    champ("D12", "csiren", fusion="D12:F12")
    lib("D13", "Dernière ligne : SIREN du client s'il est professionnel", size=8)
    lib("A12", "Début prévu" if devis else "Date de la prestation ou de la vente")
    champ("A13", "presta")
    lib("A14", "Nature : prestation de services, livraison de biens, ou les deux")
    champ("A15", "nature")
    dv = DataValidation(type="list", formula1='"Prestation de services,Livraison de biens,Livraison de biens et prestation de services"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("A15")
    h = 17
    for c, t in zip("ABCDEF", ("Désignation", None, "Quantité", "Unité", "Prix unitaire", "Total")):
        ws[f"{c}{h}"] = t
        ws[f"{c}{h}"].font, ws[f"{c}{h}"].fill = F(bold=True, size=9), BANDE
        ws[f"{c}{h}"].border = Border(bottom=GROS)
        ws[f"{c}{h}"].alignment = Alignment(horizontal="left" if c in "AB" else "right", vertical="center")
    ws.row_dimensions[h].height = 20
    ws.merge_cells(f"A{h}:B{h}")
    for i in range(N):
        r = h + 1 + i
        ws.row_dimensions[r].height = 18
        ligne = ex["lignes"][i] if ex and i < len(ex["lignes"]) else (None,) * 4
        ws.merge_cells(f"A{r}:B{r}")
        for c, val in zip("ACDE", ligne):
            ws[f"{c}{r}"] = val
        ws[f"F{r}"] = f'=IF(OR(C{r}="",E{r}=""),"",ROUND(C{r}*E{r},2))'
        for c in "ABCDEF":
            ws[f"{c}{r}"].font = F()
            ws[f"{c}{r}"].border = Border(bottom=FIN)
            ws[f"{c}{r}"].alignment = Alignment(horizontal="left" if c in "AB" else "right", vertical="top", wrap_text=c == "A")
        ws[f"E{r}"].number_format = ws[f"F{r}"].number_format = EURO
        ws[f"C{r}"].number_format = "0.##"
    a, z = h + 1, h + N
    t = z + 2
    tot = [("Total HT", f"=SUM(F{a}:F{z})", EURO), ("Taux de TVA (0 si vous ne la facturez pas)", v("taux") if ex else 0, "0.0%"), ("Montant de la TVA", f"=ROUND(F{t}*F{t + 1},2)", EURO)]
    if not devis:
        tot.append(("Acompte déjà reçu", v("acompte") if ex else 0, EURO))
    for i, (l, f, fmt) in enumerate(tot):
        lib(f"D{t + i}", l)
        ws[f"F{t + i}"] = f
        ws[f"F{t + i}"].number_format, ws[f"F{t + i}"].font, ws[f"F{t + i}"].alignment = fmt, F(), Alignment(horizontal="right")
    ws.row_dimensions[t + 1].height = 24
    ws[f"D{t + 1}"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(f"D{t + 1}:E{t + 1}")
    q = t + len(tot)
    ws[f"D{q}"] = "Total du devis" if devis else "Net à payer"
    ws[f"F{q}"] = f"=F{t}+F{t + 2}" + ("" if devis else f"-F{t + 3}")
    ws[f"F{q}"].number_format = EURO
    for c in "DEF":
        ws[f"{c}{q}"].font = F(bold=True, size=12)
        ws[f"{c}{q}"].border = Border(top=GROS, bottom=GROS, left=GROS if c == "D" else None, right=GROS if c == "F" else None)
    ws[f"F{q}"].alignment = Alignment(horizontal="right", vertical="center")
    ws[f"D{q}"].alignment = Alignment(vertical="center")
    ws.row_dimensions[q].height = 24
    # mention de TVA : la référence change au 1er janvier 2027
    ws[f"A{t}"] = f'=IF(F{t + 1}>0,"",IF(AND(F4<>"",F4<DATE(2027,1,1)),"TVA non applicable, art. 293 B du CGI","TVA non applicable, art. L. 233-3 du CIBS"))'
    ws[f"A{t}"].font = F(bold=True)
    ws.merge_cells(f"A{t}:B{t}")
    if devis:
        lib(f"A{t + 1}", "Acompte demandé à la commande")
        champ(f"B{t + 1}", "acompte", fmt=EURO)
        lib(f"A{q + 2}", "Date, signature du client et mention « Devis reçu avant l'exécution des travaux, bon pour accord »")
        ws.merge_cells(f"A{q + 2}:F{q + 2}")
        for r in range(q + 3, q + 7):
            for c in "ABCDEF":
                ws[f"{c}{r}"].border = Border(top=FIN if r == q + 3 else None, bottom=FIN if r == q + 6 else None, left=FIN if c == "A" else None, right=FIN if c == "F" else None)
        fin = q + 8
        ws[f"A{fin}"] = "Devis gratuit. Les prix indiqués sont fermes jusqu'à la date de validité."
    else:
        lib(f"A{t + 1}", "Moyen de paiement et IBAN")
        champ(f"A{t + 2}", "paiement", fusion=f"A{t + 2}:B{t + 3}")
        fin = q + 2
        ws[f"A{fin}"] = ("Escompte pour paiement anticipé : néant. En cas de retard de paiement : pénalités égales à trois fois le taux d'intérêt légal et, pour un client professionnel, "
                         "indemnité forfaitaire de 40 € pour frais de recouvrement.")
    ws.merge_cells(f"A{fin}:F{fin}")
    ws[f"A{fin}"].font, ws[f"A{fin}"].alignment = F(size=8, color=GRIS), Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[fin].height = 26
    if not ex:  # les cases à remplir sont jaunes tant qu'elles sont vides
        for c in saisies + [f"A{a}", f"C{a}", f"E{a}"]:
            ws.conditional_formatting.add(c, FormulaRule(formula=[f'LEN(TRIM({c}))=0'], fill=JAUNE))
    ws.page_setup.paperSize, ws.page_setup.orientation = ws.PAPERSIZE_A4, "portrait"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_area = f"A1:F{fin}"
    ws.page_margins.left = ws.page_margins.right = 0.6
    ws.print_options.horizontalCentered = True


def guide(ws, devis):
    ws.column_dimensions["A"].width = 88
    mot = "devis" if devis else "facture"
    txt = ["Mode d'emploi", f"1. Remplissez les cases jaunes de la feuille « {'Devis' if devis else 'Facture'} ». Elles redeviennent blanches une fois remplies.",
           "2. Ajoutez vos lignes : désignation, quantité, unité, prix unitaire. Les totaux se calculent seuls.",
           "3. Laissez le taux de TVA à 0 si vous êtes en franchise : la bonne mention s'affiche, selon la date (art. 293 B du CGI en 2026, art. L. 233-3 du CIBS à partir du 1er janvier 2027).",
           f"4. Exportez la feuille en PDF avant de l'envoyer, et gardez une copie de chaque {mot}.",
           "Numérotation : une suite continue, sans trou ni doublon. Exemple : 2027-001, 2027-002, 2027-003.",
           "À partir du 1er septembre 2027, les factures envoyées à des clients professionnels devront passer par une plateforme agréée. Ce modèle ne la remplace pas.",
           f"Modèle gratuit de combien-net.fr, mis à jour le 25 décembre 2026. Version en ligne, sans Excel : https://combien-net.fr/{mot}-auto-entrepreneur/"]
    for i, t in enumerate(txt, 1):
        ws[f"A{i}"] = t
        ws[f"A{i}"].font, ws[f"A{i}"].alignment = F(bold=i == 1, size=14 if i == 1 else 10), Alignment(wrap_text=True, vertical="top")
    ws.sheet_view.showGridLines = False
    ws.page_setup.paperSize, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = ws.PAPERSIZE_A4, 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def main():
    R.mkdir(exist_ok=True)
    for devis in (False, True):
        mot = "Devis" if devis else "Facture"
        ex = dict(nom="Camille Martin EI", adr="12 rue des Exemples", ville="37000 Tours", siret="732 829 320 00074", mail="camille@exemple.fr", num="2027-001", date=dt.date(2027, 1, 12), delai=60 if devis else 30,
                  client="Boulangerie Exemple SARL", cadr="8 place du Marché", cville="37000 Tours", csiren="732 829 320", presta="Semaine du 1er février 2027" if devis else "Du 4 au 8 janvier 2027", nature="Prestation de services",
                  lignes=[("Création d'un logo, deux allers-retours compris", 1, "forfait", 450), ("Affiche A3 pour la vitrine", 2, "pièce", 80), ("Conseil sur place", 1.5, "h", 45)], taux=0, acompte=200 if devis else 0,
                  paiement="Virement, IBAN FR76 0000 0000 0000 0000 0000 000")
        wb = Workbook()
        ws = wb.active
        ws.title = mot
        feuille(ws, devis, None)
        feuille(wb.create_sheet("Exemple"), devis, ex)
        guide(wb.create_sheet("Mode d'emploi"), devis)
        wb.properties.title, wb.properties.creator = f"Modèle de {mot.lower()} auto-entrepreneur 2027", "combien-net.fr"
        wb.save(R / f"{mot.lower()}-auto-entrepreneur-2027.xlsx")
    print("modèles Excel créés")


if __name__ == "__main__":
    main()
