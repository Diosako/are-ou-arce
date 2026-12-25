/* CDI ou freelance (micro-entreprise) : ce qui reste au foyer sur l'année, impôt compris. Utilise paie.js et micro.js. Même logique que tools/build_cdi_freelance.py. */
function impotFoyer(revenu, o) {
  var conj = o.couple && o.conjoint > 0 ? salaireAnnuel(o.conjoint * 12, "nc").imposable * 0.9 : 0;
  return impotRevenu(revenu + conj, o.couple, o.enfants, !o.couple && o.enfants > 0).net;
}
/* Net annuel du CDI après impôt, moins l'impôt que le foyer paierait sans ce salaire */
function resteCdi(brutAn, o) {
  var s = salaireAnnuel(brutAn, o.cadre ? "ca" : "nc"), i = impotFoyer(s.imposable * 0.9, o) - impotFoyer(0, o);
  return {net: s.net, impot: i, reste: s.net - i};
}
function resteFreelance(ca, o) {
  var a = MICRO.activites[o.act], c = ca * (a.cotis + a.cfp), i = impotFoyer(ca * (1 - a.abatt), o) - impotFoyer(0, o);
  return {cotis: c, impot: i, reste: ca - c - i - (o.frais || 0) * 12};
}
/* Chiffre d'affaires annuel qui laisse autant que le CDI et ses avantages */
function caEquivalent(cible, o) {
  var lo = 0, hi = cible * 4 + (o.frais || 0) * 40 + 1000;
  for (var i = 0; i < 60; i++) { var m = (lo + hi) / 2; if (resteFreelance(m, o).reste < cible) lo = m; else hi = m; }
  return hi;
}
