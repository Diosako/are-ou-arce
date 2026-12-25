/* Écran de saisie du générateur de factures et de devis (utilise facture.js et micro.js) */
function initFacture(defaut) {
  var CLE = "combien-net-facture", MOI = ["nom", "enseigne", "adresse", "siret", "mail", "tel", "numTva", "iban", "bic"], F = $("form"), logo = null, logoImg = null, n = 0, essaye = false;
  var auj = new Date(), an = auj.getFullYear(), iso = an + "-" + ("0" + (auj.getMonth() + 1)).slice(-2) + "-" + ("0" + auj.getDate()).slice(-2);
  function lire() { try { return JSON.parse(localStorage.getItem(CLE)) || {}; } catch (e) { return {}; } }
  function ecrire(o) { try { if (o) localStorage.setItem(CLE, JSON.stringify(o)); else localStorage.removeItem(CLE); } catch (e) { /* stockage indisponible */ } }
  function type() { return F.type.value; }
  function ligne(d, q, p) {
    var i = ++n, e = document.createElement("div"); e.className = "ligne";
    e.innerHTML = '<div class="field"><label for="d' + i + '">Désignation</label><input id="d' + i + '" class="ld" type="text" placeholder="Création d\'un logo, 3 h de ménage…"></div>'
      + '<div class="trio"><div class="field"><label for="q' + i + '">Quantité</label><input id="q' + i + '" class="lq" type="number" min="0" step="any" inputmode="decimal"></div>'
      + '<div class="field"><label for="u' + i + '">Unité</label><select id="u' + i + '" class="lu"><option value="">–</option><option value="h">heure</option><option value="j">jour</option><option value="forfait">forfait</option><option value="pièce(s)">pièce</option><option value="m²">m²</option><option value="km">km</option></select></div>'
      + '<div class="field"><label for="p' + i + '">Prix unitaire (€)</label><input id="p' + i + '" class="lp" type="number" step="any" inputmode="decimal"></div></div>'
      + '<button type="button" class="lien" data-ret>Retirer cette ligne</button>';
    $("lignes").appendChild(e);
    e.querySelector(".ld").value = d || ""; e.querySelector(".lq").value = q || 1; e.querySelector(".lp").value = p || "";
    e.querySelector("[data-ret]").addEventListener("click", function () { e.remove(); if (!$("lignes").children.length) ligne(); maj(); });
    return e;
  }
  function num(v) { v = parseFloat(String(v).replace(",", ".")); return isFinite(v) ? v : 0; }
  function donnees() {
    var g = function (id) { return $(id).value.trim(); }, dv = type() === "devis", d = {type: type(), pro: F.cl.value === "pro", tva: F.tva.value === "oui", taux: num($("taux").value), nature: $("nature").value, moyen: $("moyen").value, delai: $("delai").value, acompte: num($("acompte").value), logo: logo};
    MOI.concat(["client", "clientAdr", "clientSiren", "numero", "date", "presta", "notes"]).forEach(function (k) { d[k] = g(k); });
    if (!d.date) d.date = iso;
    d.nom = d.nom.replace(/\s+(EI|entrepreneur individuel)$/i, "");
    d.echeance = plusJours(d.date, dv ? parseInt($("validite").value, 10) : parseInt(d.delai, 10));
    d.lignes = Array.from(document.querySelectorAll(".ligne")).map(function (e) { return {d: e.querySelector(".ld").value.trim(), q: num(e.querySelector(".lq").value), u: e.querySelector(".lu").value, p: num(e.querySelector(".lp").value)}; });
    return d;
  }
  function maj() {
    var d = donnees(), dv = d.type === "devis", mot = dv ? "devis" : "facture";
    document.querySelectorAll("[data-si]").forEach(function (e) { e.hidden = !{facture: !dv, devis: dv, pro: d.pro, tva: d.tva, sans: !d.tva, virement: !dv && d.moyen === "virement"}[e.getAttribute("data-si")]; });
    $("lNumero").textContent = "Numéro " + (dv ? "du devis" : "de la facture"); $("lPresta").textContent = dv ? "Début prévu" : d.nature === "b" ? "Date de la vente" : "Date de la prestation";
    $("lAcompte").textContent = dv ? "Acompte demandé à la commande (€)" : "Acompte déjà reçu (€)"; $("mention").textContent = mentionTva(d.date);
    $("dl").textContent = "Télécharger " + (dv ? "le devis" : "la facture") + " en PDF";
    var pg = miseEnPage(d), z = $("feuilles");
    while (z.children.length > pg.length) z.lastChild.remove();
    while (z.children.length < pg.length) { var c = document.createElement("canvas"); c.setAttribute("role", "img"); z.appendChild(c); }
    pg.forEach(function (p, i) { z.children[i].setAttribute("aria-label", "Aperçu, page " + (i + 1)); dessiner(z.children[i], p, logoImg); });
    $("pages").textContent = pg.length + (pg.length > 1 ? " pages" : " page");
    var m = manques(d), v = $("verdict"); v.className = "verdict" + (m.length && essaye ? " warn" : "");
    v.textContent = m.length ? (essaye ? "Il manque encore : " : "À remplir : ") + m.join(", ") + "." : "Toutes les mentions obligatoires de " + (dv ? "votre devis" : "votre facture") + " sont remplies.";
    var t = totaux(d), a = MICRO.activites[$("act").value], part = t.ht * (a.cotis + a.cfp);
    $("part").innerHTML = t.ht ? "Sur <strong>" + eur2.format(t.ht) + "</strong> encaissés, gardez <strong>" + eur2.format(part) + "</strong> pour l'Urssaf. Il vous reste <strong>" + eur2.format(t.ht - part) + "</strong> avant impôt." : "Ajoutez un prix pour voir ce qu'il vous restera.";
    return d;
  }
  function fichier(d) { return new File([pdf(miseEnPage(d), logo, (d.type === "devis" ? "Devis " : "Facture ") + d.numero)], (d.type + "-" + (d.numero || "a-completer")).replace(/[^\w.-]+/g, "-") + ".pdf", {type: "application/pdf"}); }
  function retenir(d) {
    if (!$("retenir").checked) return ecrire(null);
    var o = lire(); MOI.forEach(function (k) { o[k] = d[k]; }); o.act = $("act").value; o.tva = F.tva.value; o[d.type] = d.numero; ecrire(o);
  }
  function suivant(s) { var m = /^(.*?)(\d+)$/.exec(s || ""); if (!m) return an + "-001"; if (/^20\d\d\D/.test(s) && parseInt(s, 10) < an) return an + "-001"; return m[1] + String(+m[2] + 1).padStart(m[2].length, "0"); }
  // valeurs de départ
  var o = lire(); MOI.forEach(function (k) { if (o[k]) $(k).value = o[k]; });
  if (o.nom) $("retenir").checked = true; if (o.act) $("act").value = o.act; if (o.tva) F.tva.value = o.tva;
  F.type.value = defaut; $("numero").value = suivant(o[defaut]); $("date").value = iso; ligne();
  F.addEventListener("input", maj); F.addEventListener("change", function (e) { if (e.target.name === "type") $("numero").value = suivant(lire()[type()]); maj(); });
  $("ajout").addEventListener("click", function () { ligne().querySelector(".ld").focus(); maj(); });
  $("act").addEventListener("change", maj);
  $("logo").addEventListener("change", function () {
    var f = this.files[0]; if (!f) { logo = logoImg = null; return maj(); }
    var im = new Image(); im.onload = function () {
      var k = Math.min(1, 700 / Math.max(im.width, im.height)), c = document.createElement("canvas"); c.width = Math.max(1, Math.round(im.width * k)); c.height = Math.max(1, Math.round(im.height * k));
      var x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
      logo = {w: c.width, h: c.height, bin: atob(c.toDataURL("image/jpeg", 0.9).split(",")[1])}; logoImg = im; maj();
    }; im.src = URL.createObjectURL(f);
  });
  $("dl").addEventListener("click", function () {
    essaye = true; var d = maj(), f = fichier(d), a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; document.body.appendChild(a); a.click(); a.remove(); retenir(d); $("suite").hidden = false;
  });
  var essai = new File([""], "a.pdf", {type: "application/pdf"});
  if (navigator.canShare && navigator.canShare({files: [essai]})) { $("env").hidden = false; $("env").addEventListener("click", function () { var d = maj(); navigator.share({files: [fichier(d)]}).then(function () { retenir(d); $("suite").hidden = false; }).catch(function () {}); }); }
  $("retenir").addEventListener("change", function () { if (!this.checked) ecrire(null); });
  window.addEventListener("resize", maj); maj();
}
