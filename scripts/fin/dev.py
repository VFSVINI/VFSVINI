"""Uso local: python -m fin.dev <cache.json> <saida_dir> <tempo> <painel...>"""
import json
import sys
from pathlib import Path

from . import p_a
from .render import foto, pagina

cache, saida, tempo = sys.argv[1], Path(sys.argv[2]), float(sys.argv[3])
nomes = sys.argv[4:]
d = json.loads(Path(cache).read_text(encoding="utf-8"))
saida.mkdir(parents=True, exist_ok=True)
mapa = {"01": p_a.p01, "02": p_a.p02, "03": p_a.p03}
try:
    from . import p_b
    mapa.update({"04": p_b.p04, "05": p_b.p05, "06": p_b.p06, "06b": p_b.p06b})
except ImportError:
    pass
try:
    from . import p_c
    mapa.update({"07": p_c.p07, "08": p_c.p08, "09": p_c.p09})
except ImportError:
    pass
svgs = []
for n in nomes:
    s = mapa[n](d)
    (saida / f"{n}.svg").write_text(s, encoding="utf-8")
    svgs.append(s)
pagina(svgs, saida / "verify.html", tempo)
h = sum(int(s.split('height="')[1].split('"')[0]) for s in svgs) + 16 * len(svgs) + 40
foto(saida / "verify.html", saida / "verify.png", h)
print("ok", nomes, h)
