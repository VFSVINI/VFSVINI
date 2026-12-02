"""Paineis 01 (cotacoes), 02 (perfil) e 03 (arquitetura viva)."""
import math

from .common import (AMBER, AMBER2, DOWN, DOWN2, FLOW, LABEL, LINE, NEUTRAL, NEUTRAL2, SUPPORT, TEXT, TEXT2, UP, UP2, W,
                     T, frame, header, num, pct, reset_defs, spark, tri, width, wrap)

LANG_COLOR = {"Java": AMBER, "TypeScript": FLOW, "JavaScript": "#F1E05A", "Python": SUPPORT, "Go": "#00ADD8", "SQL": UP,
              "HTML": "#E34C26", "CSS": "#7E57C2", "Shell": NEUTRAL2}


def variacao(vals, n=13):
    """% de variacao entre as ultimas n semanas e as n anteriores; None se nao houver base."""
    a, b = sum(vals[-n:]), sum(vals[-2 * n:-n])
    if b == 0:
        return (None, a)
    return ((a - b) / b * 100, a)


def commits_por_linguagem(d, n=13):
    """Aproximacao: commits recentes de cada repositorio atribuidos a sua linguagem principal."""
    out = {}
    for r in d["repos"] + d["pins"]:
        pl = (r.get("primaryLanguage") or {}).get("name")
        if not pl:
            continue
        p = d["part"].get(r["name"], [0] * 52)
        o = out.setdefault(pl, [0] * 52)
        for i in range(52):
            o[i] += p[i]
    return out


def itens_cotacao(d):
    repos, vistos = [], set()
    for r in sorted(d["repos"] + d["pins"], key=lambda r: -sum(d["part"].get(r["name"], [0]))):
        if r["name"] in vistos:
            continue
        vistos.add(r["name"])
        repos.append((r["name"].upper(), d["part"].get(r["name"], [0] * 52)))
    langs = sorted(commits_por_linguagem(d).items(), key=lambda kv: -sum(kv[1]))
    return repos, [(k.upper(), v) for k, v in langs]


def p01(d):
    reset_defs()
    H = 100
    repos, langs = itens_cotacao(d)
    body = f'<rect x="0" y="0" width="132" height="{H}" fill="url(#lft)"/><line x1="132" y1="12" x2="132" y2="88" stroke="{AMBER}" stroke-opacity="0.55"/>'
    body += f'<circle cx="26" cy="32" r="4.5" fill="{UP}" filter="url(#glow)"><animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
    body += T("m7", "AO VIVO", 10, 38, 36, UP, "start", 2.6)
    body += T("m7", "MERCADO", 11, 22, 63, AMBER, "start", 2.8) + T("m4", "repos · ling.", 9.5, 22, 80, LABEL, "start", 0.6)
    col_w = 250

    def faixa(items, y, direcao, dur, base):
        if not items:
            return ""
        its = list(items)
        while len(its) < 4:
            its += items
        its = its[: max(len(its), 4)]
        tot = col_w * len(its)
        g = ""
        for i, (nome, vals) in enumerate(its):
            x = 148 + i * col_w
            v = vals[-26:]
            pc, ult = variacao(vals)
            up = pc is None or pc >= 0
            cor, cor2 = (UP, UP2) if up else (DOWN, DOWN2)
            g += T("i7", nome, 12.5, x, y + 4, TEXT)
            g += spark(v, x + 112, y - 8, 56, 16, cor, 1.5)
            fill = "rgba(61,220,132,0.12)" if up else "rgba(255,107,107,0.12)"
            g += f'<rect x="{x + 176}" y="{y - 11}" width="58" height="22" rx="11" fill="{fill}" stroke="{cor}" stroke-opacity="0.5"/>'
            g += tri(x + 189, y - 0.5, 3.6, cor, up)
            g += T("m6", pct(pc) if pc is not None else ("novo" if ult else "0,0%"), 11, x + 197, y + 4, cor2, "start", 0.2)
        mov = f'<animateTransform attributeName="transform" type="translate" from="{0 if direcao < 0 else -tot} 0" to="{-tot if direcao < 0 else 0} 0" dur="{dur}s" repeatCount="indefinite"/>'
        dup = f'<g transform="translate({tot} 0)">{g}</g>'
        return f'<g>{mov}{g}{dup}</g>'

    body += f'<g clip-path="url(#strip)">{faixa(repos, 30, -1, 38, 0)}{faixa(langs, 72, 1, 46, 0)}</g>'
    body += f'<line x1="144" y1="50" x2="{W - 24}" y2="50" stroke="{LINE}"/>'
    body += f'<rect x="132" y="0" width="40" height="{H}" fill="url(#fadeL)"/><rect x="{W - 50}" y="0" width="50" height="{H}" fill="url(#fadeR)"/>'
    defs = (f'<clipPath id="strip"><rect x="140" y="0" width="{W - 150}" height="{H}"/></clipPath>'
            '<linearGradient id="lft" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2A1B08" stop-opacity="0.9"/><stop offset="1" stop-color="#0D1117" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fadeL"><stop offset="0" stop-color="#0A0D12"/><stop offset="1" stop-color="#0A0D12" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fadeR"><stop offset="0" stop-color="#0A0D12" stop-opacity="0"/><stop offset="1" stop-color="#0A0D12"/></linearGradient>')
    alt = "Cotações: repositórios e linguagens com a variação de commits nas últimas 13 semanas"
    return frame(H, body, alt, defs, aurora=False)


