/* Facture et devis : une mise en page, deux sorties (aperçu à l'écran et PDF). Tout se passe dans le navigateur, rien n'est envoyé. */
var LARG = [[278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584,350,556,350,222,556,333,1000,556,556,333,1000,667,333,1000,350,611,350,350,222,222,333,333,350,556,1000,333,1000,500,333,944,350,500,667,278,333,556,556,556,556,260,556,333,737,370,556,584,333,737,333,400,584,333,333,333,556,537,278,333,333,365,556,834,834,834,611,667,667,667,667,667,667,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,500,556,556,556,556,278,278,278,278,556,556,556,556,556,556,556,584,611,556,556,556,556,500,556,500],
  [278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584,350,556,350,278,556,500,1000,556,556,333,1000,667,333,1000,350,611,350,350,278,278,500,500,350,556,1000,333,1000,556,333,944,350,500,667,278,333,556,556,556,556,280,556,333,737,370,556,584,333,737,333,400,584,333,333,333,611,556,278,333,333,365,556,834,834,834,611,722,722,722,722,722,722,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,556,556,556,556,556,278,278,278,278,611,611,611,611,611,611,611,584,611,611,611,611,611,556,611,556]];
var CP1252 = "\u20ac\u0081\u201a\u0192\u201e\u2026\u2020\u2021\u02c6\u2030\u0160\u2039\u0152\u008d\u017d\u008f\u0090\u2018\u2019\u201c\u201d\u2022\u2013\u2014\u02dc\u2122\u0161\u203a\u0153\u009d\u017e\u0178";

/* ---------- texte ---------- */
function codes(s) {
  var r = [];
  Array.from(String(s).replace(/[\u202f\u2009\u2007]/g, "\u00a0").replace(/\u2212/g, "-").replace(/[\t\r]/g, " ")).forEach(function (ch) {
    var c = ch.codePointAt(0), i;
    if ((c >= 32 && c < 127) || (c >= 160 && c <= 255)) return r.push(c);
    if ((i = CP1252.indexOf(ch)) >= 0) return r.push(128 + i);
    var d = ch.normalize("NFD").replace(/[\u0300-\u036f]/g, "").charCodeAt(0);
    r.push(d >= 32 && d < 127 ? d : 63);
  });
  return r;
}
function largeur(s, z, b) { return codes(s).reduce(function (t, c) { return t + LARG[b ? 1 : 0][c - 32]; }, 0) * z / 1000; }
function couper(s, z, b, max) {
  var out = [];
  String(s).split("\n").forEach(function (l) {
    var cur = "";
    l.split(" ").forEach(function (m) {
      while (largeur(m, z, b) > max) { // mot plus long que la colonne
        var k = m.length; while (k > 1 && largeur(m.slice(0, k), z, b) > max) k--;
        if (cur) { out.push(cur); cur = ""; }
        out.push(m.slice(0, k)); m = m.slice(k);
      }
      var t = cur ? cur + " " + m : m;
      if (largeur(t, z, b) > max) { out.push(cur); cur = m; } else cur = t;
    });
    out.push(cur);
  });
  return out;
}
function dateFr(iso) {
  var p = String(iso || "").split("-"); if (p.length !== 3) return "";
  var mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"], j = parseInt(p[2], 10);
  return (j === 1 ? "1er" : j) + " " + mois[p[1] - 1] + " " + p[0];
}
function plusJours(iso, n) {
  var p = iso.split("-"), d = new Date(Date.UTC(+p[0], p[1] - 1, +p[2] + n));
  return d.toISOString().slice(0, 10);
}
function euros(v) { return new Intl.NumberFormat("fr-FR", {minimumFractionDigits: 2, maximumFractionDigits: 2}).format(v) + " €"; }
function nombre(v) { return new Intl.NumberFormat("fr-FR", {maximumFractionDigits: 3}).format(v); }
function centimes(v) { return Math.round((v + 1e-9) * 100) / 100; }
function chiffres(s) { return String(s || "").replace(/\D/g, ""); }
function luhn(s) { var t = 0, n = s.length; for (var i = 0; i < n; i++) { var c = +s[n - 1 - i]; if (i % 2) { c *= 2; if (c > 9) c -= 9; } t += c; } return n > 0 && t % 10 === 0; }
function siretFr(s) { var c = chiffres(s); return c.length === 14 ? "SIRET " + c.replace(/(\d{3})(\d{3})(\d{3})(\d{5})/, "$1 $2 $3 $4") : c.length === 9 ? "SIREN " + c.replace(/(\d{3})(\d{3})(\d{3})/, "$1 $2 $3") : s ? "SIRET " + s : ""; }
/* La mention de franchise de TVA change de référence au 1er janvier 2027 */
function mentionTva(iso) { return iso && iso < "2027-01-01" ? "TVA non applicable, art. 293 B du CGI" : "TVA non applicable, art. L. 233-3 du CIBS"; }

