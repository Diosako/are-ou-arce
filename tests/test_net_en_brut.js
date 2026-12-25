// Compare assets/net-en-brut.js aux montants affichés dans les pages générées. Lancer : node tests/test_net_en_brut.js
const fs = require("fs"), vm = require("vm"), path = require("path");
const r = path.join(__dirname, ".."), c = vm.createContext({console, Intl, Math});
for (const f of ["paie.js", "annuel.js", "net-en-brut.js"]) vm.runInContext(fs.readFileSync(path.join(r, "assets", f), "utf8").replace(/if \(typeof module.*$/m, ""), c);
let n = 0, ko = 0;
for (const d of fs.readdirSync(path.join(r, "net-en-brut")).filter(x => /euros$/.test(x))) {
  const net = parseInt(d), h = fs.readFileSync(path.join(r, "net-en-brut", d, "index.html"), "utf8").replace(/[\u202f\u00a0]/g, " ");
  const cell = l => parseInt(new RegExp("<td>" + l + "</td><td>(?:<strong>)?([\\d ]+) €").exec(h)[1].replace(/ /g, ""));
  const js = s => vm.runInContext(`Math.round(brutPourNet(${net}, "${s}", null, 0))`, c);
  for (const [l, s] of [["Non-cadre du privé", "nc"], ["Cadre du privé", "ca"], ["Fonctionnaire titulaire", "fp"]]) { n++; if (Math.abs(cell(l) - js(s)) > 1) { ko++; console.log(d, l, cell(l), js(s)); } }
  const s1 = parseInt(/Seul, sans enfant<\/span><span>([\d ]+) €/.exec(h)[1].replace(/ /g, "")), j1 = vm.runInContext(`Math.round(brutPourNet(${net}, "nc", FOYERS.s, 0))`, c);
  n++; if (Math.abs(s1 - j1) > 1) { ko++; console.log(d, "après impôt", s1, j1); }
}
console.log(n, "montants comparés,", ko, "écart(s)"); process.exit(ko ? 1 : 0);