def p02(d):
    reset_defs()
    H = 400
    sem = [sum(c for _, c in d["dias"][i:i + 7]) for i in range(0, len(d["dias"]) - 6, 7)][-52:]
    body = header("PRF", "Perfil", "recife · pe · brasil")
    # particulas subindo
    for i in range(14):
        x = 40 + (i * 37) % 420
        dur = 9 + (i % 5) * 2
        body += (f'<circle cx="{x}" cy="380" r="{1 + (i % 3) * 0.5}" fill="{AMBER2}" opacity="0"><animate attributeName="cy" from="390" to="60" dur="{dur}s" begin="{-i * 1.3:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;0.55;0" dur="{dur}s" begin="{-i * 1.3:.1f}s" repeatCount="indefinite"/></circle>')
    body += T("m7", "DESENVOLVEDOR BACKEND · FULL STACK", 11, 40, 96, AMBER, "start", 3.2)
    nome = d["nome"]
    body += T("i8", nome, 52, 40, 162, "url(#nome)", "start", -1.2, extra='filter="url(#nglow)"')
    x = 40
    for i, t in enumerate(["Backend", "Full Stack", "FinTech", "Clean Architecture"]):
        w_ = width("m5", t, 11.5, 0.2) + 26
        hl = i == 3
        body += f'<rect x="{x}" y="184" width="{w_:.1f}" height="28" rx="14" fill="{"rgba(255,160,40,0.08)" if hl else "rgba(255,255,255,0.04)"}" stroke="{AMBER if hl else "#3A424D"}" stroke-opacity="{0.9 if hl else 0.8}"/>'
        body += T("m5", t, 11.5, x + w_ / 2, 202, AMBER2 if hl else TEXT2, "middle", 0.2)
        if hl:
            body += f'<circle r="2.4" fill="{AMBER}" filter="url(#glow)"><animateMotion dur="5s" repeatCount="indefinite" path="M{x + 14},184 H{x + w_ - 14} A14 14 0 0 1 {x + w_ - 14},212 H{x + 14} A14 14 0 0 1 {x + 14},184Z"/></circle>'
        x += w_ + 7
    body += T("i4", "Estudante de Sistemas de Informação no CIn-UFPE.", 16.5, 40, 252, TEXT)
    for i, ln in enumerate(wrap("i4", "Desenho APIs para o mercado financeiro com Clean Architecture, testes automatizados e atenção à consistência dos dados.", 16.5, 450, 0, 3)):
        body += T("i4", ln, 16.5, 40, 275 + i * 21, TEXT2)
    # botoes
    body += (f'<rect x="40" y="316" width="164" height="44" rx="12" fill="url(#btnA)"/>'
             f'<rect x="40" y="316" width="164" height="44" rx="12" fill="none" stroke="{AMBER2}"><animate attributeName="stroke-opacity" values="0.2;1;0.2" dur="2.4s" repeatCount="indefinite"/></rect>'
             '<rect x="56" y="327" width="22" height="22" rx="5" fill="#1A1204"/>' + T("i8", "in", 14, 67, 344, AMBER, "middle") + T("i7", "LinkedIn", 17, 88, 344, "#1A1204")
             + f'<path d="M178 346 L188 336 M181 336 H188 V343" fill="none" stroke="#1A1204" stroke-width="2" stroke-linecap="round"/>')
    body += (f'<rect x="216" y="316" width="150" height="44" rx="12" fill="rgba(255,255,255,0.03)" stroke="#3A424D"/>'
             f'<path transform="translate(230 326) scale(1.5)" fill="{TEXT}" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>'
             + T("i7", "GitHub", 17, 262, 344, TEXT) + f'<path d="M342 346 L352 336 M345 336 H352 V343" fill="none" stroke="{AMBER}" stroke-width="2" stroke-linecap="round"/>')
    # cartao de trajetoria
    cx0, cy0, cw, ch = 526, 64, 350, 312
    body += f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="16" fill="url(#glass)" stroke="#262E38"/>'
    body += f'<path d="M{cx0 - 2} {cy0 + 22} v-10 a16 16 0 0 1 16 -16 h30" fill="none" stroke="{AMBER}" stroke-width="2" stroke-linecap="round"/>'
    body += f'<path d="M{cx0 + cw + 2} {cy0 + ch - 22} v10 a16 16 0 0 1 -16 16 h-30" fill="none" stroke="{AMBER}" stroke-width="2" stroke-linecap="round"/>'
    body += f'<circle cx="{cx0 + 20}" cy="{cy0 + 26}" r="4" fill="{UP}" filter="url(#glow)"/>' + T("m7", "TRAJETÓRIA", 11, cx0 + 34, cy0 + 30, TEXT, "start", 2.6) + T("m4", "52 semanas", 10.5, cx0 + cw - 20, cy0 + 30, LABEL, "end", 0.3)
    px0, px1, py0, py1 = cx0 + 20, cx0 + cw - 20, cy0 + 60, cy0 + 150
    for k in range(3):
        y = py0 + k * (py1 - py0) / 2
        body += f'<line x1="{px0}" y1="{y:.1f}" x2="{px1}" y2="{y:.1f}" stroke="{LINE}"/>'
    # media movel de 4 semanas desenhada
    ma = [sum(sem[max(0, i - 3):i + 1]) / len(sem[max(0, i - 3):i + 1]) for i in range(len(sem))]
    body += spark(ma, px0, py0 + 4, px1 - px0, py1 - py0 - 8, AMBER, 2, fill_id="trajf", draw=2.6)
    n = len(ma)
    hi, lo = max(ma), min(ma)
    ey = py1 - 4 - (ma[-1] - lo) / ((hi - lo) or 1) * (py1 - py0 - 8)
    body += f'<circle cx="{px1}" cy="{ey:.1f}" r="3.2" fill="{AMBER2}"><animate attributeName="r" values="3;5;3" dur="1.8s" repeatCount="indefinite"/></circle>'
    # em foco agora: distribuicao de commits recentes por linguagem
    body += T("m6", "EM FOCO AGORA", 10, cx0 + 20, cy0 + 188, LABEL, "start", 2.6)
    por = {k: sum(v[-13:]) for k, v in commits_por_linguagem(d).items()}
    tot = sum(por.values()) or 1
    rows = sorted(por.items(), key=lambda kv: -kv[1])[:5]
    mx = (rows[0][1] / tot) if rows else 1
    for i, (nm, v) in enumerate(rows):
        y = cy0 + 214 + i * 20
        body += T("i4", nm, 13.5, cx0 + 20, y, TEXT)
        wb = 160 * (v / tot) / (mx or 1)
        body += f'<rect x="{cx0 + 150}" y="{y - 9}" width="180" height="7" rx="3.5" fill="#1B222B"/>'
        body += (f'<rect x="{cx0 + 150}" y="{y - 9}" width="{max(6, wb):.1f}" height="7" rx="3.5" fill="url(#prog)">'
                 f'<animate attributeName="width" values="0;{max(6, wb):.1f}" dur="1.4s" begin="{0.3 + i * 0.15:.2f}s" fill="freeze"/></rect>')
    body += T("m4", "commits recentes por linguagem principal · 13 semanas", 9, cx0 + 20, cy0 + ch - 14, NEUTRAL2, "start", 0.2)
    defs = ('<linearGradient id="nome" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.45" stop-color="#FFF1DA"/><stop offset="1" stop-color="#FFA028"/></linearGradient>'
            '<filter id="nglow" x="-10%" y="-30%" width="120%" height="170%"><feGaussianBlur stdDeviation="9" result="b"/><feColorMatrix in="b" values="1 0 0 0 0.6  0 0.6 0 0 0.25  0 0 0 0 0  0 0 0 0.55 0"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<linearGradient id="btnA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFB85C"/><stop offset="1" stop-color="#FFA028"/></linearGradient>'
            '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171C23"/><stop offset="1" stop-color="#0D1116"/></linearGradient>'
            f'<linearGradient id="trajf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0.28"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="prog" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8A6A2E"/><stop offset="1" stop-color="{FLOW}"/></linearGradient>')
    return frame(H, body, f"{d['nome']}: desenvolvedor backend e full stack, estudante de Sistemas de Informação no CIn-UFPE", defs)