/* ---------- calcul ---------- */
function totaux(d) {
  var ht = centimes(d.lignes.reduce(function (t, l) { return t + centimes(l.q * l.p); }, 0)), tva = d.tva ? centimes(ht * d.taux / 100) : 0, ttc = centimes(ht + tva);
  return {ht: ht, tva: tva, ttc: ttc, net: centimes(ttc - (d.type === "devis" ? 0 : d.acompte || 0))};
}
/* Mentions obligatoires qui manquent encore */
function manques(d) {
  var m = [], s = chiffres(d.siret);
  if (!d.nom) m.push("votre nom et prénom");
  if (!d.adresse) m.push("votre adresse");
  if (!s) m.push("votre numéro SIRET ou SIREN"); else if ((s.length !== 14 && s.length !== 9) || !luhn(s)) m.push("un numéro SIRET valide (14 chiffres, ou 9 pour le SIREN)");
  if (!d.client) m.push("le nom du client");
  if (!d.clientAdr) m.push("l'adresse du client");
  if (!d.numero) m.push("le numéro " + (d.type === "devis" ? "du devis" : "de la facture"));
  if (!d.lignes.some(function (l) { return l.d && l.q * l.p; })) m.push("au moins une ligne avec un prix");
  if (d.type !== "devis" && !d.presta) m.push("la date de la prestation ou de la vente");
  if (d.tva && !d.numTva) m.push("votre numéro de TVA");
  return m;
}

