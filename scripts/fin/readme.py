"""Gera o README.md: os paineis vem da branch `output` (regenerados todo dia pelo workflow).

Uso (de scripts/): python -m fin.readme <dist com os SVG>   (le os titulos para o texto alternativo)
"""
import re
import sys
from html import escape
from pathlib import Path

from .build import PAINEIS

RAW = "https://raw.githubusercontent.com/VFSVINI/VFSVINI/output"
LINKEDIN = "https://www.linkedin.com/in/vfsvini/"
PERFIL = "https://github.com/VFSVINI"


def alt(dist, nome):
    t = re.search(r"<title>(.*?)</title>", (Path(dist) / f"{nome}.svg").read_text(encoding="utf-8"), re.S)
    return t.group(1) if t else nome


def img(dist, nome, link=None):
    a = escape(alt(dist, nome), quote=True)
    pic = (f'<picture>\n  <source media="(prefers-reduced-motion: reduce)" srcset="{RAW}/{nome}.png"/>\n'
           f'  <img src="{RAW}/{nome}.svg" alt="{a}" width="100%"/>\n</picture>')
    return f'<a href="{link}">{pic}</a>' if link else pic


def main():
    dist = sys.argv[1] if len(sys.argv) > 1 else "dist"
    pins = sys.argv[2:] if len(sys.argv) > 2 else []
    partes = []
    for nome, _, _ in PAINEIS:
        link = {"02-perfil": LINKEDIN, "10-rodape": PERFIL}.get(nome)
        partes.append(img(dist, nome, link))
        if nome == "08-projetos" and pins:
            partes.append("<sub>" + " · ".join(f'<a href="https://github.com/VFSVINI/{p}">{p}</a>' for p in pins) + "</sub>")
    corpo = "\n\n".join(partes)
    texto = f'<div align="center">\n\n{corpo}\n\n</div>\n'
    Path(__file__).resolve().parents[2].joinpath("README.md").write_text(texto, encoding="utf-8")
    print("README.md gerado")


if __name__ == "__main__":
    main()
