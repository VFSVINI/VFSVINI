"""Une os dois atos em assets/duelo.svg, um unico quadro com ciclo de 120 s.

Ato A (24 s): quatro duelos simultaneos com a guerra no ceu. Ato B (60 s): Yoda contra o Imperador.
Linha do tempo: A de 0 a 24 s, B de 24 a 84 s, A de 84 a 120 s (entra na fase 12 s, sob fade de preto).
Como 120 e multiplo de 24 e de 60, as duas animacoes voltam a fase zero juntas a cada ciclo.
"""
import re

from gen_static import OUT
from texts import T

CICLO = 120.0
A_FIM, B_INI, B_FIM = 24.0, 24.0, 84.0


def interior(svg):
    ini = svg.index('<g clip-path="url(#cpD)">\n') + len('<g clip-path="url(#cpD)">\n')
    fim = svg.index('\n</g>\n<rect x="1" y="1"')
    return svg[ini:fim]


def com_inicio(corpo, t0):
    """Faz as animacoes do ato B comecarem em t0 (as que ja tem `begin` ficam como estao)."""
    def fix(m):
        tag = m.group(0)
        return tag if " begin=" in tag else tag.replace(' repeatCount="indefinite"', f' begin="{t0:g}s" repeatCount="indefinite"', 1)
    return re.sub(r"<animate(?:Transform)?\b[^>]*>", fix, corpo)


def alterna(vals, kts):
    return (f'<animate attributeName="opacity" values="{vals}" keyTimes="{kts}" calcMode="discrete" '
            f'dur="{CICLO:g}s" repeatCount="indefinite"/>')


def main():
    a = (OUT / "_duelo_parte.svg").read_text(encoding="utf-8")
    b = (OUT / "_senado_parte.svg").read_text(encoding="utf-8")
    defs = a[a.index("<defs>"):a.index("</defs>") + len("</defs>")]
    ka, kb, kc = (f"{t / CICLO:.5f}" for t in (A_FIM, B_FIM, 83.9))
    ato_a = f'<g>{alterna("1;0;1", f"0;{ka};{kb}")}\n{interior(a)}\n</g>'
    ato_b = f'<g opacity="0">{alterna("0;1;0", f"0;{ka};{kb}")}\n{com_inicio(interior(b), B_INI)}\n</g>'
    # preto de transicao na volta ao ato A (84 s): cobre o corte e some em 1,2 s
    pts = [(0, 0), (83.9, 0), (84.0, 1), (85.2, 0), (CICLO, 0)]
    fade = (f'<rect width="900" height="372" fill="#000" opacity="0"><animate attributeName="opacity" '
            f'values="{";".join(str(v) for _, v in pts)}" keyTimes="{";".join(f"{t / CICLO:.5f}" for t, _ in pts)}" '
            f'dur="{CICLO:g}s" repeatCount="indefinite"/></rect>')
    alt = T["alt_duel"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 372" width="900" height="372" role="img" aria-label="{alt}">
<title>{alt}</title>
{defs}
<g clip-path="url(#cpD)">
{ato_a}
{ato_b}
{fade}
</g>
<rect x="1" y="1" width="898" height="370" rx="14" fill="none" stroke="#FFE81F" stroke-opacity="0.45"/>
</svg>
"""
    ids = re.findall(r'\bid="([^"]+)"', svg)
    dup = {i for i in ids if ids.count(i) > 1}
    assert not dup, f"ids duplicados: {dup}"
    (OUT / "duelo.svg").write_text(svg, encoding="utf-8")
    for n in ("_duelo_parte.svg", "_senado_parte.svg"):
        (OUT / n).unlink()
    print("duelo.svg", (OUT / "duelo.svg").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
