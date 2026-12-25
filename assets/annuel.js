/* Simulateur de salaire annuel, partagé par /brut-annuel/ et ses pages par montant */
var FOYERS = {s: [0, 0, 0, 1], p1: [0, 1, 1, 1], p2: [0, 2, 1, 1], c: [1, 0, 0, 1], c2: [1, 2, 0, 1], d: [1, 0, 0, 2], d2: [1, 2, 0, 2]};
/* Impôt annuel qui revient à cette personne : foyer = [couple, enfants, parent isolé, nombre de salaires identiques] */
function impotAnnuel(imposable, f) { return impotRevenu(imposable * 0.9 * f[3], !!f[0], f[1], !!f[2]).net / f[3]; }
function initAnnuel() {
  function render() {
    var a = val("annuel"), m = parseInt($("mois").value, 10), st = $("statut").value, mut = val("mut");
    var r = salaireAnnuel(a, st), net = Math.max(0, r.net - mut * 12), imp = impotAnnuel(Math.max(0, r.imposable - mut * 12), FOYERS[$("foyer").value]);
    put({
      netM: eur.format(net / m), netMs: "sur " + m + " mois, avant impôt", apres: eur.format((net - imp) / 12), apresS: "par mois en moyenne sur l'année",
      rB: eur.format(a), rBm: eur.format(a / m), rC: "− " + eur.format(r.total + mut * 12), rN: eur.format(net), rI: "− " + eur.format(imp), rA: eur.format(net - imp)
    });
    var s = a / 12 / PAIE.smicM;
    $("verdict").textContent = !a ? "" : s < 0.999 ? "Ce salaire annuel est inférieur au SMIC à temps plein (" + eur.format(PAIE.smicM * 12) + " brut par an) : il correspond à un temps partiel ou à une année incomplète."
      : "Ce salaire représente " + s.toLocaleString("fr-FR", {maximumFractionDigits: 2}) + " fois le SMIC. " + (m > 12 ? "Les mois ordinaires, vous touchez " + eur.format(net / m) + " ; le " + (m === 13 ? "13e mois s'ajoute" : "reste s'ajoute") + " en plus, souvent en fin d'année." : "");
  }
  $("form").addEventListener("input", render); $("form").addEventListener("change", render); render();
}
if (typeof module !== "undefined") module.exports = {FOYERS: FOYERS};
