"""Gera assets/arsenal.svg: painel holografico com as ferramentas da stack.

Icones: Simple Icons (CC0, https://simpleicons.org) embutidos como paths em scripts/icons/.
Uso: python scripts/gen_arsenal.py
"""
import math
import re
from pathlib import Path

from texts import T
from gen_static import GOTHIC, JEDI, OUT, outline

ICONS = Path(__file__).resolve().parent / "icons"

BLUE, YELLOW, RED = "#4BD5EE", "#FFE81F", "#FF5A5A"
# (titulo da faixa, cor, [(arquivo, nome exibido)])
BANDS = [
    (T["arsenal_bands"][0], BLUE, [[("java", "Java"), ("springboot", "Spring Boot")], [("csharp", "C#"), ("aspnet", "ASP.NET Core")],
                                  [("go", "Go"), ("gin", "Gin")], [("python", "Python"), ("fastapi", "FastAPI")]]),
    (T["arsenal_bands"][1], YELLOW, [("javascript", "JavaScript"), ("html5", "HTML5"), ("css3", "CSS3"), ("react", "React"),
                          ("angular", "Angular"), ("threedotjs", "Three.js"), ("apacheecharts", "ECharts"), ("leaflet", "Leaflet")]),
    (T["arsenal_bands"][2], RED, [("postgresql", "PostgreSQL"), ("timescale", "TimescaleDB"), ("redis", "Redis"),
                           ("rabbitmq", "RabbitMQ"), ("docker", "Docker"), ("githubactions", "GitHub Actions"),
                           ("prometheus", "Prometheus")]),
]

BRAND = {
    "gin": "#00ADD8",
    "java": "#F89820", "springboot": "#6DB33F", "go": "#00ADD8", "python": "#FFD43B",
    "javascript": "#F7DF1E", "html5": "#FF6A3D", "css3": "#3B9CFF", "threedotjs": "#E8EEF8",
    "apacheecharts": "#FF4D6D", "leaflet": "#5BD94A",
    "postgresql": "#6B9CFF", "timescale": "#FDB515", "redis": "#FF4B3E", "rabbitmq": "#FF7A1A",
    "docker": "#3AA8FF", "githubactions": "#4C9DFF", "prometheus": "#FF6A3D",
}

W = 900
ROW_H = 112
TOP = 20
H = TOP + ROW_H * len(BANDS) + 18
LABEL_W = 214
TITLE_W = LABEL_W - 8 - 28 - 16  # largura maxima do titulo da faixa: nao cruza a linha divisoria nem encosta nos icones
SLOT = 96
R = 33  # raio do hexagono


def icon_paths(slug):
    """Devolve (paths, lado do viewBox); descarta cores proprias para pintar tudo igual."""
    svg = (ICONS / f"{slug}.svg").read_text(encoding="utf-8")
    side = float(re.search(r'viewBox="0 0 ([\d.]+) ', svg).group(1))
    return "".join(f'<path d="{d}"/>' for d in re.findall(r'<path[^>]*? d="([^"]+)"', svg)), side


