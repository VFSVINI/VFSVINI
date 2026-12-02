"""Paineis 07 (projetos fixados), 08 (carteira de habilidades) e 09 (rodape)."""
import json
import math
from pathlib import Path

from .common import (AMBER, AMBER2, DOWN, DOWN2, FLOW, LABEL, LINE, NEUTRAL, NEUTRAL2, SUPPORT, TEXT, TEXT2, UP, UP2, W,
                     T, frame, header, num, pct, reset_defs, spark, tri, width, wrap)
from .p_a import LANG_COLOR, commits_por_linguagem, variacao

CFG = Path(__file__).resolve().parents[2] / "profile.config.json"


def _cfg():
    return json.loads(CFG.read_text(encoding="utf-8")) if CFG.exists() else {}


def _cor(lang):
    return LANG_COLOR.get(lang, NEUTRAL2)


def _card(r, d, x, y, w, idx, cfg):
    h = 272
    pr = cfg.get("projetos", {}).get(r["name"], {})
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="url(#glass)" stroke="#262E38"/>'
    o += f'<path d="M{x + 1} {y + 40} v-22 a16 16 0 0 1 16 -16 h60" fill="none" stroke="{AMBER}" stroke-opacity="0.55" stroke-width="1.6" stroke-linecap="round"/>'
    # icone de repositorio + nome
    o += f'<rect x="{x + 20}" y="{y + 20}" width="14" height="18" rx="3" fill="none" stroke="{AMBER}" stroke-width="1.6"/><line x1="{x + 24}" y1="{y + 26}" x2="{x + 30}" y2="{y + 26}" stroke="{AMBER}" stroke-width="1.6"/>'
    o += T("m7", r["name"], 15.5, x + 44, y + 36, AMBER, "start", 0.3, max_w=w - 160)
    o += f'<rect x="{x + w - 88}" y="{y + 20}" width="68" height="22" rx="11" fill="none" stroke="#3A424D"/>' + T("m5", "PRIVADO" if r["isPrivate"] else "PÚBLICO", 9.5, x + w - 54, y + 35, LABEL, "middle", 1.6)
    desc = r.get("description") or "Sem descrição no repositório."
    for i, ln in enumerate(wrap("i4", desc, 14, w - 40, 0, 2)):
        o += T("i4", ln, 14, x + 20, y + 66 + i * 19, TEXT)
    # barra de linguagens
    edges = r["languages"]["edges"]
    tot = sum(e["size"] for e in edges) or 1
    bw = w - 40
    cx_ = x + 20
    o += f'<rect x="{x + 20}" y="{y + 104}" width="{bw}" height="7" rx="3.5" fill="#1B222B"/>'
    acc = 0
    for k, e in enumerate(edges[:4]):
        ww = bw * e["size"] / tot
        o += (f'<rect x="{cx_ + acc:.1f}" y="{y + 104}" width="0" height="7" rx="3" fill="{_cor(e["node"]["name"])}"><animate attributeName="width" from="0" to="{max(2, ww - 2):.1f}" dur="1.2s" begin="{0.3 + k * 0.2:.1f}s" fill="freeze"/></rect>')
        acc += ww
    lx = x + 20
    for e in edges[:4]:
        t = f"{e['node']['name']} {e['size'] * 100 / tot:.0f}%"
        o += f'<circle cx="{lx + 4}" cy="{y + 127}" r="3.8" fill="{_cor(e["node"]["name"])}"/>' + T("m5", t, 10.5, lx + 14, y + 131, TEXT2, "start", 0.1)
        lx += 24 + width("m5", t, 10.5, 0.1) + 8
    # sparkline de commits (52 semanas)
    p = d["part"].get(r["name"], [0] * 52)
    o += T("m4", "COMMITS · 52 SEMANAS", 9.5, x + 20, y + 152, LABEL, "start", 1.8)
    gid = f"sp{idx}"
    o += spark(p, x + 20, y + 160, w - 40, 30, AMBER, 1.8, fill_id=gid, dot=True, draw=2.2, begin=0.5 + idx * 0.2)
    # fluxo da stack (so quando ha base real: configuracao ou arquitetura detectada)
    fluxo = pr.get("fluxo")
    if fluxo:
        o += T("m4", "FLUXO DA STACK", 9.5, x + 20, y + 204, LABEL, "start", 1.8)
        n = len(fluxo)
        gap = 22
        nw = (w - 40 - gap * (n - 1)) / n
        for i, nome in enumerate(fluxo):
            nx = x + 20 + i * (nw + gap)
            hl = i in (1, 2) and n > 3
            o += (f'<rect x="{nx:.1f}" y="{y + 211}" width="{nw:.1f}" height="28" rx="9" fill="rgba(255,255,255,0.025)" stroke="{AMBER if hl else "#3A424D"}" stroke-opacity="{0.8 if hl else 1}"/>'
                  + T("m6", nome, 11, nx + nw / 2, y + 229, AMBER2 if hl else TEXT, "middle", 0.1, max_w=nw - 10))
            if i < n - 1:
                x0, x1 = nx + nw, nx + nw + gap
                o += f'<line x1="{x0 + 2:.1f}" y1="{y + 225}" x2="{x1 - 2:.1f}" y2="{y + 225}" stroke="{FLOW}" stroke-opacity="0.5" stroke-dasharray="3 4"/>'
        tot_len = (n - 1) * (nw + gap)
        for k in range(2):
            o += (f'<circle r="3.2" cy="{y + 225}" fill="{FLOW}" filter="url(#glow)" opacity="0"><animate attributeName="cx" from="{x + 20 + nw / 2:.1f}" to="{x + 20 + nw / 2 + tot_len:.1f}" dur="3.6s" begin="{k * 1.8 + idx * 0.3:.1f}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;1;1;0" dur="3.6s" begin="{k * 1.8 + idx * 0.3:.1f}s" repeatCount="indefinite"/></circle>')
    tags = pr.get("tags") or [e["node"]["name"] for e in edges[:3]]
    tx = x + 20
    for t in tags[:5]:
        tw = width("m5", t, 10, 0.2) + 20
        if tx + tw > x + w - 20:
            break
        o += f'<rect x="{tx:.1f}" y="{y + h - 24 if fluxo else y + 230}" width="{tw:.1f}" height="20" rx="10" fill="none" stroke="#33404D"/>' + T("m5", t, 10, tx + tw / 2, (y + h - 10 if fluxo else y + 244), TEXT2, "middle", 0.2)
        tx += tw + 7
    return o, f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0.25"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>'


