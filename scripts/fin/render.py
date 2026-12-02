"""Renderiza os paineis em SVG e gera uma pagina de conferencia (instante da animacao configuravel)."""
import json
import subprocess
import sys
from pathlib import Path

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def pagina(svgs, destino, tempo=None):
    """HTML com os SVGs inline em coluna de 900px; `tempo` congela a animacao nesse instante."""
    corpo = "".join(s.replace('id="', f'id="p{i}_').replace("url(#", f"url(#p{i}_").replace('href="#', f'href="#p{i}_').replace('xlink:href="#', f'xlink:href="#p{i}_')
                    for i, s in enumerate(svgs))
    js = f'<script>document.querySelectorAll("svg").forEach(s=>{{s.pauseAnimations();s.setCurrentTime({tempo})}})</script>' if tempo is not None else ""
    html = ('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#05070A;display:flex;justify-content:center">'
            '<div style="width:900px;padding:18px 0;display:flex;flex-direction:column;gap:16px">' + corpo + "</div>" + js)
    Path(destino).write_text(html, encoding="utf-8")


def foto(html, png, altura, largura=940):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={largura},{altura}",
                    f"--screenshot={Path(png).resolve()}", Path(html).resolve().as_uri()], capture_output=True, timeout=120)