/* ---------- mise en page (points PDF, origine en bas à gauche) ---------- */
function miseEnPage(d) {
  var L = 595.28, H = 841.89, M = 48, R = L - M, EN = [.094, .133, .184], GR = [.38, .42, .47], LI = [.72, .75, .72], FO = [.925, .94, .915];
  var pages = [], p, y, t = totaux(d), devis = d.type === "devis", nom = (d.nom || "Votre nom") + " EI";
  function page() { p = []; pages.push(p); y = H - M; }
  function T(x, yy, s, z, o) { o = o || {}; p.push({k: "t", x: x, y: yy, s: s, z: z, b: !!o.b, c: o.c || EN, a: o.a || "g"}); }
  function trait(x1, y1, x2, y2, e, c) { p.push({k: "l", x: x1, y: y1, x2: x2, y2: y2, e: e || .6, c: c || LI}); }
  function lignes(x, liste, z, inter, o) { liste.forEach(function (s) { T(x, y, s, z, o); y -= inter; }); }
  page();
  // émetteur
  if (d.logo) { var hl = Math.min(56, 150 * d.logo.h / d.logo.w), wl = hl * d.logo.w / d.logo.h; p.push({k: "i", x: M, y: y - hl + 8, w: wl, h: hl}); y -= hl + 10; }
  lignes(M, couper(nom, 13, true, 240), 13, 16, {b: true});
  var moi = []; if (d.enseigne) moi.push(d.enseigne);
  moi = moi.concat(couper(d.adresse || "Votre adresse", 9.5, false, 240));
  if (d.siret) moi.push(siretFr(d.siret)); if (d.tva && d.numTva) moi.push("TVA " + d.numTva); if (d.mail) moi.push(d.mail); if (d.tel) moi.push(d.tel);
  lignes(M, moi, 9.5, 13, {c: GR});
  var bas = y;
  // titre et dates
  y = H - M - 6; T(R, y, devis ? "Devis" : "Facture", 24, {b: true, a: "d"}); y -= 22;
  var info = [(d.numero ? "N° " + d.numero : "N° à compléter"), "Émis" + (devis ? "" : "e") + " le " + dateFr(d.date)];
  info.push(devis ? "Valable jusqu'au " + dateFr(d.echeance) : d.delai === "0" ? "Payable à réception" : "Échéance : " + dateFr(d.echeance));
  info.forEach(function (s, i) { T(R, y, s, i ? 9.5 : 11, {a: "d", b: !i, c: i ? GR : EN}); y -= i ? 13 : 16; });
  // client
  y = Math.min(bas, y) - 18; var xc = 318; T(xc, y, "Client", 8.5, {c: GR}); y -= 15;
  lignes(xc, couper(d.client || "Nom du client", 11, true, R - xc), 11, 14, {b: true});
  var lui = couper(d.clientAdr || "Adresse du client", 9.5, false, R - xc); if (d.pro && d.clientSiren) lui.push(siretFr(d.clientSiren));
  lignes(xc, lui, 9.5, 13, {c: GR});
  y -= 14;
  var nature = {s: "prestation de services", b: "livraison de biens", m: "livraison de biens et prestation de services"}[d.nature];
  T(M, y, (devis ? "Début prévu : " : d.nature === "b" ? "Date de la vente : " : "Date de la prestation : ") + (d.presta || "à compléter"), 9.5); y -= 13;
  T(M, y, "Nature de l'opération : " + nature, 9.5, {c: GR}); y -= 24;
  // tableau
  var xQ = 372, xP = 460;
  function entete() {
    p.push({k: "r", x: M, y: y - 7, w: R - M, h: 21, c: FO});
    T(M + 8, y, "Désignation", 9, {b: true}); T(xQ, y, "Quantité", 9, {b: true, a: "d"}); T(xP, y, "Prix unitaire" + (d.tva ? " HT" : ""), 9, {b: true, a: "d"}); T(R - 8, y, "Total" + (d.tva ? " HT" : ""), 9, {b: true, a: "d"});
    trait(M, y - 7, R, y - 7, 1, EN); y -= 23;
  }
  entete();
  d.lignes.filter(function (l) { return l.d || l.q * l.p; }).forEach(function (l) {
    var txt = couper(l.d || "Désignation", 10, false, 250), h = txt.length * 13 + 9;
    if (y - h < 90) { page(); entete(); }
    var y0 = y; txt.forEach(function (s, i) { T(M + 8, y0 - i * 13, s, 10); });
    T(xQ, y0, nombre(l.q) + (l.u ? " " + l.u : ""), 10, {a: "d"}); T(xP, y0, euros(l.p), 10, {a: "d"}); T(R - 8, y0, euros(centimes(l.q * l.p)), 10, {a: "d"});
    y -= h; trait(M, y + 9, R, y + 9, .5); y -= 5;
  });
  // totaux
  var tot = d.tva ? [["Total HT", t.ht], ["TVA " + nombre(d.taux) + " %", t.tva]] : [], deduit = !devis && d.acompte;
  if (deduit) tot.push([d.tva ? "Total TTC" : "Total", t.ttc], ["Acompte déjà versé", -d.acompte]);
  if (y - (tot.length * 17 + 190) < 60) page();
  y -= 8; var yt = y;
  tot.forEach(function (l) { T(350, y, l[0], 10, {c: GR}); T(R - 8, y, l[1] < 0 ? "- " + euros(-l[1]) : euros(l[1]), 10, {a: "d"}); y -= 17; });
  y -= tot.length ? 13 : 8; p.push({k: "c", x: 340, y: y - 10, w: R - 340, h: 28, e: 1.2, c: EN});
  T(350, y, devis ? (d.tva ? "Total TTC" : "Total du devis") : d.tva && !deduit ? "Total TTC à payer" : "Net à payer", 11, {b: true}); T(R - 8, y, euros(t.net), 13, {a: "d", b: true}); y -= 30;
  // à gauche des totaux : TVA et règlement
  var yb = y; y = yt;
  if (!d.tva) lignes(M, couper(mentionTva(d.date), 9.5, true, 270), 9.5, 13, {b: true});
  if (!devis) {
    y -= 5; var reg = "Paiement par " + d.moyen + (d.delai === "0" ? ", à réception de la facture." : ", au plus tard le " + dateFr(d.echeance) + ".");
    lignes(M, couper(reg, 9.5, false, 270), 9.5, 13);
    if (d.iban && d.moyen === "virement") lignes(M, couper("IBAN : " + d.iban.replace(/\s/g, "").replace(/(.{4})/g, "$1 ").trim() + (d.bic ? "\nBIC : " + d.bic : ""), 9.5, false, 270), 9.5, 13);
  }
  y = Math.min(y, yb) - 12;
  if (d.notes) { lignes(M, couper(d.notes, 9.5, false, R - M), 9.5, 13); y -= 8; }
  if (devis) {
    if (y < 175) page();
    p.push({k: "c", x: 318, y: y - 92, w: R - 318, h: 92, e: .8, c: LI});
    var ys = y - 15; couper("Date, signature du client et mention « Devis reçu avant l'exécution des travaux, bon pour accord »", 8.5, false, R - 318 - 20).forEach(function (s) { T(328, ys, s, 8.5, {c: GR}); ys -= 11; });
  }
  // conditions et pied de page
  var cond = devis ? "Devis gratuit. Les prix indiqués sont fermes jusqu'à la date de validité." + (d.acompte ? " Acompte de " + euros(d.acompte) + " à la commande." : "")
    : d.pro ? "Escompte pour paiement anticipé : néant. En cas de retard de paiement : pénalités égales à trois fois le taux d'intérêt légal, et indemnité forfaitaire de 40 € pour frais de recouvrement."
    : "Escompte pour paiement anticipé : néant. En cas de retard de paiement : pénalités au taux d'intérêt légal.";
  pages.forEach(function (pg, i) {
    p = pg;
    if (i === pages.length - 1) couper(cond, 8, false, R - M).reverse().forEach(function (s, k) { T(M, 56 + k * 10.5, s, 8, {c: GR}); });
    trait(M, 46, R, 46, .5); T(M, 34, nom + (d.siret ? ", " + siretFr(d.siret) : ""), 8, {c: GR}); T(R, 34, (devis ? "Devis " : "Facture ") + (d.numero || "") + ", page " + (i + 1) + " sur " + pages.length, 8, {c: GR, a: "d"});
  });
  return pages;
}

