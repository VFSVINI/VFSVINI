"""Une os atos em assets/duelo.svg, um unico quadro com ciclo de 360 s.

Ato A (24 s): quatro duelos simultaneos com a guerra no ceu ao fundo. Atos de 60 s, um por duelo:
Yoda x Imperador (B), Obi-Wan x Vader (C), Mace Windu x Darth Maul (D) e Anakin x Tyranus (E).
Linha do tempo (s): A 0-24 | B 24-84 | C 84-144 | A 144-168 | D 168-228 | E 228-288 | A 288-360.
Cada ato comeca na fase zero da propria animacao e 360 e multiplo de 24 e de 60, entao tudo
volta alinhado a cada ciclo. Os atos fora de cena ficam com display:none para nao pesar na tela.
"""
import re

from gen_static import OUT
from texts import T

CICLO = 360.0
A_JANELAS = [(0, 24), (144, 168), (288, 360)]
ATOS = [("_senado_parte.svg", 24, 84), ("_obi_parte.svg", 84, 144), ("_mace_parte.svg", 168, 228),
        ("_anakin_parte.svg", 228, 288)]


def interior(svg):
    ini = svg.index('<g clip-path="url(#cpD)">\n') + len('<g clip-path="url(#cpD)">\n')
    fim = svg.index('\n</g>\n<rect x="1" y="1"')
    return svg[ini:fim]


def com_inicio(corpo, t0):
    """Faz as animacoes do ato comecarem em t0 (as que ja tem `begin` ficam como estao)."""
    def fix(m):
        tag = m.group(0)
        return tag if " begin=" in tag else tag.replace(' repeatCount="indefinite"', f' begin="{t0:g}s" repeatCount="indefinite"', 1)
    return re.sub(r"<animate(?:Transform)?\b[^>]*>", fix, corpo)


def visivel(janelas):
    """Liga e desliga o ato (display) nas janelas dadas, em tempo discreto."""
    pts = [(0.0, "none")]
    for a, b in janelas:
        pts.append((float(a), "inline"))
        pts.append((float(b), "none"))
    pts = sorted(pts, key=lambda p: p[0])
    dedup = {}
    for t, v in pts:
        dedup[t] = v           # em empate a ultima regra vence (ex.: janela comeca onde outra termina)
    pts = sorted(dedup.items())
    vals = ";".join(v for _, v in pts)
    kts = ";".join(f"{t / CICLO:.5f}" for t, _ in pts)
    ini = "none" if pts[0][1] == "none" else "inline"
    return ini, (f'<animate attributeName="display" values="{vals}" keyTimes="{kts}" calcMode="discrete" '
                 f'dur="{CICLO:g}s" repeatCount="indefinite"/>')


def main():
    a = (OUT / "_duelo_parte.svg").read_text(encoding="utf-8")
    defs = a[a.index("<defs>"):a.index("</defs>") + len("</defs>")]
    ini, anim = visivel(A_JANELAS)
    blocos = [f'<g display="{ini}">{anim}\n{interior(a)}\n</g>']
    for nome, t0, t1 in ATOS:
        corpo = (OUT / nome).read_text(encoding="utf-8")
        ini, anim = visivel([(t0, t1)])
        blocos.append(f'<g display="{ini}">{anim}\n{com_inicio(interior(corpo), t0)}\n</g>')
    alt = T["alt_duel"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 372" width="900" height="372" role="img" aria-label="{alt}">
<title>{alt}</title>
{defs}
<g clip-path="url(#cpD)">
{chr(10).join(blocos)}
</g>
<rect x="1" y="1" width="898" height="370" rx="14" fill="none" stroke="#FFE81F" stroke-opacity="0.45"/>
</svg>
"""
    ids = re.findall(r'\bid="([^"]+)"', svg)
    dup = {i for i in ids if ids.count(i) > 1}
    assert not dup, f"ids duplicados: {dup}"
    (OUT / "duelo.svg").write_text(svg, encoding="utf-8")
    for nome, _, _ in ATOS:
        (OUT / nome).unlink()
    (OUT / "_duelo_parte.svg").unlink()
    print("duelo.svg", (OUT / "duelo.svg").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
