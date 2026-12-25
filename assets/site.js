/* Navigation commune : recherche, rappel du résultat sur téléphone, sommaire. La page fonctionne aussi sans ce script. */
(function () {
  var me = document.currentScript, base = me.src.replace(/assets\/site\.js.*$/, "");
  var sans = function (s) { return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, " "); };
  var fmt = function (n) { return n.toLocaleString("fr-FR"); };
  var charge;
  function donnees(cb) {
    if (window.RECHERCHE) return cb(window.RECHERCHE);
    if (!charge) { charge = []; var s = document.createElement("script"); s.src = base + "assets/recherche.js" + (me.src.match(/\?.*$/) || [""])[0]; s.onload = function () { charge.forEach(function (f) { f(window.RECHERCHE); }); }; document.head.appendChild(s); }
    charge.push(cb);
  }
  /* « 2000 net », « 35k », « 35 000 € brut par an » : pages du montant le plus proche */
  function montants(q, D) {
    var m = /(\d[\d\s.\u202f\u00a0]*)(?:,\d+)?\s*(k)?/.exec(q); if (!m) return [];
    var n = parseInt(m[1].replace(/\D/g, ""), 10) * (m[2] ? 1000 : 1), out = [];
    if (/^20[23]\d$/.test(String(n)) && !/€|euro|net|brut/.test(q)) return [];
    var veut = {net: /\bnet\b/.test(q), an: /\ban|annuel|\bk\b/.test(q) || !!m[2], tjm: /tjm|jour/.test(q), ca: /chiffre|\bca\b|auto|micro|entrepreneur|encaiss/.test(q)};
    D.montants.forEach(function (f) {
      var a = f.valeurs, v = a.reduce(function (x, y) { return Math.abs(y - n) < Math.abs(x - n) ? y : x; });
      if (n < a[0] * .95 || n > a[a.length - 1] * 1.05) return;
      if ((veut.an && f.id !== "an") || (veut.tjm && f.id !== "tjm") || (veut.ca !== (f.id === "ca") && !veut.tjm && !veut.an)) return;
      out.push({t: f.titre.replace("%", fmt(v) + " €"), d: v === n ? f.desc : "Le montant le plus proche de " + fmt(n) + " €", u: f.url.replace("%", v), p: /en brut/.test(q) ? (f.id === "nb" ? 0 : 1) : 0});
    });
    return out.sort(function (a, b) { return a.p - b.p; });
  }
  function cherche(q, D) {
    q = sans(q).trim(); if (!q) return D.outils.filter(function (o) { return o.top; });
    var mots = q.replace(/\d[\d\s.,]*k?/g, " ").split(/[^a-z0-9]+/).filter(function (w) { return w.length > 1 && !/^(en|de|du|des|le|la|les|un|une|par|pour|et|ou|combien|euros?|mon|ma|mois|faire|calculer|calcul|simulateur)$/.test(w); });
    var r = !mots.length ? [] : D.outils.map(function (o) {
      var t = sans(o.t), tout = t + " " + sans(o.d + " " + o.k), s = 0;
      mots.forEach(function (w) { if ((" " + t).indexOf(" " + w) >= 0) s += (" " + t + " ").indexOf(" " + w + " ") >= 0 ? 4 : 3; else if ((" " + tout).indexOf(" " + w) >= 0) s += 2; else if (w.length > 3 && tout.indexOf(w.slice(0, -1)) >= 0) s += 1; else s -= 2; });
      return {o: o, s: s};
    }).filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; }).map(function (x) { return x.o; });
    return montants(q, D).concat(r).slice(0, 7);
  }
  function brancher(champ, liste) {
    var i = -1;
    function rendre() {
      donnees(function (D) {
        var r = cherche(champ.value, D); i = -1; liste.textContent = "";
        if (!champ.value && liste.dataset.vide) return;
        r.forEach(function (o) {
          var li = document.createElement("li"), a = document.createElement("a"), b = document.createElement("strong"), s = document.createElement("span");
          a.href = base + o.u; b.textContent = o.t; s.textContent = o.d; a.append(b, s); li.append(a); liste.append(li);
        });
        if (!r.length) { var v = document.createElement("li"); v.className = "vide"; v.textContent = "Aucun outil trouvé. Essayez un mot plus simple : salaire, facture, chômage…"; liste.append(v); }
      });
    }
    champ.addEventListener("input", rendre); champ.addEventListener("focus", rendre);
    champ.addEventListener("keydown", function (e) {
      var l = liste.querySelectorAll("a"); if (!l.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); i = (i + (e.key === "ArrowDown" ? 1 : -1) + l.length) % l.length; l.forEach(function (a, k) { a.classList.toggle("actif", k === i); }); }
      if (e.key === "Enter") { e.preventDefault(); l[Math.max(0, i)].click(); }
    });
    return rendre;
  }
  var LOUPE = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="9" r="6"/><path d="m14 14 4 4"/></svg>';
  function init() {
    var m = document.querySelector(".menu"), ici = m && m.querySelector("[aria-current]");
    if (ici && m.scrollWidth > m.clientWidth) m.scrollLeft = ici.offsetLeft - m.offsetLeft - 40;
    var lien = document.querySelector(".chercher"), boite;
    if (lien && window.HTMLDialogElement) lien.addEventListener("click", function (e) {
      e.preventDefault();
      if (!boite) {
        boite = document.createElement("dialog"); boite.className = "boite"; boite.setAttribute("aria-label", "Rechercher un calcul");
        boite.innerHTML = '<div class="haut"><span>Que voulez-vous calculer ?</span><button type="button">Fermer</button></div><div class="cherche">' + LOUPE + '<input type="search" aria-label="Rechercher un calcul" placeholder="Ex. : 2 000 net en brut" autocomplete="off"></div><ul class="trouve"></ul>';
        document.body.append(boite);
        boite.querySelector("button").onclick = function () { boite.close(); };
        boite.addEventListener("click", function (ev) { if (ev.target === boite) boite.close(); });
        brancher(boite.querySelector("input"), boite.querySelector("ul"));
      }
      boite.showModal(); boite.querySelector("input").focus();
    });
    var ac = document.querySelector(".accueil-cherche");
    if (ac) {
      var champ = ac.querySelector("input"), ul = ac.querySelector("ul"); ac.hidden = false; brancher(champ, ul);
      document.addEventListener("click", function (e) { if (!ac.contains(e.target)) ul.textContent = ""; });
      champ.addEventListener("keydown", function (e) { if (e.key === "Escape") ul.textContent = ""; });
    }
    /* Rappel du résultat sous le formulaire */
    var panel = document.querySelector(".tool .panel"), res = document.querySelector(".tool .results"), big = res && res.querySelector(".big");
    if (panel && big && window.IntersectionObserver) {
      var b = document.createElement("button"), s = document.createElement("span"), v = document.createElement("strong");
      b.type = "button"; b.className = "rappel"; b.dataset.off = 1; b.append(s, v); panel.append(b);
      var maj = function () { s.textContent = big.parentNode.querySelector("h3").textContent; v.textContent = big.textContent; };
      new MutationObserver(maj).observe(res, {subtree: true, childList: true, characterData: true}); maj();
      b.onclick = function () { res.scrollIntoView({block: "start"}); };
      new IntersectionObserver(function (e) { if (e[0].isIntersecting || e[0].boundingClientRect.top < 0) b.dataset.off = 1; else delete b.dataset.off; }, {rootMargin: "0px 0px -90px 0px"}).observe(big);
    }
    /* Sommaire : section en cours */
    var ls = document.querySelectorAll(".sommaire a");
    if (ls.length && window.IntersectionObserver) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) ls.forEach(function (a) { a.classList.toggle("ici", a.hash === "#" + e.target.id); }); }); }, {rootMargin: "-15% 0px -70% 0px"});
      ls.forEach(function (a) { var t = document.getElementById(a.hash.slice(1)); if (t) io.observe(t); });
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