/* ---------- sortie PDF ---------- */
function pdf(pages, logo, titre) {
  function f(n) { return String(Math.round(n * 100) / 100); }
  function hex(s) { return "<" + codes(s).map(function (c) { return (c < 16 ? "0" : "") + c.toString(16); }).join("") + ">"; }
  var obj = [], out = "%PDF-1.4\n%\u00e2\u00e3\u00cf\u00d3\n", pos = [], base = logo ? 6 : 5;
  obj[1] = "<</Type/Catalog/Pages 2 0 R/Lang(fr-FR)>>";
  obj[2] = "<</Type/Pages/Count " + pages.length + "/Kids[" + pages.map(function (_, i) { return (base + 2 * i) + " 0 R"; }).join(" ") + "]>>";
  obj[3] = "<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>";
  obj[4] = "<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold/Encoding/WinAnsiEncoding>>";
  if (logo) obj[5] = "<</Type/XObject/Subtype/Image/Width " + logo.w + "/Height " + logo.h + "/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length " + logo.bin.length + ">>\nstream\n" + logo.bin + "\nendstream";
  pages.forEach(function (pg, i) {
    var s = pg.map(function (o) {
      var c = o.c ? o.c.map(f).join(" ") : "";
      if (o.k === "t") { var x = o.a === "d" ? o.x - largeur(o.s, o.z, o.b) : o.x; return "BT " + c + " rg /F" + (o.b ? 2 : 1) + " " + f(o.z) + " Tf " + f(x) + " " + f(o.y) + " Td " + hex(o.s) + " Tj ET"; }
      if (o.k === "l") return c + " RG " + f(o.e) + " w " + f(o.x) + " " + f(o.y) + " m " + f(o.x2) + " " + f(o.y2) + " l S";
      if (o.k === "r") return c + " rg " + [o.x, o.y, o.w, o.h].map(f).join(" ") + " re f";
      if (o.k === "c") return c + " RG " + f(o.e) + " w " + [o.x, o.y, o.w, o.h].map(f).join(" ") + " re S";
      return logo ? "q " + f(o.w) + " 0 0 " + f(o.h) + " " + f(o.x) + " " + f(o.y) + " cm /Im1 Do Q" : "";
    }).join("\n");
    obj[base + 2 * i] = "<</Type/Page/Parent 2 0 R/MediaBox[0 0 595.28 841.89]/Resources<</Font<</F1 3 0 R/F2 4 0 R>>" + (logo ? "/XObject<</Im1 5 0 R>>" : "") + ">>/Contents " + (base + 2 * i + 1) + " 0 R>>";
    obj[base + 2 * i + 1] = "<</Length " + s.length + ">>\nstream\n" + s + "\nendstream";
  });
  obj.push("<</Title" + hex(titre) + "/Producer(combien-net.fr)>>");
  for (var n = 1; n < obj.length; n++) { pos[n] = out.length; out += n + " 0 obj\n" + obj[n] + "\nendobj\n"; }
  var x = out.length; out += "xref\n0 " + obj.length + "\n0000000000 65535 f \n";
  for (n = 1; n < obj.length; n++) out += ("0000000000" + pos[n]).slice(-10) + " 00000 n \n";
  out += "trailer\n<</Size " + obj.length + "/Root 1 0 R/Info " + (obj.length - 1) + " 0 R>>\nstartxref\n" + x + "\n%%EOF";
  var u = new Uint8Array(out.length); for (var i = 0; i < out.length; i++) u[i] = out.charCodeAt(i) & 255;
  return u;
}

