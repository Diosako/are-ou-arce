/* Modèles Word de facture et de devis (modeles/*.docx).  Lancer : node tools/build_modeles.js */
const D = require("docx"), fs = require("fs"), path = require("path");
const {Paragraph: P, TextRun: T, Table, TableRow, TableCell, WidthType, AlignmentType: A, BorderStyle: B, ShadingType, VerticalAlign} = D;
const ENCRE = "18222F", GRIS = "596472", W = 9638, aucun = {style: B.NONE, size: 0, color: "FFFFFF"}, fin = {style: B.SINGLE, size: 4, color: "C9CFC6"}, gros = {style: B.SINGLE, size: 12, color: ENCRE};
const t = (s, o = {}) => new T({text: s, font: "Arial", size: 20, color: ENCRE, ...o});
const p = (s, o = {}, q = {}) => new P({spacing: {before: 0, after: 40}, ...q, children: Array.isArray(s) ? s : [t(s, o)]});
const cell = (kids, w, o = {}) => new TableCell({width: {size: w, type: WidthType.DXA}, children: kids, margins: {top: 60, bottom: 60, left: 90, right: 90}, verticalAlign: VerticalAlign.TOP, borders: {top: aucun, bottom: aucun, left: aucun, right: aucun}, ...o});
const table = (rows, cols) => new Table({width: {size: W, type: WidthType.DXA}, columnWidths: cols, rows, borders: {top: aucun, bottom: aucun, left: aucun, right: aucun, insideHorizontal: aucun, insideVertical: aucun}});

function doc(devis) {
  const mot = devis ? "Devis" : "Facture", d = {alignment: A.RIGHT}, c1 = 4800, c2 = W - c1, C = [4538, 1300, 1800, 2000];
  const tete = table([new TableRow({children: [
    cell([p("[Votre prénom et votre nom] EI", {bold: true, size: 26}), p("[Nom commercial, si vous en avez un]", {color: GRIS}), p("[Votre adresse]", {color: GRIS}), p("[Code postal et ville]", {color: GRIS}), p("SIRET : [14 chiffres]", {color: GRIS}), p("[Mail et téléphone]", {color: GRIS})], c1),
    cell([p(mot, {bold: true, size: 46}, d), p("N° [2027-001]", {bold: true}, d), p(`${devis ? "Émis" : "Émise"} le [date]`, {color: GRIS}, d), p(devis ? "Valable jusqu'au [date]" : "Échéance : [date]", {color: GRIS}, d)], c2)]})], [c1, c2]);
  const client = table([new TableRow({children: [cell([p("")], c1), cell([p("Client", {color: GRIS, size: 17}), p("[Nom du client ou de l'entreprise]", {bold: true, size: 22}), p("[Adresse]", {color: GRIS}), p("[Code postal et ville]", {color: GRIS}), p("SIREN : [9 chiffres, si le client est professionnel]", {color: GRIS})], c2)]})], [c1, c2]);
  const th = (s, w, o) => cell([p(s, {bold: true, size: 18}, o)], w, {shading: {type: ShadingType.CLEAR, fill: "E1E5DE", color: "auto"}, borders: {top: aucun, left: aucun, right: aucun, bottom: gros}});
  const li = (a, b, c, e) => new TableRow({cantSplit: true, children: [[a, 0], [b, 1], [c, 1], [e, 1]].map(([s, r], i) => cell([p(s, {}, r ? d : {})], C[i], {borders: {top: aucun, left: aucun, right: aucun, bottom: fin}}))});
  const lignes = table([new TableRow({tableHeader: true, children: [th("Désignation", C[0]), th("Quantité", C[1], d), th("Prix unitaire", C[2], d), th("Total", C[3], d)]}),
    li("[Exemple : création d'un logo, deux allers-retours compris]", "1", "450,00 €", "450,00 €"), li("[Autre prestation ou produit]", "2", "80,00 €", "160,00 €"), li("", "", "", ""), li("", "", "", "")], C);
  const tot = (a, b, f) => new TableRow({children: [cell([p("")], C[0]), cell([p(a, {bold: f, color: f ? ENCRE : GRIS})], C[1] + C[2], {columnSpan: 2, borders: f ? {top: gros, bottom: gros, left: gros, right: aucun} : undefined}), cell([p(b, {bold: f, size: f ? 24 : 20}, d)], C[3], f ? {borders: {top: gros, bottom: gros, right: gros, left: aucun}} : {})]});
  const totaux = table(devis ? [tot("Total du devis", "610,00 €", true)] : [tot("Total", "610,00 €"), tot("Acompte déjà versé", "0,00 €"), tot("Net à payer", "610,00 €", true)], C);
  const vide = () => p("", {size: 12});
  const bas = devis ? [p("Acompte demandé à la commande : [montant ou « aucun »]"), p("Devis gratuit. Les prix indiqués sont fermes jusqu'à la date de validité.", {color: GRIS, size: 17}), vide(),
      table([new TableRow({height: {value: 1500, rule: D.HeightRule.ATLEAST}, children: [cell([p("Date, signature du client et mention « Devis reçu avant l'exécution des travaux, bon pour accord »", {color: GRIS, size: 17})], W, {borders: {top: fin, bottom: fin, left: fin, right: fin}})]})], [W])]
    : [p("Paiement par virement, au plus tard le [date]. IBAN : [votre IBAN]"), vide(), p("Escompte pour paiement anticipé : néant. En cas de retard de paiement : pénalités égales à trois fois le taux d'intérêt légal et, pour un client professionnel, indemnité forfaitaire de 40 € pour frais de recouvrement.", {color: GRIS, size: 17})];
  return new D.Document({creator: "combien-net.fr", title: `Modèle de ${mot.toLowerCase()} auto-entrepreneur 2027`, sections: [{properties: {page: {size: {width: 11906, height: 16838}, margin: {top: 1000, bottom: 900, left: 1134, right: 1134}}},
    children: [tete, vide(), client, vide(), p(devis ? "Début prévu : [date ou période]" : "Date de la prestation ou de la vente : [date ou période]"), p("Nature de l'opération : [prestation de services / livraison de biens / les deux]", {color: GRIS}), vide(), lignes, vide(), totaux, vide(),
      p("TVA non applicable, art. L. 233-3 du CIBS", {bold: true}), ...bas]}]});
}
(async () => { for (const dv of [false, true]) fs.writeFileSync(path.join(__dirname, "..", "modeles", `${dv ? "devis" : "facture"}-auto-entrepreneur-2027.docx`), await D.Packer.toBuffer(doc(dv))); console.log("modèles Word créés"); })();
