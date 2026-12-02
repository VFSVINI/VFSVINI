"""Paineis 04 (atividade), 05 (mapa de calor), 06 (calendario com cobrinha) e 06b (contribuicoes em detalhe)."""
import math
from datetime import datetime, timedelta, timezone

from .common import (AMBER, AMBER2, DOWN, DOWN2, FLOW, LABEL, LINE, NEUTRAL, NEUTRAL2, TEXT, TEXT2, UP, UP2, W,
                     T, frame, header, num, pct, reset_defs, spark, tri, width, wrap)
from .p_a import LANG_COLOR, variacao

GLOWATTR = 'filter="url(#glow)"'
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def semanas(d):
    dias = d["dias"]
    n = (len(dias) // 7) * 7
    dias = dias[-n:]
    return [(dias[i][0], sum(c for _, c in dias[i:i + 7])) for i in range(0, n, 7)][-52:]


def p04(d):
    reset_defs()
    H = 440
    sem = semanas(d)
    vals = [v for _, v in sem]
    n = len(vals)
    ini, fim = sem[0][0], sem[-1][0]
    body = header("ATV", "Atividade", f"52 semanas · {MESES[int(ini[5:7]) - 1]}/{ini[2:4]} → {MESES[int(fim[5:7]) - 1]}/{fim[2:4]} · escala relativa".replace("→", "a"))
    L, R, y_top, y_base, v0, v1 = 64, 860, 88, 300, 316, 372
    step = (R - L) / (n - 1)
    mx = max(vals) or 1
    # escala raiz quadrada: dados esparsos continuam legiveis
    yv = lambda v: y_base - math.sqrt(v / mx) * (y_base - y_top)
    xs = [L + i * step for i in range(n)]
    for lab, y, solid in (("alta", y_top + 28, False), ("média", y_top + 106, False), ("baixa", y_base, True)):
        body += f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{"#2A323C" if solid else "#1B222B"}" stroke-dasharray="{"" if solid else "2 5"}"/>'
        body += T("m4", lab, 10.5, L - 12, y + 4, LABEL, "end")
    body += f'<line x1="{L}" y1="{v1}" x2="{R}" y2="{v1}" stroke="#2A323C"/>' + T("m4", "vol.", 10.5, L - 12, v1 - 22, LABEL, "end")
    pts = [(x, yv(v)) for x, v in zip(xs, vals)]
    # suavizacao leve (Catmull-Rom -> bezier)
    def curva(p):
        dd = f"M{p[0][0]:.1f},{p[0][1]:.1f}"
        for i in range(len(p) - 1):
            p0, p1, p2, p3 = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            yc = lambda y: min(y_base, max(y_top, y))
            dd += f" C{c1[0]:.1f},{yc(c1[1]):.1f} {c2[0]:.1f},{yc(c2[1]):.1f} {p2[0]:.1f},{p2[1]:.1f}"
        return dd
    linha = curva(pts)
    ma = [sum(vals[max(0, i - 7):i + 1]) / len(vals[max(0, i - 7):i + 1]) for i in range(n)]
    tend = curva([(x, yv(v)) for x, v in zip(xs, ma)])
    # volume de commits por semana
    cm = d["serie"]["commits"][-n:]
    cmx = max(cm) or 1
    barras = "".join(f'<rect x="{x - 3.2:.1f}" y="{v1 - (c / cmx) * 44:.1f}" width="6.4" height="{max(0.0, (c / cmx) * 44):.1f}" rx="1.5" fill="{AMBER}" opacity="0.55"/>' for x, c in zip(xs, cm) if c)
    body += (f'<g clip-path="url(#sweep)"><path d="{linha} L{R},{y_base} L{L},{y_base}Z" fill="url(#areaA)"/>{barras}'
             f'<path d="{tend}" fill="none" stroke="{FLOW}" stroke-width="1.6" stroke-dasharray="5 5" opacity="0.9"/>'
             f'<path d="{linha}" fill="none" stroke="{AMBER}" stroke-width="2.4" stroke-linejoin="round" filter="url(#glow)"/></g>')
    # marcos: criacao dos repositorios dentro da janela
    ref = datetime.fromisoformat(ini + "T00:00:00+00:00")
    marcos = []
    for r in sorted(d["repos"] + d["pins"], key=lambda r: -sum(d["part"].get(r["name"], [0]))):
        c = datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00"))
        i = int((c - ref).days // 7)
        if 1 <= i < n and r["name"] not in [m[2] for m in marcos] and all(abs(i - m[0]) > 3 for m in marcos):
            marcos.append((i, pts[i][1], r["name"]))
        if len(marcos) >= 4:
            break
    for k, (i, y, nome) in enumerate(marcos):
        x = xs[i]
        ty = y - 24 if k % 2 == 0 else y - 38
        body += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{2.2 + k * 0.3:.1f}s" dur="0.4s" fill="freeze"/>'
                 f'<line x1="{x:.1f}" y1="{y - 6:.1f}" x2="{x:.1f}" y2="{ty + 4:.1f}" stroke="{AMBER}" stroke-opacity="0.45"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#0B0F15" stroke="{AMBER}" stroke-width="2"/>'
                 + T("m5", nome, 10, min(x, R - width("m5", nome, 10, 0.2) / 2 - 4), ty, TEXT2, "middle", 0.2) + "</g>")
    # pico recente pulsa
    ip = max(range(n), key=lambda i: vals[i])
    body += (f'<circle cx="{xs[ip]:.1f}" cy="{pts[ip][1]:.1f}" r="4" fill="{AMBER2}"/><circle cx="{xs[ip]:.1f}" cy="{pts[ip][1]:.1f}" r="4" fill="none" stroke="{AMBER2}">'
             f'<animate attributeName="r" values="4;15" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.9;0" dur="2s" repeatCount="indefinite"/></circle>')
    # cursor percorre as semanas
    cur_dur = 16
    kt = ";".join(f"{i / (n - 1):.4f}" for i in range(n))
    cx_vals = ";".join(f"{x:.1f}" for x in xs)
    cy_vals = ";".join(f"{y:.1f}" for _, y in pts)
    body += (f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.16;0.2;0.96;1" dur="{cur_dur + 5}s" begin="3s" repeatCount="indefinite"/>'
             f'<line y1="{y_top - 12}" y2="{v1}" stroke="#fff" stroke-opacity="0.25" stroke-dasharray="3 4"><animate attributeName="x1" values="{cx_vals}" keyTimes="{kt}" dur="{cur_dur}s" begin="3s" repeatCount="indefinite"/><animate attributeName="x2" values="{cx_vals}" keyTimes="{kt}" dur="{cur_dur}s" begin="3s" repeatCount="indefinite"/></line>'
             f'<circle r="4.5" fill="{AMBER2}" stroke="#fff" stroke-width="1.2"><animate attributeName="cx" values="{cx_vals}" keyTimes="{kt}" dur="{cur_dur}s" begin="3s" repeatCount="indefinite"/><animate attributeName="cy" values="{cy_vals}" keyTimes="{kt}" dur="{cur_dur}s" begin="3s" repeatCount="indefinite"/></circle>')
    meses_ini = []
    for i, (dt, _) in enumerate(sem):
        m = int(dt[5:7]) - 1
        if not meses_ini or meses_ini[-1][1] != m:
            meses_ini.append((i, m))
    for j, (i, m) in enumerate(meses_ini):
        nxt = meses_ini[j + 1][0] if j + 1 < len(meses_ini) else n
        a_, b_ = i / (n - 1), min(1.0, nxt / (n - 1))
        vis = f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;{a_:.4f};{b_:.4f};1" calcMode="discrete" dur="{cur_dur}s" begin="3s" repeatCount="indefinite"/>' if False else ""
    body += "</g>"
    # rotulos dos meses
    for i, m in meses_ini:
        body += T("m4", MESES[m], 11, xs[i], 392, LABEL, "start")
    # legenda
    lx = L
    for txt, kind in (("Atividade semanal", "line"), ("Tendência", "dash"), ("Volume de commits", "bar"), ("Marcos do percurso", "ring")):
        if kind == "line":
            body += f'<line x1="{lx}" y1="421" x2="{lx + 22}" y2="421" stroke="{AMBER}" stroke-width="2.4"/>'
        elif kind == "dash":
            body += f'<line x1="{lx}" y1="421" x2="{lx + 22}" y2="421" stroke="{FLOW}" stroke-width="1.8" stroke-dasharray="4 3"/>'
        elif kind == "bar":
            body += f'<rect x="{lx + 6}" y="414" width="7" height="14" rx="2" fill="{AMBER}" opacity="0.7"/>'
        else:
            body += f'<circle cx="{lx + 8}" cy="421" r="6" fill="none" stroke="{AMBER}" stroke-width="2"/>'
        body += T("i4", txt, 12.5, lx + 30, 426, TEXT2)
        lx += 30 + width("i4", txt, 12.5) + 30
    defs = (f'<clipPath id="sweep"><rect x="{L - 8}" y="{y_top - 20}" width="0" height="{v1 - y_top + 30}"><animate attributeName="width" from="0" to="{R - L + 16}" dur="2.6s" fill="freeze"/></rect></clipPath>'
            f'<linearGradient id="areaA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0.28"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>')
    return frame(H, body, "Atividade semanal nas últimas 52 semanas, com tendência, volume de commits e marcos do percurso", defs)


GRUPOS = {"BACKEND": {"Java", "Go", "Python", "C#", "C++", "Kotlin", "Rust", "PHP", "Ruby", "C"},
          "FRONTEND": {"JavaScript", "TypeScript", "HTML", "CSS", "Vue", "SCSS"}}


def _squarify(items, x, y, w, h):
    total = sum(v for v, _ in items) or 1
    its = [(v * w * h / total, p) for v, p in items]
    out = []

    def worst(row, side):
        s = sum(v for v, _ in row)
        return max(max(side * side * v / (s * s), s * s / (side * side * v)) for v, _ in row)

    while its:
        side = min(w, h)
        row = [its[0]]
        i = 1
        while i < len(its) and worst(row + [its[i]], side) <= worst(row, side):
            row.append(its[i])
            i += 1
        its = its[i:]
        s = sum(v for v, _ in row)
        if w >= h:
            cw = s / h
            cy = y
            for v, p in row:
                ch = v / cw
                out.append((x, cy, cw, ch, p))
                cy += ch
            x += cw
            w -= cw
        else:
            rh = s / w
            cx = x
            for v, p in row:
                cw = v / rh
                out.append((cx, y, cw, rh, p))
                cx += cw
            y += rh
            h -= rh
    return out


def p05(d):
    reset_defs()
    H = 490
    body = header("MAP", "Mapa de calor", "tamanho = código · cor = variação no período")
    body += T("m4", "PERÍODO", 10.5, 24, 72, LABEL, "start", 2.2)
    body += f'<rect x="92" y="55" width="44" height="26" rx="13" fill="{AMBER}"/>' + T("m7", "90D", 11.5, 114, 72, "#1A1204", "middle", 0.6)
    for x_, t in ((144, "30D"), (196, "1A")):
        body += f'<rect x="{x_}" y="55" width="44" height="26" rx="13" fill="none" stroke="#3A424D"/>' + T("m6", t, 11.5, x_ + 22, 72, TEXT2, "middle", 0.6)
    body += T("m4", "queda", 10.5, 640, 72, LABEL, "end") + f'<rect x="648" y="64" width="150" height="8" rx="4" fill="url(#escala)"/>' + T("m4", "alta", 10.5, 808, 72, LABEL, "start")
    tiles = []
    for r in d["repos"] + d["pins"]:
        if any(t["nome"] == r["name"] for t in tiles):
            continue
        size = sum(e["size"] for e in r["languages"]["edges"])
        if size <= 0:
            continue
        p = d["part"].get(r["name"], [0] * 52)
        pc, ult = variacao(p, 13)
        pl = (r.get("primaryLanguage") or {}).get("name") or "Outros"
        grp = "BACKEND" if pl in GRUPOS["BACKEND"] else "FRONTEND" if pl in GRUPOS["FRONTEND"] else "FERRAMENTAS"
        tiles.append(dict(nome=r["name"], size=size, pc=pc, ult=ult, lang=pl, grp=grp, p=p, desc=r.get("description") or ""))
    tiles.sort(key=lambda t: -t["size"])
    tiles = tiles[:10]
    grupos = {}
    for t in tiles:
        grupos.setdefault(t["grp"], []).append(t)
    cont = _squarify([(sum(math.sqrt(t["size"]) for t in v), (k, v)) for k, v in sorted(grupos.items(), key=lambda kv: -sum(math.sqrt(t["size"]) for t in kv[1]))], 24, 96, W - 48, 356)
    vis = 0
    for gx, gy, gw, gh, (gn, gl) in cont:
        body += f'<rect x="{gx:.1f}" y="{gy:.1f}" width="{gw:.1f}" height="{gh:.1f}" rx="10" fill="#0A0D12" stroke="#222A33"/>'
        body += T("m7", gn, 10, gx + 14, gy + 20, LABEL, "start", 3)
        inner = _squarify([(math.sqrt(t["size"]), t) for t in gl], gx + 4, gy + 28, gw - 8, gh - 32)
        for x, y, w, h, t in inner:
            vis += 1
            pc = t["pc"]
            if pc is None:
                up, k, label = True, (0.55 if t["ult"] else 0.0), ("novo" if t["ult"] else "0,0%")
            else:
                up, k, label = pc >= 0, min(1.0, abs(pc) / 60), pct(pc)
            neutro = pc is None and not t["ult"] or (pc == 0)
            cor, cor2 = (NEUTRAL, NEUTRAL2) if neutro else ((UP, UP2) if up else (DOWN, DOWN2))
            fillc = "#171C23" if neutro else ("#14573A" if up else "#5A2428")
            op = 0.55 + 0.4 * k
            gid = f"t{vis}"
            body += (f'<g><animate attributeName="opacity" values="1;0.88;1" dur="{5 + vis % 4}s" begin="{-vis}s" repeatCount="indefinite"/>'
                     f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{w - 4:.1f}" height="{h - 4:.1f}" rx="8" fill="{fillc}" fill-opacity="{op:.2f}" stroke="{cor}" stroke-opacity="0.55"/>')
            if w > 90 and h > 56:
                big = w > 220 and h > 150
                body += T("m7", t["nome"], 17 if big else 12.5, x + 16, y + (34 if big else 26), TEXT, "start", 0.2, max_w=w - 32)
                yy = y + (70 if big else 48)
                body += tri(x + 22, yy - 6, 6 if big else 4.5, cor2, up) if not neutro else f'<rect x="{x + 16}" y="{yy - 8}" width="10" height="2.5" fill="{cor2}"/>'
                body += T("m7", label, 22 if big else 15, x + 36, yy, cor2, "start", 0.2)
                lc = LANG_COLOR.get(t["lang"], NEUTRAL2)
                body += f'<circle cx="{x + 20}" cy="{yy + 20}" r="4" fill="{lc}"/>' + T("i4", t["lang"], 12.5, x + 30, yy + 24, TEXT2, "start", 0, max_w=w - 46)
                if h > 120 and w > 150:
                    pts = t["p"][-26:]
                    body += spark(pts, x + 14, y + h - (60 if big else 44), w - 28, 38 if big else 26, cor2, 1.8, dot=True, draw=2.4)
            body += "</g>"
    body += T("i4", "Área proporcional à raiz do volume de código · variação de commits em 13 semanas · recalculado a cada execução diária do workflow.", 12, 24, 474, TEXT2, "start", 0, max_w=W - 48)
    defs = f'<linearGradient id="escala" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{DOWN}"/><stop offset="0.5" stop-color="#2A323C"/><stop offset="1" stop-color="{UP}"/></linearGradient>'
    return frame(H, body, "Mapa de calor dos repositórios: tamanho pelo volume de código e cor pela variação de commits", defs)


def _niveis(vals):
    pos = sorted(v for v in vals if v > 0)
    if not pos:
        return lambda v: 0
    q = [pos[int(len(pos) * f)] for f in (0.25, 0.5, 0.75)]
    return lambda v: 0 if v == 0 else 1 + sum(v > t for t in q) if v > q[0] else 1


def p06(d):
    reset_defs()
    H = 260
    body = header("CTB", "Contribuições", "cada quadrado é um dia · últimos 12 meses")
    dias = d["dias"][-371:]
    # alinha a primeira coluna ao domingo
    primeiro = datetime.fromisoformat(dias[0][0])
    pad = (primeiro.weekday() + 1) % 7
    celulas = [None] * pad + dias
    cols = math.ceil(len(celulas) / 7)
    x0, y0, pitch = 40, 84, 16
    nivel = _niveis([c for _, c in dias])
    cores = ["#141A22", "#0F4D33", "#12714A", "#1BA060", "#3DDC84"]
    base, quente = "", ""
    meses = []
    for i, c in enumerate(celulas):
        col, row = divmod(i, 7)
        if c is None:
            continue
        x, y = x0 + col * pitch, y0 + row * pitch
        lv = nivel(c[1])
        base += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3.5" fill="#141A22" stroke="#1B222B"/>'
        if lv:
            quente += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3.5" fill="{cores[lv]}"/>'
        if int(c[0][8:10]) <= 7 and (not meses or meses[-1][1] != c[0][5:7]):
            meses.append((x, c[0][5:7]))
    for x, m in meses:
        body += T("m4", MESES[int(m) - 1], 11, x, 68, LABEL, "start")
    for lab, row in (("seg", 1), ("qua", 3), ("sex", 5)):
        body += T("m4", lab, 10.5, 34 - 8, y0 + row * pitch + 10, LABEL, "end")
    tot = cols * pitch
    dur = 22
    body += base + f'<g clip-path="url(#rev)"><g>{quente}<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.88;0.97;1" dur="{dur}s" repeatCount="indefinite"/></g></g>'
    # cobrinha: serpentina coluna a coluna
    path = f"M{x0 + 6},{y0 + 6}"
    for c in range(cols):
        x = x0 + c * pitch + 6
        ytop, ybot = y0 + 6, y0 + 6 * pitch + 6
        path += f" V{ybot if c % 2 == 0 else ytop}"
        if c < cols - 1:
            path += f" H{x + pitch}"
    for k in range(9):
        op = 1 - k * 0.09
        body += (f'<rect x="-5" y="-5" width="10" height="10" rx="3" fill="{AMBER2 if k == 0 else AMBER}" opacity="{op:.2f}" {GLOWATTR if k == 0 else ""}>'
                 f'<animateMotion dur="{dur * 0.88:.1f}s" begin="{k * 0.16:.2f}s" repeatCount="indefinite" path="{path}"/></rect>')
    # legenda
    body += T("m4", "menos", 11, 40, 222, LABEL, "start")
    for i, c in enumerate(cores):
        body += f'<rect x="{92 + i * 18}" y="212" width="13" height="13" rx="3.5" fill="{c}" stroke="#222A33"/>'
    body += T("m4", "mais", 11, 190, 222, LABEL, "start")
    body += T("i4", "A cobrinha acende o ano, coluna por coluna. O calendário real é regenerado todo dia.", 13, W - 24, 223, TEXT2, "end")
    defs = f'<clipPath id="rev"><rect x="{x0 - 4}" y="{y0 - 6}" width="0" height="{7 * pitch + 12}"><animate attributeName="width" from="0" to="{tot + 8}" dur="{dur * 0.88:.1f}s" repeatCount="indefinite"/></rect></clipPath>'
    return frame(H, body, "Calendário de contribuições dos últimos 12 meses, com uma cobrinha acendendo cada coluna", defs)


ICONES = {
    "commits": '<circle cx="0" cy="0" r="6" fill="none" stroke="{c}" stroke-width="2"/><path d="M-16 0H-6M6 0H16" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
    "prs": '<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"><circle cx="-6" cy="-9" r="3.2"/><circle cx="-6" cy="9" r="3.2"/><circle cx="8" cy="9" r="3.2"/><path d="M-6 -5.5V5.5M8 5.5V-4Q8 -8 4 -8H0M2.5 -11.5L-0.5 -8L2.5 -4.5"/></g>',
    "reviews": '<g fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"><path d="M-14 0Q0 -12 14 0Q0 12 -14 0Z"/><circle cx="0" cy="0" r="3.4"/></g>',
    "issues": '<g fill="none" stroke="{c}" stroke-width="2"><circle cx="0" cy="0" r="10"/><circle cx="0" cy="0" r="2.6" fill="{c}"/></g>',
}


def p06b(d):
    reset_defs()
    H = 430
    body = header("DET", "Contribuições em detalhe", "commits · pull requests · revisões · issues")
    pers = [("365", "12 MESES"), ("90", "90 DIAS"), ("30", "30 DIAS")]
    tipos = [("commits", "Commits", "código enviado"), ("prs", "Pull requests", "propostas de mudança"),
             ("reviews", "Revisões de código", "PRs de outras pessoas"), ("issues", "Issues", "abertas e comentadas")]
    ciclo = 15
    # cartao do radar
    rx, ry, rw, rh = 24, 60, 420, 330
    body += f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="16" fill="url(#glass)" stroke="#262E38"/>'
    body += T("m7", "DISTRIBUIÇÃO DA ATIVIDADE", 10.5, rx + 20, ry + 30, LABEL, "start", 2.6)
    cx, cy, R = 200, 252, 98
    for f in (1.0, 0.66, 0.33):
        r = R * f
        body += f'<path d="M{cx},{cy - r} L{cx + r},{cy} L{cx},{cy + r} L{cx - r},{cy}Z" fill="none" stroke="#2A323C"/>'
    body += f'<path d="M{cx},{cy - R} V{cy + R} M{cx - R},{cy} H{cx + R}" stroke="#222A33"/>'
    body += T("m7", "COMMITS", 10.5, cx, cy - R - 16, TEXT2, "middle", 2.4) + T("m7", "PULL REQUESTS", 10.5, cx + R + 14, cy + 4, TEXT2, "start", 2.4)
    body += T("m7", "REVISÕES DE CÓDIGO", 10.5, cx, cy + R + 26, TEXT2, "middle", 2.4) + T("m7", "ISSUES", 10.5, cx - R - 14, cy + 4, TEXT2, "end", 2.4)
    formas = []
    for k, _ in pers:
        vals = [math.sqrt(d["periodos"][k]["atual"][t]) for t, _, _ in tipos]
        m = max(vals) or 1
        formas.append([0.12 + 0.82 * v / m for v in vals])

    def pts(fm):
        ang = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        return [(cx + a * R * f, cy + b * R * f) for (a, b), f in zip(ang, fm)]

    def fmt(p):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)
    ps = [fmt(pts(f)) for f in formas]
    seq = ";".join([ps[0], ps[0], ps[1], ps[1], ps[2], ps[2], ps[0]])
    kt = "0;0.28;0.36;0.62;0.70;0.95;1"
    body += (f'<polygon points="{ps[0]}" fill="rgba(255,160,40,0.28)" stroke="{AMBER}" stroke-width="2" filter="url(#glow)"><animate attributeName="points" values="{seq}" keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite"/></polygon>')
    for j in range(4):
        xs_ = ";".join(f"{pts(formas[i])[j][0]:.1f}" for i in (0, 0, 1, 1, 2, 2, 0))
        ys_ = ";".join(f"{pts(formas[i])[j][1]:.1f}" for i in (0, 0, 1, 1, 2, 2, 0))
        body += (f'<circle r="5" fill="{AMBER2}"><animate attributeName="cx" values="{xs_}" keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cy" values="{ys_}" keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite"/></circle>')
    body += f'<circle cx="{cx}" cy="{cy}" r="3" fill="{AMBER}"/>'
    # seletor de periodo
    px = [468, 560, 652]
    for i, (_, lab) in enumerate(pers):
        w_ = 84
        vals = ["0"] * 3
        body += f'<rect x="{px[i]}" y="62" width="{w_}" height="28" rx="14" fill="none" stroke="#3A424D"/>' + T("m6", lab, 11, px[i] + w_ / 2, 80, TEXT2, "middle", 1.2)
    body += T("m4", "alterna sozinho", 10.5, W - 24, 80, LABEL, "end")
    # destaque do periodo ativo (discreto)
    for i in range(3):
        a_, b_ = [(0, 0.3), (0.34, 0.64), (0.68, 0.97)][i]
        body += (f'<g opacity="0"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{b_ - a_:.3f};{b_ - a_ + 0.0001:.4f};1" dur="{ciclo}s" begin="{a_ * ciclo:.2f}s" repeatCount="indefinite"/>'
                 f'<rect x="{px[i]}" y="62" width="84" height="28" rx="14" fill="rgba(255,160,40,0.1)" stroke="{AMBER}" stroke-width="1.6"/>' + T("m7", pers[i][1], 11, px[i] + 42, 80, AMBER2, "middle", 1.2) + "</g>")
    # cartoes por tipo
    for r_, (t, titulo, sub) in enumerate(tipos):
        y = 104 + r_ * 72
        body += f'<rect x="468" y="{y}" width="408" height="64" rx="14" fill="url(#glass)" stroke="#262E38"/>'
        body += f'<g transform="translate(494 {y + 32})">{ICONES[t].format(c=AMBER)}</g>'
        body += T("i6", titulo, 15, 530, y + 28, TEXT) + T("m4", sub, 10.5, 530, y + 48, LABEL, "start", 0.2)
        ser = d["serie"][t]
        bucket = [sum(ser[i:i + 4]) for i in range(0, 52, 4)]
        body += spark(bucket, 676, y + 22, 58, 22, UP, 1.8, draw=2.0, begin=0.4 + r_ * 0.2)
        for i in range(3):
            k = pers[i][0]
            at, an = d["periodos"][k]["atual"][t], d["periodos"][k]["anterior"][t]
            a_, b_ = [(0, 0.3), (0.34, 0.64), (0.68, 0.97)][i]
            g = T("i8", num(at), 26, 790, y + 42, TEXT, "end")
            if an:
                dl = (at - an) / an * 100
                up = dl >= 0
                cor = UP if up else DOWN
                g += tri(806, y + 36, 4.5, cor, up) + T("m6", pct(dl, 0), 11.5, 815, y + 41, UP2 if up else DOWN2, "start", 0.2)
            else:
                g += T("m4", "sem base", 10, 800, y + 41, NEUTRAL2, "start")
            body += (f'<g opacity="0"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{b_ - a_:.3f};{b_ - a_ + 0.0001:.4f};1" dur="{ciclo}s" begin="{a_ * ciclo:.2f}s" repeatCount="indefinite"/>{g}</g>')
    body += T("i4", "O radar mostra a proporção entre as quatro frentes (raiz quadrada, para não esconder as menores). Variação em relação ao período anterior equivalente.", 11.5, 24, 412, TEXT2, "start", 0, max_w=W - 48)
    defs = '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171C23"/><stop offset="1" stop-color="#0D1116"/></linearGradient>'
    return frame(H, body, "Contribuições em detalhe: commits, pull requests, revisões de código e issues em 12 meses, 90 e 30 dias", defs)