def _sat(cx, cy, r, ang0, dur, label, hl=False, rev=False):
    """Satelite em orbita (rotulo sempre em pe)."""
    a = math.radians(ang0)
    px, py = cx + r * math.cos(a), cy + r * math.sin(a)
    w_ = width("m5", label, 10.5, 0.4) + 22
    sgn = -1 if rev else 1
    pill = (f'<rect x="{-w_ / 2:.1f}" y="-13" width="{w_:.1f}" height="26" rx="13" fill="#0B0F15" stroke="{AMBER if hl else "#4A5563"}" stroke-width="1.2"/>'
            + T("m5", label, 10.5, 0, 4, AMBER2 if hl else TEXT, "middle", 0.4))
    return (f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{sgn * 360} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<g transform="translate({px:.1f} {py:.1f})"><g><animateTransform attributeName="transform" type="rotate" from="0" to="{-sgn * 360}" dur="{dur}s" repeatCount="indefinite"/>{pill}</g></g></g>')


def _arch(a, d, t0=0):
    cx, cy = 270, 322
    R = {"web": 226, "infra": 172, "app": 118, "dom": 66}
    o = ""
    o += f'<circle cx="{cx}" cy="{cy}" r="{R["web"]}" fill="#090C11" stroke="#2A323C" stroke-width="1.4"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="{R["infra"]}" fill="#0C1117" stroke="#2F3945" stroke-width="1.4"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="{R["app"]}" fill="#10161E" stroke="{AMBER}" stroke-opacity="0.45" stroke-width="1.4"/>'
    for r_ in (R["web"] - 28, R["infra"] - 28, R["app"] - 26):
        o += f'<circle cx="{cx}" cy="{cy}" r="{r_}" fill="none" stroke="#fff" stroke-opacity="0.05" stroke-dasharray="2 6"/>'
    o += T("m7", "WEB", 11, cx, cy - R["web"] + 20, LABEL, "middle", 5)
    o += T("m7", "INFRAESTRUTURA", 11, cx, cy - R["infra"] + 22, LABEL, "middle", 5)
    o += T("m7", "APLICAÇÃO", 11.5, cx, cy - R["app"] + 22, AMBER, "middle", 5)
    # nucleo
    o += f'<circle cx="{cx}" cy="{cy}" r="{R["dom"]}" fill="url(#core)" stroke="{AMBER}" stroke-width="2.4"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="{R["dom"] - 10}" fill="none" stroke="{AMBER2}" stroke-opacity="0.5" stroke-dasharray="5 6"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="40s" repeatCount="indefinite"/></circle>'
    for k in range(2):
        o += (f'<circle cx="{cx}" cy="{cy}" r="{R["dom"]}" fill="none" stroke="{AMBER}"><animate attributeName="r" values="{R["dom"]};{R["app"]}" dur="4s" begin="{k * 2}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0.7;0" dur="4s" begin="{k * 2}s" repeatCount="indefinite"/></circle>')
    o += T("m7", "DOMÍNIO", 13, cx, cy - 2, TEXT, "middle", 3) + T("i4", "entidades · VOs · regras", 9.5, cx, cy + 16, AMBER2, "middle")
    # satelites: pacotes reais
    m = a["modulos"]
    apps = [x for x in m.get("application", []) if x != "port"][:3]
    infr = m.get("infrastructure", [])[:5]
    webs = ["web", "config"] if "web" in m else ["web"]
    for i, nm in enumerate(apps):
        o += _sat(cx, cy, R["app"] - 2, 200 + i * 120, 48 + i * 7, nm, hl=True)
    for i, nm in enumerate(infr):
        o += _sat(cx, cy, R["infra"] - 2, 20 + i * (360 / max(1, len(infr))), 70 + i * 6, nm, rev=True)
    for i, nm in enumerate(webs):
        o += _sat(cx, cy, R["web"] - 2, 250 + i * 150, 95 + i * 8, nm)
    # cometas que cruzam os aneis ate o dominio
    for i, ang in enumerate((200, 330, 95)):
        a_ = math.radians(ang)
        x0, y0 = cx + (R["web"] + 12) * math.cos(a_), cy + (R["web"] + 12) * math.sin(a_)
        x1, y1 = cx + (R["dom"] + 2) * math.cos(a_), cy + (R["dom"] + 2) * math.sin(a_)
        o += f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="{FLOW}" stroke-opacity="0.18" stroke-dasharray="3 7"/>'
        o += (f'<circle r="3.6" fill="{FLOW}" filter="url(#glow)" opacity="0"><animateMotion dur="4.4s" begin="{i * 1.45:.2f}s" repeatCount="indefinite" path="M{x0:.0f},{y0:.0f} L{x1:.0f},{y1:.0f}"/>'
              f'<animate attributeName="opacity" values="0;1;1;0" dur="4.4s" begin="{i * 1.45:.2f}s" repeatCount="indefinite"/></circle>')
    o += T("m7", "REQUISIÇÃO", 10, 36, cy - 6, FLOW, "start", 2.6)
    o += T("m4", "web > aplicação > domínio · dependências sempre para dentro", 11, 72, 562, FLOW, "start", 0.4)
    # painel archTest
    px, py, pw, ph = 540, 64, 336, 492
    o += f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16" fill="url(#glass)" stroke="#262E38"/>'
    o += T("m7", "archTest", 14, px + 20, py + 34, TEXT, "start", 1.0)
    pil = width("m5", "JUnit 5 · ArchUnit", 10.5, 0.3) + 24
    o += f'<rect x="{px + 108}" y="{py + 18}" width="{pil:.1f}" height="24" rx="12" fill="rgba(255,160,40,0.08)" stroke="{AMBER}" stroke-opacity="0.7"/>' + T("m5", "JUnit 5 · ArchUnit", 10.5, px + 108 + pil / 2, py + 34, AMBER2, "middle", 0.3)
    regras = a["regras"]
    o += T("m4", f"{len(regras)} regras", 10.5, px + pw - 20, py + 34, LABEL, "end", 0.3)
    o += f'<rect x="{px + 20}" y="{py + 54}" width="{pw - 40}" height="5" rx="2.5" fill="#1B222B"/>'
    o += f'<rect x="{px + 20}" y="{py + 54}" width="{pw - 40}" height="5" rx="2.5" fill="url(#prog)"><animate attributeName="width" values="0;{pw - 40}" dur="3.4s" begin="0.6s" fill="freeze"/></rect>'
    for i, (nome, txt) in enumerate(regras[:6]):
        y = py + 74 + i * 58
        beg = 0.6 + i * 0.55
        o += f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{beg:.2f}s" dur="0.35s" fill="freeze"/>'
        o += f'<rect x="{px + 20}" y="{y}" width="{pw - 40}" height="48" rx="10" fill="rgba(255,255,255,0.025)" stroke="#232B35"/>'
        o += f'<circle cx="{px + 42}" cy="{y + 24}" r="10" fill="none" stroke="{UP}" stroke-width="1.6"/><path d="M{px + 37.5} {y + 24} l3.4 3.6 l6.2 -7" fill="none" stroke="{UP}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        o += T("i5", txt, 12.5, px + 62, y + 29, TEXT, "start", 0, max_w=pw - 150)
        o += T("m7", "PASS", 10, px + pw - 32, y + 28, UP, "end", 1.4) + "</g>"
    if a.get("ci") == "success":
        yb = py + ph - 34
        o += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="4.2s" dur="0.5s" fill="freeze"/>'
              f'<rect x="{px + 20}" y="{yb - 18}" width="{pw - 40}" height="28" rx="8" fill="rgba(61,220,132,0.1)" stroke="{UP}" stroke-opacity="0.5"/>' + T("m7", "BUILD SUCCESSFUL", 11.5, px + pw / 2, yb + 1, UP2, "middle", 2.4) + "</g>")
    return o


def p03(d):
    reset_defs()
    H = 580
    arqs = d["arquiteturas"]
    body = header("ARQ", "Arquitetura viva", f"projeto principal · {arqs[0]['repo']}")
    if len(arqs) == 1:
        body += _arch(arqs[0], d)
    else:
        n = len(arqs)
        ciclo = 14 * n
        for i, a in enumerate(arqs):
            vis = "".join(f'<animate attributeName="opacity" values="{";".join("1" if j == i else "0" for j in range(n))}" calcMode="discrete" dur="{ciclo}s" repeatCount="indefinite"/>' for _ in [0])
            body += f'<g opacity="{1 if i == 0 else 0}">{vis}{_arch(a, d)}</g>'
    defs = ('<radialGradient id="core" cx="0.5" cy="0.45" r="0.6"><stop offset="0" stop-color="#C97A12"/><stop offset="0.6" stop-color="#6B3F0A"/><stop offset="1" stop-color="#2A1A06"/></radialGradient>'
            '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171C23"/><stop offset="1" stop-color="#0D1116"/></linearGradient>'
            f'<linearGradient id="prog" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8A6A2E"/><stop offset="1" stop-color="{FLOW}"/></linearGradient>')
    alt = f"Arquitetura em camadas de {arqs[0]['repo']}: domínio no centro, aplicação, infraestrutura e web; regras do ArchUnit verificadas a cada build"
    return frame(H, body, alt, defs)
