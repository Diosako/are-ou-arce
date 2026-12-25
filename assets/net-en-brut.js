/* Simulateur « net en brut » (utilise paie.js et annuel.js) */
function ficheMois(b, st) { return st === "fp" ? salaireTitulaire(b, 0.2) : salairePrive(b, st === "ca"); }
/* Brut mensuel pour un net visé ; foyer = null pour un net avant impôt */
function brutPourNet(net, st, foyer, mut) {
  function f(b) { var r = ficheMois(b, st), n = r.net - mut; return foyer ? n - impotAnnuel(Math.max(0, r.imposable - mut) * 12, foyer) / 12 : n; }
  var lo = 0, hi = net * 4 + 2000; for (var i = 0; i < 60; i++) { var m = (lo + hi) / 2; if (f(m) < net) lo = m; else hi = m; } return (lo + hi) / 2;
}
function initNetBrut() {
  function render() {
    var n = val("net"), st = $("statut").value, fo = FOYERS[$("foyer").value], mut = val("mut"), ap = $("quand").value === "apres", m = parseInt($("mois").value, 10);
    var b = n ? brutPourNet(n, st, ap ? fo : null, mut) : 0, r = ficheMois(b, st), net = Math.max(0, r.net - mut), imp = impotAnnuel(Math.max(0, r.imposable - mut) * 12, fo) / 12;
    put({brut: eur.format(b * 12 / m), brutS: "sur " + m + " mois", an: eur.format(b * 12), anS: "soit " + (b * 12 / 1000).toLocaleString("fr-FR", {maximumFractionDigits: 1}) + " k€",
      rB: eur.format(b), rC: "− " + eur.format(b - net), rN: eur.format(net), rI: "− " + eur.format(imp), rA: eur.format(net - imp)});
    $("verdict").textContent = b && b < PAIE.smicM - 1 && st !== "fp" ? "C'est moins que le SMIC à temps plein (" + eur.format(PAIE.smicM) + " brut) : ce net correspond à un temps partiel." : "";
  }
  $("form").addEventListener("input", render); $("form").addEventListener("change", render); render();
}
if (typeof module !== "undefined") module.exports = {brutPourNet: brutPourNet};