def p07(d):
    reset_defs()
    cfg = _cfg()
    pins = d["pins"][:6]
    rows = math.ceil(len(pins) / 2)
    H = 60 + rows * 288 + 24
    body = header("PIN", "Projetos fixados", "gerado a partir dos repositórios fixados")
    defs = '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171C23"/><stop offset="1" stop-color="#0D1116"/></linearGradient>'
    for i, r in enumerate(pins):
        col, row = i % 2, i // 2
        ultimo_sozinho = i == len(pins) - 1 and len(pins) % 2 == 1
        x = 24 + col * 432
        w = 852 if ultimo_sozinho else 420
        o, df = _card(r, d, x, 60 + row * 288, w, i, cfg)
        body += o
        defs += df
    return frame(H, body, "Projetos fixados no GitHub, com linguagens, commits em 52 semanas e fluxo da stack", defs)


def _linhas(d):
    """Linguagens por volume de codigo dos repositorios ativos (peso), com a tendencia de commits da linguagem principal."""
    sizes, onde = {}, {}
    vistos = set()
    for r in d["repos"] + d["pins"]:
        if r["name"] in vistos:
            continue
        vistos.add(r["name"])
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            sizes[n] = sizes.get(n, 0) + e["size"]
            onde.setdefault(n, {})[r["name"]] = e["size"]
    tot = sum(sizes.values()) or 1
    series = commits_por_linguagem(d)
    ordenadas = sorted(sizes.items(), key=lambda kv: -kv[1])
    top = ordenadas[:5]
    resto = ordenadas[5:]
    rows = []
    for n, s in top:
        repos = sorted(onde[n], key=lambda k: -onde[n][k])[:2]
        rows.append(dict(nome=n, peso=100 * s / tot, sub=" · ".join(repos), serie=series.get(n, [0] * 52), cor=_cor(n)))
    if resto:
        s = sum(x for _, x in resto)
        rows.append(dict(nome="Outras", peso=100 * s / tot, sub=", ".join(n for n, _ in resto[:3]), serie=[0] * 52, cor=NEUTRAL))
    return rows


