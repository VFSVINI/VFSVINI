"""Gera todos os paineis (SVG animado + PNG estatico) em um diretorio de saida.

Uso: python -m fin.build <saida>   (de dentro de scripts/)  | variaveis: GITHUB_TOKEN, GITHUB_USER, FIN_CACHE
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import data, p_a, p_b, p_c

# (arquivo, funcao, instante do quadro estatico em segundos)
PAINEIS = [
    ("01-cotacoes", p_a.p01, 6), ("02-perfil", p_a.p02, 6), ("03-arquitetura", p_a.p03, 6),
    ("04-atividade", p_b.p04, 8), ("05-mapa", p_b.p05, 6), ("06-contribuicoes", p_b.p06, 19.3),
    ("07-detalhe", p_b.p06b, 1.5), ("08-projetos", p_c.p07, 6), ("09-carteira", p_c.p08, 10), ("10-rodape", p_c.p09, 1),
]


def chrome():
    for c in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(c):
            return shutil.which(c)
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if Path(p).exists():
            return p
    return None


def png(svg_text, destino, altura, tempo, navegador):
    """Quadro estatico: congela a animacao no instante `tempo` e fotografa em 2x."""
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "p.html"
        h.write_text('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#05070A">' + svg_text +
                     f'<script>document.querySelectorAll("svg").forEach(s=>{{s.pauseAnimations();s.setCurrentTime({tempo})}})</script>', encoding="utf-8")
        subprocess.run([navegador, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size=900,{altura}", f"--screenshot={Path(destino).resolve()}", h.resolve().as_uri()],
                       capture_output=True, timeout=120)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    d = data.carregar(os.environ.get("FIN_CACHE"))
    nav = chrome()
    if not nav:
        print("aviso: Chrome nao encontrado; os PNG estaticos nao serao gerados")
    for nome, fn, t in PAINEIS:
        s = fn(d)
        (out / f"{nome}.svg").write_text(s, encoding="utf-8")
        h = int(s.split('height="')[1].split('"')[0])
        if nav:
            png(s, out / f"{nome}.png", h, t, nav)
        print(f"{nome}: {len(s) // 1024} KB, {h}px")


if __name__ == "__main__":
    main()
