/* Barèmes salariés 2027 partagés par les simulateurs. Même logique que tools/bareme.py. */
var PAIE = {
  smicH: 12.51, smicM: 1897.35, h35: 35 * 52 / 12, pmss: 4075,
  vp: 0.069, vd: 0.004, aa1: 0.0315, ceg1: 0.0086, aa2: 0.0864, ceg2: 0.0108, cet: 0.0014,
  csgD: 0.068, csgND: 0.029, apec: 0.00024, pension: 0.111, rafp: 0.05,
  tranches: [[11855, 0], [30230, 0.11], [86438, 0.30], [185919, 0.41], [Infinity, 0.45]],
  decote: {1: 915, 2: 1513}, decoteT: 0.4525, qfDemi: 1847, qfIsole: 4356
};
function assietteCsg(b) { var m = 4 * PAIE.pmss; return Math.min(b, m) * 0.9825 + Math.max(0, b - m); }
function fiche(b, retraite, compl, apec) {
  var a = assietteCsg(b), nd = a * PAIE.csgND, csg = a * PAIE.csgD + nd, total = retraite + compl + apec + csg;
  return {retraite: retraite, compl: compl, apec: apec, csg: csg, total: total, net: b - total, imposable: b - total + nd};
}
/* Salarié du privé, cotisations légales, sans mutuelle ni prévoyance */
function salairePrive(b, cadre) {
  var P = PAIE, h = Math.min(b, 8 * P.pmss), t1 = Math.min(b, P.pmss), t2 = Math.max(0, h - P.pmss);
  return fiche(b, t1 * P.vp + b * P.vd,
    t1 * (P.aa1 + P.ceg1) + t2 * (P.aa2 + P.ceg2) + (b > P.pmss ? h * P.cet : 0),
    cadre ? Math.min(b, 4 * P.pmss) * P.apec : 0);
}
/* Fonctionnaire titulaire, primes = part des primes dans le brut */
function salaireTitulaire(b, primes) {
  var tr = b * (1 - primes), pr = b * primes;
  return fiche(b, tr * PAIE.pension, Math.min(pr, tr * 0.2) * PAIE.rafp, 0);
}
/* Brut correspondant à un net avant impôt */
function brutDepuisNet(net, f) {
  var lo = net, hi = net * 1.5 + 1;
  for (var i = 0; i < 60; i++) { var m = (lo + hi) / 2; if (f(m).net < net) lo = m; else hi = m; }
  return (lo + hi) / 2;
}
/* Heures supplémentaires sous le plafond : la réduction de 11,31 % efface les cotisations retraite */
function heuresSup(taux, h25, h50) {
  var brut = taux * (h25 * 1.25 + h50 * 1.5);
  return {brut: brut, net: brut * (1 - 0.9825 * (PAIE.csgD + PAIE.csgND))};
}
function baremeImpot(rni, parts) {
  var q = rni / parts, bas = 0, tot = 0;
  PAIE.tranches.forEach(function (t) { if (q > bas) tot += (Math.min(q, t[0]) - bas) * t[1]; bas = t[0]; });
  return tot * parts;
}
function impotRevenu(rni, couple, enfants, isole) {
  var P = PAIE, base = couple ? 2 : 1, demi = Math.min(enfants, 2) + Math.max(0, enfants - 2) * 2;
  var iso = isole && enfants > 0 && !couple, parts = base + demi * 0.5 + (iso ? 0.5 : 0);
  var plein = baremeImpot(rni, base), plafond = iso ? P.qfIsole + (demi - 1) * P.qfDemi : demi * P.qfDemi;
  var brut = demi ? Math.max(baremeImpot(rni, parts), plein - plafond) : plein;
  var dec = Math.max(0, P.decote[base] - P.decoteT * brut), net = Math.max(0, brut - dec);
  if (net < 61) net = 0;
  var tmi = 0, q = rni / parts, bas = 0;
  P.tranches.forEach(function (t) { if (q > bas) tmi = t[1]; bas = t[0]; });
  return {parts: parts, brut: brut, decote: Math.min(dec, brut), net: net, tmi: tmi};
}
/* Salaire annuel : plafonds régularisés sur 12 mois. statut : nc, ca ou fp */
function salaireAnnuel(a, statut) {
  var r = statut === "fp" ? salaireTitulaire(a / 12, 0.2) : salairePrive(a / 12, statut === "ca"), o = {};
  for (var k in r) o[k] = r[k] * 12;
  return o;
}
/* Net d'une prime versée en plus du salaire mensuel */
function primeNette(salaire, montant, statut) {
  if (statut === "fp") return montant * (1 - PAIE.rafp - 0.9825 * (PAIE.csgD + PAIE.csgND));
  return salaireAnnuel(salaire * 12 + montant, statut).net - salaireAnnuel(salaire * 12, statut).net;
}
/* Intérim ou CDD : indemnité de fin de contrat puis congés payés */
function precarite(base, taux, conges) {
  var ind = base * taux, cp = (base + ind) * conges;
  return {ind: ind, cp: cp, total: base + ind + cp};
}
/* Prime d'activité */
var PA = {base: 638.28, taux: 0.5985, bonus: 240.63, min: 15};
function paForfait(couple, enfants, isole) {
  if (isole && enfants && !couple) return PA.base * (1.28412 + 0.42804 * enfants);
  var k = 1 + (couple ? 0.5 : 0);
  for (var i = 1; i <= enfants; i++) k += i >= 3 ? 0.4 : (i === 1 && !couple ? 0.5 : 0.3);
  return PA.base * k;
}
function paBonus(net) {
  var bas = 59 * PAIE.smicH, haut = 138 * PAIE.smicH;
  return PA.bonus * Math.min(1, Math.max(0, (net - bas) / (haut - bas)));
}
function paLogement(n) { return (n === 1 ? 0.12 : n === 2 ? 0.24 : 0.297) * PA.base; }
function primeActivite(revenus, couple, enfants, isole, autres, logement) {
  var pro = revenus.reduce(function (a, b) { return a + b; }, 0), f = paForfait(couple, enfants, isole);
  var bonus = revenus.reduce(function (a, b) { return a + paBonus(b); }, 0), log = logement ? paLogement(1 + (couple ? 1 : 0) + enfants) : 0;
  var res = pro + autres + log, m = f + PA.taux * pro + bonus - Math.max(res, f);
  return {forfait: f, part: PA.taux * pro, bonus: bonus, ressources: Math.max(res, f), logement: log, montant: pro > 0 && m >= PA.min ? m : 0};
}
/* Ce qui reste au foyer chaque mois : nets + prime d'activité − impôt (abattement de 10 %) */
function disponible(brut, o) {
  var f = [salairePrive(brut, o.cadre)], somme = function (k) { return f.reduce(function (a, x) { return a + x[k]; }, 0); };
  if (brut <= 0) f = [];
  if (o.couple && o.conjoint > 0) f.push(salairePrive(o.conjoint, false));
  var net = somme("net"), imp = impotRevenu(somme("imposable") * 12 * 0.9, o.couple, o.enfants, !o.couple && o.enfants > 0).net / 12;
  var pa = primeActivite(f.map(function (x) { return x.net; }), o.couple, o.enfants, false, o.autres || 0, o.logement).montant;
  return {net: net, impot: imp, prime: pa, reste: net - imp + pa};
}
/* Hausse de brut nécessaire pour garder un montant donné en plus chaque mois */
function haussePour(brut, gain, o) {
  var lo = 0, hi = gain * 6 + 500, base = disponible(brut, o).reste;
  for (var i = 0; i < 50; i++) { var m = (lo + hi) / 2; if (disponible(brut + m, o).reste - base < gain) lo = m; else hi = m; }
  return hi;
}
/* Allocation chômage (ARE), salaire stable à temps plein */
var ARE = {fixe: 13.18, min: 32.13, seuilCsg: 61, degr: 92.57};
function arrondi(x) { return Math.round((x + 1e-9) * 100) / 100; }
function allocation(salaire, primesAn) {
  var sjr = arrondi(Math.min((salaire * 12 + primesAn) / 365, 4 * PAIE.pmss * 12 / 365));
  var aj = arrondi(Math.min(Math.max(0.404 * sjr + ARE.fixe, 0.57 * sjr, ARE.min), 0.75 * sjr));
  var ret = Math.min(0.03 * sjr, Math.max(0, aj - ARE.min)), ap = aj - ret, csg = Math.min(ap * 0.9825 * 0.067, Math.max(0, ap - ARE.seuilCsg));
  return {sjr: sjr, jour: aj, netJour: ap - csg, brut: aj * 30, net: (ap - csg) * 30, retraite: ret * 30, csg: csg * 30};
}
function dureeChomage(mois, age, rupture) {
  var d = Math.max(182, Math.ceil(mois * 365 / 12 * 0.75 - 1e-9));
  return Math.min(d, rupture ? (age < 55 ? 456 : 624) : (age < 55 ? 548 : age < 57 ? 685 : 822));
}
if (typeof module !== "undefined") module.exports = {PAIE: PAIE, salairePrive: salairePrive, salaireTitulaire: salaireTitulaire, brutDepuisNet: brutDepuisNet, heuresSup: heuresSup, impotRevenu: impotRevenu, salaireAnnuel: salaireAnnuel, primeNette: primeNette, precarite: precarite, paForfait: paForfait, primeActivite: primeActivite, allocation: allocation, disponible: disponible, haussePour: haussePour, dureeChomage: dureeChomage};
