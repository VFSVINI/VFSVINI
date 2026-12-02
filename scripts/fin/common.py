"""Base visual do painel 'Terminal financeiro': paleta, texto em contornos e moldura dos cartoes.

O GitHub nao carrega fontes dentro de SVG, entao todo texto vira contorno vetorial (um <use> por glifo).
"""
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[2] / "fonts"
W = 900

# paleta (especificacao do design)
BG, BG2 = "#07090C", "#0D1117"
GLASS1, GLASS2 = "#171C23", "#0D1116"
TEXT, TEXT2, LABEL = "#E6E9ED", "#AEB6C0", "#8A94A0"
AMBER, AMBER2 = "#FFA028", "#FFB85C"
FLOW = "#3CD6E6"
UP, UP2 = "#3DDC84", "#9CF7C4"
DOWN, DOWN2 = "#FF6B6B", "#FF5C5C"
SUPPORT = "#8AA4FF"
NEUTRAL, NEUTRAL2 = "#566170", "#7E8A99"
LINE = "#1B222B"

FILES = {"m4": "PlexMono-400.woff2", "m5": "PlexMono-500.woff2", "m6": "PlexMono-600.woff2", "m7": "PlexMono-700.woff2",
         "i4": "Inter-400.woff2", "i5": "Inter-500.woff2", "i6": "Inter-600.woff2", "i7": "Inter-700.woff2", "i8": "Inter-800.woff2"}
_LOADED = {}
_DEFS = {}
FALLBACK = {"“": '"', "”": '"', "’": "'", "–": "-", "—": "-", "×": "x"}


def _font(k):
    if k not in _LOADED:
        f = TTFont(FONTS / FILES[k])
        _LOADED[k] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, f["hmtx"])
    return _LOADED[k]


def _g(cm, c):
    g = cm.get(ord(c)) or cm.get(ord(FALLBACK.get(c, "?")))
    if g is None:
        raise SystemExit(f"glifo ausente: {c!r}")
    return g


def width(k, text, size, sp=0.0):
    gs, cm, upm, hm = _font(k)
    return sum(hm[_g(cm, c)][0] * size / upm + sp for c in text) - sp


def reset_defs():
    _DEFS.clear()


def defs_glyphs():
    return "".join(f'<path id="{i}" d="{d}"/>' for i, d in _DEFS.items())


def T(k, text, size, x, y, fill, anchor="start", sp=0.0, max_w=None, extra=""):
    """Texto em contornos. anchor: start|middle|end. Devolve <g> pronto (glifos em unidades da fonte)."""
    gs, cm, upm, hm = _font(k)
    if max_w:
        size = min(size, size * max_w / max(1, width(k, text, size, sp)))
    w = width(k, text, size, sp)
    x0 = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
    sc = size / upm
    parts, cx = [], 0.0  # cx em unidades da fonte
    for c in text:
        g = _g(cm, c)
        gid = f"{k}_{re.sub(r'[^A-Za-z0-9]', '', g)}_{ord(c)}"
        if gid not in _DEFS:
            pen = SVGPathPen(gs, ntos=lambda v: f"{v:.0f}")
            gs[g].draw(pen)
            _DEFS[gid] = pen.getCommands()
        if _DEFS[gid]:
            parts.append(f'<use href="#{gid}" x="{cx:.0f}"/>')
        cx += hm[g][0] + sp / sc
    return f'<g transform="translate({x0:.1f} {y:.1f}) scale({sc:.5f} {-sc:.5f})" fill="{fill}" {extra}>' + "".join(parts) + "</g>"


def num(n):
    return f"{n:,}".replace(",", ".")


def pct(v, dec=1):
    return f"{abs(v):.{dec}f}".replace(".", ",") + "%"