def p08(d):
    reset_defs()
    H = 440
    body = header("PRT", "Carteira de habilidades", "alocação por linguagem · variação dos commits em 90 dias")
    rows = _linhas(d)
    cx, cy, r, sw = 200, 244, 104, 30
    body += f'<circle cx="{cx}" cy="{cy}" r="{r + 36}" fill="none" stroke="#fff" stroke-opacity="0.07" stroke-dasharray="1 7"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#141A22" stroke-width="{sw}"/>'
    acc = 0.0
    tot = sum(x["peso"] for x in rows) or 1
    n = len(rows)
    for i, row in enumerate(rows):
        frac = 100 * row["peso"] / tot
        body += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{row["cor"]}" stroke-width="{sw}" pathLength="100" stroke-dasharray="0 100" stroke-dashoffset="{-acc:.2f}" transform="rotate(-90 {cx} {cy})">'
                 f'<animate attributeName="stroke-dasharray" from="0 100" to="{max(0.1, frac - 0.7):.2f} {100 - frac + 0.7:.2f}" dur="0.7s" begin="{0.2 + i * 0.35:.2f}s" fill="freeze"/>'
                 f'<animate attributeName="stroke-width" values="{sw};{sw + 10};{sw}" keyTimes="0;0.5;1" dur="2s" begin="{4 + i * 2:.1f}s" repeatCount="indefinite"/></circle>')
        acc += frac
    body += T("m7", "CARTEIRA", 13, cx, cy - 2, AMBER, "middle", 4.2) + T("i4", "por linguagem", 14, cx, cy + 20, TEXT2, "middle")
    # tabela
    tx = 440
    for t, x, a in (("LINGUAGEM", tx + 16, "start"), ("ALOCAÇÃO", tx + 150, "start"), ("TENDÊNCIA", tx + 244, "start"), ("PESO", W - 104, "end"), ("VAR. 90D", W - 24, "end")):
        body += T("m4", t, 9.5, x, 74, LABEL, a, 2)
    body += f'<line x1="{tx}" y1="86" x2="{W - 24}" y2="86" stroke="{LINE}"/>'
    pm = max(x["peso"] for x in rows) or 1
    for i, row in enumerate(rows):
        y = 98 + i * 48
        body += (f'<rect x="{tx}" y="{y}" width="{W - 24 - tx}" height="44" rx="8" fill="rgba(255,255,255,0.04)" opacity="0">'
                 f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;0.2;1" dur="2s" begin="{4 + i * 2:.1f}s" repeatCount="indefinite"/></rect>')
        body += f'<circle cx="{tx + 6}" cy="{y + 22}" r="5" fill="{row["cor"]}"/>'
        body += T("m7", row["nome"], 15, tx + 24, y + 20, TEXT) + T("i4", row["sub"], 11.5, tx + 24, y + 37, LABEL, "start", 0, max_w=118)
        body += f'<rect x="{tx + 150}" y="{y + 18}" width="112" height="8" rx="4" fill="#141A22"/>'
        body += (f'<rect x="{tx + 150}" y="{y + 18}" width="0" height="8" rx="4" fill="{row["cor"]}"><animate attributeName="width" from="0" to="{112 * row["peso"] / pm:.1f}" dur="1s" begin="{0.5 + i * 0.15:.2f}s" fill="freeze"/></rect>')
        pc, ult = variacao(row["serie"], 13)
        up = pc is None or pc >= 0
        neutro = (pc is None and not ult) or pc == 0
        cor, cor2 = (NEUTRAL, NEUTRAL2) if neutro else ((UP, UP2) if up else (DOWN, DOWN2))
        body += spark(row["serie"][-26:], tx + 244, y + 14, 56, 18, cor2 if not neutro else NEUTRAL2, 1.6)
        body += T("m7", f"{row['peso']:.0f}%", 14, W - 104, y + 27, TEXT, "end")
        if neutro:
            body += f'<rect x="{W - 76}" y="{y + 20}" width="9" height="2.5" fill="{NEUTRAL2}"/>' + T("m5", "0,0%", 11.5, W - 24, y + 27, NEUTRAL2, "end")
        else:
            lab = pct(pc) if pc is not None else "novo"
            body += tri(W - 24 - width("m5", lab, 11.5) - 10, y + 22, 4, cor2, up) + T("m5", lab, 11.5, W - 24, y + 27, cor2, "end")
    body += T("i4", "Peso = participação no volume de código dos repositórios ativos · var. = commits dos últimos 90 dias contra os 90 anteriores, nos repositórios cuja linguagem principal é essa.", 11.5, 24, 424, TEXT2, "start", 0, max_w=W - 48)
    defs = ""
    return frame(H, body, "Carteira de habilidades: alocação por linguagem de programação com tendência de commits", defs)


def p09(d):
    reset_defs()
    H = 72
    body = ""
    x = 24
    for i, t in enumerate(["PERFIL", "ARQUITETURA", "ATIVIDADE", "MAPA", "PROJETOS", "CARTEIRA"]):
        body += f'<rect x="{x}" y="14" width="28" height="22" rx="5" fill="{AMBER if i == 0 else "#242B34"}"/>' + T("m7", f"F{i + 1}", 11.5, x + 14, 30, "#1A1204" if i == 0 else TEXT2, "middle", 0.4)
        body += T("m5", t, 12, x + 38, 30, TEXT2, "start", 0.8)
        x += 38 + width("m5", t, 12, 0.8) + 44
    body += f'<line x1="24" y1="42" x2="{W - 24}" y2="42" stroke="{LINE}"/>'
    body += f'<circle cx="31" cy="57" r="4.5" fill="{UP}" filter="url(#glow)"><animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/></circle>'
    body += T("m4", "sessão ativa · recife, pe", 11, 44, 61, LABEL, "start", 0.4)
    body += T("i4", f"{d['nome']} · CIn-UFPE · feito com SVG animado, sem JavaScript", 13, W - 24, 61, TEXT2, "end")
    return frame(H, body, "Rodapé: sessão ativa em Recife; feito com SVG animado e sem JavaScript", "", aurora=False)
