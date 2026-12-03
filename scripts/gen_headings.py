"""Gera os banners de titulo, a nota de XP e o rodape (todos em fonte Star Wars, contornos)."""
from xml.sax.saxutils import escape

from fontkit import GOTHIC, JEDI, text_path, text_width
from gen_static import OUT
from texts import T

W = 900
YELLOW, CYAN = "#FFE81F", "#4BD5EE"

HEADINGS = [(slug, T[f"h_{slug}"]) for slug in ("transmission", "duel", "film", "arsenal", "dossier", "snake")]

DEFS = f"""<defs>
<linearGradient id="hb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#05070f"/><stop offset="1" stop-color="#0d1530"/></linearGradient>
<linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<filter id="hg" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""


def heading(slug, title):
    h = 64
    size = 28
    max_w = W - 120
    txt = text_path(JEDI, title, size, 4, 54, 42, YELLOW, max_w=max_w, extra='filter="url(#hg)"')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
{DEFS}
<rect width="{W}" height="{h}" rx="12" fill="url(#hb)"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="12" fill="none" stroke="{YELLOW}" stroke-opacity="0.35"/>
<path d="M30 20l9 5.2v10.4L30 40.8l-9-5.2V25.2z" fill="none" stroke="{CYAN}" stroke-width="1.6"><animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/></path>
<circle cx="30" cy="30.4" r="2.6" fill="{CYAN}"/>
{txt}
<rect x="18" y="54" width="0" height="2.4" rx="1.2" fill="url(#hl)"><animate attributeName="width" from="0" to="{W - 36}" dur="1.4s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/></rect>
<circle cx="{W - 26}" cy="30" r="3" fill="#ff5a5a"><animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>
</svg>
"""
    (OUT / f"h-{slug}.svg").write_text(svg, encoding="utf-8")


def footer():
    h = 96
    title = text_path(JEDI, T["footer_title"], 26, 5, W / 2, 60, YELLOW, "middle", max_w=W - 80, extra='filter="url(#hg)"')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{T["alt_footer"]}">
<rect width="{W}" height="{h}" rx="12" fill="url(#hb)"/>{DEFS}
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="12" fill="none" stroke="{YELLOW}" stroke-opacity="0.35"/>
{title}
</svg>
"""
    (OUT / "footer.svg").write_text(svg, encoding="utf-8")


def tagline():
    """Faixa de apresentacao logo abaixo da abertura: cargo e uma frase sobre quem sou e o que procuro."""
    max_w = W - 160
    lines, cur = [], ""
    for word in T["tagline_text"].split():
        trial = f"{cur} {word}".strip()
        if text_width(GOTHIC, trial, 16, 0.5) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    h = 70 + 24 * len(lines)
    body = "".join(text_path(GOTHIC, ln, 16, 0.5, W / 2, 80 + i * 24, "#CFD8FF", "middle") for i, ln in enumerate(lines))
    tw = text_width(JEDI, T["tagline_title"], 19, 4)
    x0 = (W - (30 + tw)) / 2          # icone + titulo centralizados como um bloco so
    title = text_path(JEDI, T["tagline_title"], 19, 4, x0 + 30, 44, YELLOW, extra='filter="url(#hg)"')
    icon = (f'<g transform="translate({x0 + 11:.1f} 0)"><path d="M0 26l8 4.6v9.2L0 44.4l-8-4.6v-9.2z" fill="none" stroke="{CYAN}" stroke-width="1.5"/>'
            f'<circle cx="0" cy="35.2" r="2.3" fill="{CYAN}"/></g>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{escape(T["alt_tagline"])}">
<rect width="{W}" height="{h}" rx="12" fill="url(#hb)"/>{DEFS}
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="12" fill="none" stroke="{YELLOW}" stroke-opacity="0.35"/>
{icon}
{title}
{body}
</svg>
"""
    (OUT / "tagline.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    for slug, title in HEADINGS:
        heading(slug, title)
    tagline()
    footer()
    print("ok:", ", ".join(f"h-{s}" for s, _ in HEADINGS), "footer")