def hexagon(r):
    pts = [(r * math.cos(math.radians(60 * i - 90)), r * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def tile(cx, cy, slug, name, color, idx):
    color = BRAND.get(slug, color)
    dur = 4 + (idx % 5) * 0.6
    begin = -(idx * 0.45)
    return f"""<g transform="translate({cx} {cy})">
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>
<path d="{hexagon(R + 6)}" fill="{color}" opacity="0.10" filter="url(#soft)"><animate attributeName="opacity" values="0.06;0.2;0.06" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></path>
<path d="{hexagon(R)}" fill="url(#g-{slug})" stroke="{color}" stroke-width="1.8" stroke-opacity="0.95"/>
<path d="{hexagon(R - 6)}" fill="none" stroke="{color}" stroke-width="0.7" stroke-opacity="0.45"/>
<circle r="2.2" fill="{color}" filter="url(#soft)"><animateMotion dur="{dur + 3:.1f}s" begin="{begin}s" repeatCount="indefinite" path="{hexagon(R + 3)}"/></circle>
{icon_markup(slug, color)}
</g>
<path transform="translate(0 {R + 22})" fill="#AAB8E8" d="{outline(GOTHIC, name, 12.5, 1.2, max_w=SLOT - 8)}"/>
</g>"""


def build():
    rows = []
    n = 0
    for b, (title, color, items) in enumerate(BANDS):
        y0 = TOP + b * ROW_H
        cy = y0 + 46
        rows.append(f'<path transform="translate(28 {cy + 5})" fill="{color}" d="{outline(JEDI, title, 20, 2, max_w=TITLE_W)}"/>')
        # outline() centraliza em x=0: reposiciona alinhado a esquerda
        rows[-1] = rows[-1].replace(f'translate(28 {cy + 5})', f'translate({28 + _w(title) / 2} {cy + 5})')
        rows.append(f'<line x1="{LABEL_W - 8}" y1="{y0 + 8}" x2="{LABEL_W - 8}" y2="{y0 + ROW_H - 14}" stroke="{color}" stroke-opacity="0.35"/>')
        if b:
            rows.append(f'<line x1="24" y1="{y0 - 2}" x2="{W - 24}" y2="{y0 - 2}" stroke="#2a3a6b" stroke-opacity="0.6" stroke-dasharray="3 6"/>')
        avail = W - LABEL_W - 24 - 30  # folga na borda direita
        # itens soltos ou pares [linguagem, framework]: o par fica junto, ligado por uma linha
        flat = []
        for it in items:
            grupo = it if isinstance(it, list) else [it]
            for j, x in enumerate(grupo):
                flat.append((x, j > 0, j == 0 and len(grupo) > 1 or False))
        ngap = sum(1 for _, em_par, _ in flat if not em_par) - 1
        gap = 24
        slot = min(SLOT, (avail - gap * ngap) / len(flat))
        total = len(flat) * slot + gap * ngap
        x = LABEL_W + 24 + (avail - total) / 2 + slot / 2
        anterior = None
        for (slug, name), em_par, _ in flat:
            if anterior is not None:
                x += gap if not em_par else 0
            if em_par:
                # contorno suave que abraça a linguagem e o seu framework
                px0, px1 = anterior - R - 10, x + R + 10
                rows.append(f'<rect x="{px0:.1f}" y="{cy - R - 8}" width="{px1 - px0:.1f}" height="{2 * R + 36}" rx="16" fill="{color}" fill-opacity="0.045" stroke="{color}" stroke-opacity="0.32"/>')
            rows.append(tile(x, cy, slug, name, color, n))
            n += 1
            anterior = x
            x += slot
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{T["alt_arsenal"]}">
<title>{T["h_arsenal"]}</title>
<defs>
{gradients()}
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<linearGradient id="bgA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#05070f"/><stop offset="1" stop-color="#0d1530"/></linearGradient>
<linearGradient id="scanA" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="0.5" stop-color="{BLUE}" stop-opacity="0.12"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient>
<clipPath id="cpA"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#cpA)">
<rect width="{W}" height="{H}" fill="url(#bgA)"/>
<rect x="-160" width="160" height="{H}" fill="url(#scanA)"><animate attributeName="x" values="-160;{W}" dur="7s" repeatCount="indefinite"/></rect>
{"".join(rows)}
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="{YELLOW}" stroke-opacity="0.45"/>
</svg>
"""
    (OUT / "arsenal.svg").write_text(svg, encoding="utf-8")


def icon_markup(slug, color):
    """Logo oficial colorida (Devicon, MIT) quando existe; senao a marca oficial (Simple Icons) na cor da marca."""
    f = ICONS / "color" / f"{slug}.svg"
    if f.exists():
        raw = f.read_text(encoding="utf-8")
        inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", raw, flags=re.S)
        inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{slug}-{m.group(1)}"', inner)
        inner = re.sub(r'(?:xlink:)?href="#([^"]+)"', lambda m: f'href="#{slug}-{m.group(1)}"', inner)
        inner = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{slug}-{m.group(1)})", inner)
        return f'<g transform="translate(-19 -19) scale({38 / 128:.4f})">{inner}</g>'
    paths, side = icon_paths(slug)
    return f'<g transform="translate(-15 -15) scale({30 / side:.4f})" fill="{_clarear(color, 0.2)}">{paths}</g>'


def _clarear(c, f=0.45):
    """Mistura a cor da marca com branco para o icone se destacar no fundo tingido."""
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(v + (255 - v) * f) for v in (r, g, b))


def gradients():
    """Fundo de cada hexagono: brilho suave na cor da marca."""
    out = []
    for _, _, items in BANDS:
        for slug, _ in items:
            c = BRAND.get(slug, "#4BD5EE")
            out.append(f'<radialGradient id="g-{slug}" cx="0.5" cy="0.4" r="0.75"><stop offset="0" stop-color="{c}" stop-opacity="0.16"/><stop offset="1" stop-color="#0a1226" stop-opacity="1"/></radialGradient>')
    return "".join(out)


def _w(title):
    """Largura do titulo ja reduzida para caber na coluna dos rotulos (mesma conta do outline com max_w)."""
    from gen_static import text_width
    size = min(20, 20 * TITLE_W / text_width(JEDI, title, 20, 2))
    return text_width(JEDI, title, size, 2)


if __name__ == "__main__":
    build()
    print("arsenal.svg", (OUT / "arsenal.svg").stat().st_size // 1024, "KB")