/* ---------- aperçu ---------- */
function dessiner(cv, pg, logoImg) {
  var w = cv.clientWidth || 340, r = Math.max(2, window.devicePixelRatio || 1); cv.width = w * r; cv.height = w * r * 841.89 / 595.28;
  var x = cv.getContext("2d"), k = cv.width / 595.28; x.setTransform(k, 0, 0, k, 0, 0); x.fillStyle = "#fff"; x.fillRect(0, 0, 595.28, 841.89);
  var col = function (c) { return "rgb(" + c.map(function (v) { return Math.round(v * 255); }).join(",") + ")"; };
  pg.forEach(function (o) {
    var y = 841.89 - o.y;
    if (o.k === "t") { x.fillStyle = col(o.c); x.font = (o.b ? "bold " : "") + o.z + "px Helvetica, Arial, sans-serif"; x.textAlign = o.a === "d" ? "right" : "left"; x.fillText(o.s, o.x, y); }
    else if (o.k === "l") { x.strokeStyle = col(o.c); x.lineWidth = o.e; x.beginPath(); x.moveTo(o.x, y); x.lineTo(o.x2, 841.89 - o.y2); x.stroke(); }
    else if (o.k === "r") { x.fillStyle = col(o.c); x.fillRect(o.x, y - o.h, o.w, o.h); }
    else if (o.k === "c") { x.strokeStyle = col(o.c); x.lineWidth = o.e; x.strokeRect(o.x, y - o.h, o.w, o.h); }
    else if (logoImg) x.drawImage(logoImg, o.x, y - o.h, o.w, o.h);
  });
}
if (typeof module !== "undefined") module.exports = {codes: codes, largeur: largeur, couper: couper, dateFr: dateFr, plusJours: plusJours, luhn: luhn, mentionTva: mentionTva, totaux: totaux, manques: manques, miseEnPage: miseEnPage, pdf: pdf};
