"""Teste une liste d'adresses externes (une par ligne) et signale celles qui ne répondent plus."""
import concurrent.futures as cf, subprocess, sys
def test(u):
    r = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-m", "20", "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36", "-w", "%{http_code}", u], capture_output=True, text=True)
    return u, r.stdout or "000"
urls = open(sys.argv[1]).read().split()
with cf.ThreadPoolExecutor(6) as ex: res = list(ex.map(test, urls))
morts = [(c, u) for u, c in res if c in ("404", "410") or c.startswith("5")]
flou = [(c, u) for u, c in res if (c, u) not in morts and not c.startswith("2")]
print(f"{len(urls)} liens testés, {len(morts)} mort(s), {len(flou)} à vérifier à la main (site qui bloque les robots ou trop lent)")
for t, l in (("MORT", morts), ("À VÉRIFIER", flou)):
    for c, u in l: print(t, c, u)
sys.exit(bool(morts))