def tri(x, y, s, color, up=True):
    pts = f"{x:.1f} {y - s:.1f} {x + s:.1f} {y + s * 0.8:.1f} {x - s:.1f} {y + s * 0.8:.1f}" if up else \
        f"{x:.1f} {y + s:.1f} {x + s:.1f} {y - s * 0.8:.1f} {x - s:.1f} {y - s * 0.8:.1f}"
    return f'<polygon points="{pts}" fill="{color}"/>'


def wrap(k, text, size, max_w, sp=0.0, max_lines=3):
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if width(k, t, size, sp) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,;") + "..."
    return lines


def spark(vals, x, y, w, h, color, sw=1.5, fill_id=None, dot=False, draw=0.0, begin=0.2):
    """Minigrafico. fill_id aponta para um gradiente; draw>0 anima o tracado."""
    n = len(vals)
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1
    pts = [(x + i * w / max(1, n - 1), y + h - (v - lo) / rng * h if hi != lo else y + h) for i, v in enumerate(vals)]
    if hi == lo:
        fill_id = None
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    out = ""
    if fill_id:
        out += f'<path d="{d} L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f}Z" fill="url(#{fill_id})"/>'
    if draw:
        out += (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
                f'<animate attributeName="stroke-dashoffset" from="1" to="0" dur="{draw}s" begin="{begin}s" fill="freeze"/></path>')
    else:
        out += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    if dot:
        out += f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.6" fill="{color}"/>'
    return out


def frame(h, body, title, extra_defs="", aurora=True, desc=""):
    """Moldura do cartao: vidro, grade quase invisivel, aurora lenta, filete de luz e borda em degrade."""
    gl = defs_glyphs()
    au = ""
    if aurora:
        au = (f'<g><ellipse cx="760" cy="{h * 0.35:.0f}" rx="320" ry="{h * 0.5:.0f}" fill="url(#au1)"><animateTransform attributeName="transform" type="translate" values="0 0;-60 18;0 0" dur="24s" repeatCount="indefinite"/></ellipse>'
              f'<ellipse cx="120" cy="{h * 0.85:.0f}" rx="260" ry="{h * 0.4:.0f}" fill="url(#au2)"><animateTransform attributeName="transform" type="translate" values="0 0;50 -14;0 0" dur="30s" repeatCount="indefinite"/></ellipse></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{title}">
<title>{title}</title>{f'<desc>{desc}</desc>' if desc else ''}
<defs>{gl}
<linearGradient id="bgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<linearGradient id="bdr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0.45"/><stop offset="0.35" stop-color="#2A323C"/><stop offset="1" stop-color="{FLOW}" stop-opacity="0.25"/></linearGradient>
<linearGradient id="topl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AMBER}" stop-opacity="0"/><stop offset="0.5" stop-color="{AMBER}" stop-opacity="0.9"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>
<radialGradient id="au1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0.16"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<radialGradient id="au2"><stop offset="0" stop-color="{FLOW}" stop-opacity="0.10"/><stop offset="1" stop-color="{FLOW}" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#fff" stroke-opacity="0.03"/></pattern>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="card"><rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14"/></clipPath>
{extra_defs}</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{h}" fill="url(#bgg)"/><rect width="{W}" height="{h}" fill="url(#grid)"/>{au}
{body}
<rect x="40" y="0" width="{W - 80}" height="1.6" fill="url(#topl)"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14" fill="none" stroke="url(#bdr)"/>
</svg>
"""


def header(code, title, right=""):
    """Cabecalho no estilo Bloomberg: tecla de funcao ambar + titulo em Inter 600."""
    cw = width("m7", code, 11, 1.2) + 20
    out = f'<rect x="24" y="16" width="{cw:.1f}" height="20" rx="5" fill="{AMBER}"/>' + T("m7", code, 11, 24 + cw / 2, 30, "#1A1204", "middle", 1.2)
    out += T("i6", title, 15, 24 + cw + 12, 31, TEXT)
    if right:
        out += T("m4", right, 10.5, W - 24, 30, LABEL, "end", 0.4)
    out += f'<line x1="24" y1="44" x2="{W - 24}" y2="44" stroke="{LINE}"/>'
    return out
