"""Gera os atos de 60 s dos outros tres duelos: Obi-Wan x Vader, Mace Windu x Darth Maul e Anakin x Tyranus.

Mesmo roteiro do ato do Yoda (gen_senado), com golpes variados, um momento de poder proprio de cada duelo
(Vader sufoca Obi-Wan, Maul gira o sabre duplo, Tyranus lanca raios), choque de Forcas, objetos
arremessados do cenario, nova troca de golpes e choque final. Cada ato tem o seu cenario.
Escreve assets/_obi_parte.svg, _mace_parte.svg e _anakin_parte.svg; gen_combinado.py junta tudo.
Personagens pertencem a Lucasfilm/Disney.
"""
import math
import random

import gen_duel as gd
from gen_duel import (GROUND, H, W, YELLOW, _f, a24, a_opacity, a_translate, burst, cam_layer, clamp_focus, embers,
                      flash_frames, flicker, force_push, lightning, shake_frames, shock, spark, swoosh, explosao, clash,
                      body_obi, glow_obi, body_vader, glow_vader, body_mace, glow_mace, body_maul, glow_maul,
                      body_anakin, glow_anakin, body_dooku, glow_dooku)
from fontkit import GOTHIC, text_path
from gen_senado import Cena, SFighter, cadeira, seq, G_X, WORLD
from gen_static import OUT, starfield
from texts import T

# ------------------------------------------------------------------ objetos arremessados
def _meia_pedra(cor):
    def f(lado):
        s = 1 if lado > 0 else -1
        return (f'<path d="M0 -18L{s * 22} -12L{s * 34} 2L{s * 24} 12L0 14Z" fill="#241210" stroke="{cor}" stroke-opacity="0.9" stroke-width="1.4"/>'
                f'<path d="M0 -6L{s * 18} -2L{s * 12} 7" stroke="{cor}" stroke-opacity="0.7" fill="none"/>')
    return f


def _meia_caixa(lado):
    s = 1 if lado > 0 else -1
    x0 = 0 if s > 0 else -32
    return (f'<rect x="{x0}" y="-14" width="32" height="26" rx="2" fill="#4a3a22" stroke="#d9a85a" stroke-opacity="0.8"/>'
            f'<rect x="{x0}" y="-3" width="32" height="5" fill="#2a2012"/><path d="M{x0 + 4} -14L{x0 + 28} 12" stroke="#d9a85a" stroke-opacity="0.45"/>')


# ------------------------------------------------------------------ cenarios
def _montanhas(rng, cor, borda, x0, x1, h0, h1, y_base, n_min=40, n_max=90):
    pts, x = [], x0
    s = f"{x0},{y_base} "
    while x < x1:
        s += f"{x},{y_base - rng.randint(int(h0), int(h1))} "
        x += rng.randint(n_min, n_max)
    s += f"{x1},{y_base}"
    return f'<polygon points="{s}" fill="{cor}" stroke="{borda}" stroke-opacity="0.35"/>'


ENV = {
    "mustafar": dict(sky=("#150504", "#8a2a0a"), sky2="#ff7a2a", floor=("#2a0e08", "#0a0403"), line="#ff6a2a", rock="#1a0b09",
                     rim="#ff5a1a", fog="#ff6a2a", ring="#ff8a3a", glow_l="#4bd5ee"),
    "templo": dict(sky=("#05030c", "#25104a"), sky2="#b45cff", floor=("#150a26", "#05030c"), line="#b45cff", rock="#0e0a1c",
                   rim="#c58cff", fog="#9a5cff", ring="#c58cff", glow_l="#b45cff"),
    "geonosis": dict(sky=("#2a1208", "#d9822b"), sky2="#ffb347", floor=("#3a2312", "#120a05"), line="#ffb347", rock="#2a150a",
                     rim="#ffb347", fog="#ffb347", ring="#ffd36b", glow_l="#4bd5ee"),
}


def cenario(env, seed):
    e = ENV[env]
    rng = random.Random(seed)
    gid = f"sk{env}"
    far = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{e["sky"][0]}"/><stop offset="1" stop-color="{e["sky"][1]}"/></linearGradient>'
           f'<linearGradient id="fg{env}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{e["fog"]}" stop-opacity="0"/><stop offset="1" stop-color="{e["fog"]}" stop-opacity="0.28"/></linearGradient>'
           f'<linearGradient id="pi{env}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{e["floor"][0]}"/><stop offset="1" stop-color="{e["floor"][1]}"/></linearGradient>'
           f'<radialGradient id="sol{env}"><stop offset="0" stop-color="{e["sky2"]}" stop-opacity="0.85"/><stop offset="1" stop-color="{e["sky2"]}" stop-opacity="0"/></radialGradient></defs>')
    far += f'<rect x="-200" y="-100" width="{WORLD + 400}" height="{GROUND + 100}" fill="url(#{gid})"/>'
    for k in range(3):
        far += f'<g transform="translate({k * 900 - 100} 0)" opacity="0.7">{starfield(random.Random(seed + k), 40)}</g>'
    far += f'<ellipse cx="{WORLD * 0.52:.0f}" cy="{GROUND - 30}" rx="360" ry="190" fill="url(#sol{env})"/>'
    far += _montanhas(rng, e["rock"], e["rim"], -60, WORLD + 60, 40, 120, GROUND, 50, 110)
    mid = ""
    if env == "mustafar":
        mid += _montanhas(rng, "#120707", "#ff5a1a", -60, WORLD + 60, 60, 150, GROUND, 60, 130)
        for _ in range(7):                                  # rios de lava que cruzam o fundo
            x = rng.randint(0, WORLD)
            mid += f'<path d="M{x} {GROUND - 90}C{x + 20} {GROUND - 60} {x - 20} {GROUND - 30} {x + 6} {GROUND}" stroke="#ff7a2a" stroke-opacity="0.55" stroke-width="3" fill="none" filter="url(#bl)"/>'
    elif env == "templo":
        x = -40
        while x < WORLD + 40:
            y = rng.randint(34, 90)
            mid += f'<rect x="{x}" y="{y}" width="{rng.choice([26, 32, 38])}" height="{GROUND - y}" fill="url(#colG)" opacity="0.94"/>'
            x += rng.randint(110, 170)
        for _ in range(16):                                 # cristais roxos
            x = rng.randint(0, WORLD)
            h_ = rng.randint(40, 110)
            mid += (f'<polygon points="{x},{GROUND} {x - 9},{GROUND - h_ * 0.55:.0f} {x + 2},{GROUND - h_} {x + 12},{GROUND - h_ * 0.5:.0f} {x + 14},{GROUND}" '
                    f'fill="#3a1d73" stroke="#c58cff" stroke-opacity="0.7" opacity="0.9"/>')
    else:
        x = 40
        while x < WORLD:
            w_ = rng.choice([90, 120, 150])                 # arcos do hangar de Geonosis
            mid += f'<path d="M{x} {GROUND}L{x} {GROUND - 120}Q{x + w_ / 2} {GROUND - 190} {x + w_} {GROUND - 120}L{x + w_} {GROUND}" fill="none" stroke="#ffb347" stroke-opacity="0.35" stroke-width="3"/>'
            mid += f'<rect x="{x - 8}" y="{GROUND - 130}" width="16" height="130" fill="#1a0d06" opacity="0.92"/>'
            x += w_ + rng.randint(120, 220)
    mid += f'<rect x="-40" y="150" width="{WORLD + 80}" height="140" fill="url(#fg{env})"/>'
    mid += f'<rect x="-40" y="{GROUND + 1}" width="{WORLD + 80}" height="2" fill="{e["line"]}" opacity="0.5"/>'
    mid += embers(random.Random(seed + 7), 34, 1.0, width=WORLD)
    piso = (f'<rect x="-200" y="{GROUND + 1}" width="{WORLD + 400}" height="700" fill="url(#pi{env})"/>'
            + "".join(f'<line x1="-200" y1="{GROUND + dy}" x2="{WORLD + 200}" y2="{GROUND + dy}" stroke="{e["line"]}" stroke-opacity="{op}" stroke-width="1"/>'
                      for dy, op in ((10, 0.26), (26, 0.18), (52, 0.12), (96, 0.08), (170, 0.05), (300, 0.03))))
    piso += f'<ellipse cx="{WORLD // 2}" cy="{GROUND + 6}" rx="420" ry="8" fill="none" stroke="{e["ring"]}" stroke-opacity="0.3" stroke-width="2"/>'
    if env == "mustafar":
        for _ in range(14):                                 # rachaduras de lava no chao
            x = rng.randint(0, WORLD)
            piso += f'<path d="M{x} {GROUND + 8}l{rng.randint(-60, 60)} {rng.randint(6, 40)}l{rng.randint(-40, 40)} {rng.randint(8, 30)}" stroke="#ff6a2a" stroke-opacity="0.6" stroke-width="2" fill="none" filter="url(#bl)"/>'
    fore = ""
    fr = random.Random(seed + 3)
    for xf in (-90, WORLD + 10):
        fore += f'<rect x="{xf}" y="{fr.randint(10, 46)}" width="{fr.randint(70, 100)}" height="340" fill="#04060d" opacity="0.92" filter="url(#bl)"/>'
    fore += f'<rect x="-60" y="300" width="{WORLD + 120}" height="80" fill="#03050a" opacity="0.55" filter="url(#bl)"/>'
    fore += embers(random.Random(seed + 9), 18, 2.0, blur=True, width=WORLD)
    return far, mid, piso, fore


# ------------------------------------------------------------------ roteiros
OBI = dict(
    slug="obi", env="mustafar", seed=41,
    jk="obi", sk="vader",
    j=dict(ctor=("Obi-Wan", 250, 1.0, +1, (24, -142), (44, 132), -90, "#5ab8ff"), body=body_obi, glow=glow_obi,
           rim="rimBlue", pool="#4bd5ee", lab="#4BD5EE", arms=dict(rest=-40, hi=-85, mid=-60, lo=-10, over=-105)),
    s=dict(ctor=("Vader", 1000, 0.9, -1, (-44, -136), (50, 150), -90, "#ff4a4a"), body=body_vader, glow=glow_vader,
           rim="rimRed", pool="#ff3a3a", lab="#FF6B6B", arms=dict(rest=-35, hi=-80, alt=-10, up=-70, down=-5)),
    b1=[(6.6, 780, 1, 1.0, 0, 0, "passo"), (7.6, 800, 1, 1.3, 0, 0, "estocada"), (8.7, 820, 1, 1.0, 0, 0, "passo"),
        (9.9, 860, -1, 1.4, -85, -30, "salto"), (11.0, 820, -1, 1.3, 0, 0, "rajada"), (12.6, 860, -1, 1.4, 0, 0, "trava"),
        (15.4, 860, 1, 1.5, -90, -50, "passa")],
    slot1="sufocar",
    b2=[(35.2, 900, 1, 1.0, -50, -20, "salto"), (36.3, 940, 1, 1.0, 0, 0, "passo"), (37.3, 940, 1, 1.3, 0, 0, "estocada"),
        (38.4, 900, 1, 1.3, 0, 0, "rajada"), (40.2, 900, -1, 1.4, -90, -40, "passa"), (41.4, 880, -1, 1.0, 0, 0, "esquiva"),
        (42.5, 880, -1, 1.3, 0, 0, "estocada"), (43.6, 860, -1, 1.4, 0, 0, "trava"), (46.4, 900, -1, 1.5, -110, -70, "salto")],
    objeto=_meia_pedra("#ff6a2a"), aura="#ff8a3a", impact="#ffb36b",
)

MACE = dict(
    slug="mace", env="templo", seed=52,
    jk="mace", sk="maul",
    j=dict(ctor=("Mace Windu", 250, 1.0, +1, (24, -142), (44, 132), -90, "#b45cff"), body=body_mace, glow=glow_mace,
           rim="rimPurple", pool="#b45cff", lab="#C58CFF", arms=dict(rest=-40, hi=-85, mid=-60, lo=-10, over=-105)),
    s=dict(ctor=("Darth Maul", 1000, 0.9, -1, (-44, -136), (50, 150), -90, "#ff2a2a"), body=body_maul, glow=glow_maul,
           rim="rimRed", pool="#ff3a3a", lab="#FF6B6B", arms=dict(rest=-35, hi=-80, alt=-10, up=-70, down=-5)),
    b1=[(6.6, 780, 1, 1.0, 0, 0, "passo"), (7.6, 800, 1, 1.3, 0, 0, "rajada"), (9.4, 840, -1, 1.4, -80, -30, "passa"),
        (10.5, 800, -1, 1.2, 0, 0, "estocada"), (11.6, 840, -1, 1.4, 0, 0, "trava"), (14.4, 860, -1, 1.5, -85, -25, "salto")],
    # no lugar do poder isolado, o Maul gira o sabre duplo e avanca em uma sequencia de golpes
    slot1=("seq", [(15.7, 880, 1, 1.4, -85, -40, "passa"), (16.9, 860, 1, 1.3, 0, 0, "rajada"),
                   (18.9, 900, -1, 1.4, -90, -40, "passa"), (20.1, 860, -1, 1.3, 0, 0, "estocada"),
                   (21.2, 880, -1, 1.4, 0, 0, "trava")], [(16.6, 18.1), (19.5, 21.0)]),
    b2=[(35.2, 900, 1, 1.0, -50, -20, "salto"), (36.3, 940, 1, 1.3, 0, 0, "rajada"), (38.0, 900, 1, 1.0, 0, 0, "estocada"),
        (39.2, 900, -1, 1.4, -90, -40, "passa"), (40.4, 880, -1, 1.0, 0, 0, "esquiva"), (41.5, 880, -1, 1.3, 0, 0, "rajada"),
        (43.2, 860, -1, 1.4, 0, 0, "trava"), (46.0, 900, -1, 1.5, -110, -70, "salto")],
    objeto=_meia_pedra("#c58cff"), aura="#c9a0ff", impact="#d9b0ff",
)

ANAKIN = dict(
    slug="anakin", env="geonosis", seed=63,
    jk="anakin", sk="tyranus",
    j=dict(ctor=("Anakin", 250, 1.0, +1, (24, -142), (44, 132), -90, "#3d8bff"), body=body_anakin, glow=glow_anakin,
           rim="rimBlue", pool="#3d8bff", lab="#6FA8FF", arms=dict(rest=-40, hi=-85, mid=-60, lo=-10, over=-105)),
    s=dict(ctor=("Tyranus", 1000, 0.9, -1, (-44, -136), (50, 150), -90, "#ff5a2a"), body=body_dooku, glow=glow_dooku,
           rim="rimRed", pool="#ff3a3a", lab="#FF7A4A", arms=dict(rest=-35, hi=-80, alt=-10, up=-70, down=-5)),
    b1=[(6.6, 780, 1, 1.0, 0, 0, "passo"), (7.6, 800, 1, 1.2, 0, 0, "estocada"), (8.7, 820, 1, 1.3, 0, 0, "rajada"),
        (10.5, 860, -1, 1.4, -85, -30, "passa"), (11.7, 820, -1, 1.0, 0, 0, "esquiva"), (12.8, 800, -1, 1.4, -85, -25, "salto"),
        (15.4, 860, 1, 1.5, -90, -50, "passa")],
    slot1="raio",
    b2=[(35.2, 900, 1, 1.0, -50, -20, "salto"), (36.3, 940, 1, 1.3, 0, 0, "estocada"), (37.4, 940, 1, 1.0, 0, 0, "passo"),
        (38.5, 900, 1, 1.3, 0, 0, "rajada"), (40.3, 900, -1, 1.4, -90, -40, "passa"), (41.5, 880, -1, 1.3, 0, 0, "estocada"),
        (42.6, 860, -1, 1.4, 0, 0, "trava"), (45.2, 860, 1, 1.5, -90, -40, "passa"),
        (46.4, 900, -1, 1.5, -110, -70, "salto")],
    objeto=_meia_caixa, aura="#ffb347", impact="#ffd98a",
)


def construir(cfg):
    rng = random.Random(cfg["seed"])
    names = T["duel_names"]
    gd.IMPACTS.clear(), gd.DUSTS.clear(), gd.SWOOSH.clear(), gd.SHOCK.clear(), gd.DUST_EVENTS.clear(), gd.SHOCK_EVENTS.clear()
    J, S = cfg["j"], cfg["s"]
    aj, asr = J["arms"], S["arms"]
    c = Cena()
    c.oj = J["ctor"][2] * J["ctor"][3] * J["ctor"][4][0]
    c.os = -S["ctor"][2] * S["ctor"][3] * S["ctor"][4][0]

    def lad(side, xc):
        return xc - side * G_X / 2 - side * c.oj, xc + side * G_X / 2 - side * c.os

    # ---- entrada: o Jedi chega caminhando pela esquerda
    y1, e1 = lad(1, 780)
    c.yp += [(0, 250, 0), (1.4, 250, 0)]
    xw, t = 250, 1.4
    while t < 5.6:
        t += 0.45
        xw += (y1 - 250) * 0.45 / 4.4
        c.yp.append((t, xw, -5 if int(t * 10) % 2 else 0))
    c.yp.append((6.0, y1 - 20, 0))
    c.ep += [(0, 1000, 0), (4.8, 1000, 0), (5.8, 1000, -6), (6.1, e1 + 40, 0)]
    # ---- primeira troca de golpes
    side = seq(c, cfg["b1"], 1)
    sufoca = None
    slot1 = cfg["slot1"]
    twirls = []
    if slot1 == "raio":
        assert side == 1
        c.yp += [(15.9, 740, 0), (16.6, 700, 0), (21.0, 700, 0), (21.8, 700, 0)]
        c.ep += [(15.9, 960, -30), (16.5, 1000, 0), (20.6, 1000, 0), (21.2, 1070, -22), (21.6, 1090, 0), (22.0, 1090, 0)]
        seq(c, [(22.7, 1010, 1, 1.5, -60, -20, "passo")], 1)
        c.yp.append((22.25, 840, -100))
    elif slot1 == "sufocar":
        assert side == 1
        # Vader chega perto, levanta Obi-Wan pelo pescoco e o larga; Obi-Wan o afasta com a Forca
        c.yp += [(15.9, 770, 0), (16.6, 760, 0), (17.0, 760, 0), (17.7, 760, -78)]
        t = 17.7
        while t < 20.2:
            t += 0.14
            c.yp.append((t, 760 + (3 if int(t * 10) % 2 else -3), -78 + (4 if int(t * 7) % 2 else -3)))
        c.yp += [(20.5, 760, 0), (21.8, 760, 0)]
        c.ep += [(15.9, 940, 0), (16.8, 900, 0), (20.4, 900, 0), (21.2, 985, -22), (21.6, 1010, 0), (22.0, 1010, 0)]
        seq(c, [(22.7, 1010, 1, 1.5, -60, -20, "passo")], 1)
        c.yp.append((22.25, 840, -100))
        sufoca = (17.0, 20.3)
    else:
        _, itens, twirls = slot1
        side = seq(c, itens, side)
        # volta para o lado esquerdo antes do choque de Forcas
        assert side == -1
        c.yf.append((23.45, 1)); c.ef.append((23.45, -1))
        c.yp.append((23.45, 830, -110)); c.ep.append((23.45, 905, -40))
        c.tilt("y", 23.1, 23.45, 23.8, -26)
    # ---- choque de Forcas (25.0)
    c.yp += [(23.9, 700, 0), (24.4, 640, 0), (25.0, 640, 0), (25.45, 590, 0), (26.6, 560, 0)]
    c.ep += [(23.9, 1060, 0), (24.4, 1060, 0), (25.0, 1060, 0), (25.45, 1110, 0), (26.6, 1130, 0)]
    # ---- objetos arremessados (chegam em 29.9, 30.8, 31.7, 32.6)
    c.yp += [(28.6, 560, 0), (29.45, 590, 0), (29.9, 620, -105), (30.3, 650, 0), (31.0, 650, 0),
             (31.7, 700, -110), (32.1, 730, 0), (33.3, 730, 0), (34.3, 760, 0)]
    c.ep += [(33.2, 1130, 0), (33.5, 1165, -22), (33.9, 1165, 0), (34.6, 1060, 0)]
    c.flip("y", 31.2, 32.0, 360)
    # ---- segunda troca de golpes
    side = seq(c, cfg["b2"], 1)
    assert side == -1, side
    # ---- choque final (49.6) e queda
    c.yp += [(47.0, 850, -110), (47.6, 720, 0), (48.4, 700, 0), (49.0, 740, -60)]
    c.ep += [(47.0, 880, -50), (47.5, 900, 0), (48.4, 1050, 0), (49.0, 990, -40)]
    c.yf.append((47.0, 1)); c.ef.append((47.0, -1))
    c.tilt("y", 46.7, 47.0, 47.5, -26)
    c.tilt("e", 46.8, 47.1, 47.6, 16)
    seq(c, [(49.6, 850, 1, 2.4, -100, -60, "passo")], 1)
    c.yp += [(50.4, 560, -150), (51.2, 470, 0), (52.4, 520, 0), (58.0, 520, 0), (59.2, 250, 0)]
    c.ep += [(50.5, 1140, -110), (51.4, 1230, 0), (52.6, 1190, 0), (58.0, 1190, 0), (59.2, 1000, 0)]
    c.flip("y", 49.7, 51.0, -720)
    c.flip("e", 49.7, 50.8, 360)
    c.yf.append((59.0, 1)); c.ef.append((59.0, -1))
    c.yfl += [(58.4, c.ycum), (59.1, 0)]
    c.efl += [(58.4, c.ecum), (59.1, 0)]
    for lst in (c.yp, c.ep, c.yf, c.ef, c.yfl, c.efl):
        lst.sort(key=lambda a: a[0])

    def dedup(lst):
        out = {}
        for it in lst:
            out[round(it[0], 3)] = it
        return [out[k] for k in sorted(out)]
    c.yp, c.ep = dedup(c.yp), dedup(c.ep)

    jed = SFighter(*J["ctor"], pos=c.yp, face=c.yf, flip=c.yfl)
    sit = SFighter(*S["ctor"], pos=c.ep, face=c.ef, flip=c.efl)
    # reproduz o nome do sith e do jedi como o gen_duel faz nos clones
    jed.squash = c.sq + [(60, 1, 1)]
    sit.specs, jed.specs = [], []

    # ---- bracos
    jed.specs += [(0, aj["rest"]), (5.4, aj["rest"]), (6.0, aj["mid"])]
    sit.specs += [(0, asr["rest"]), (5.8, asr["rest"])]
    for (t, xc, side_, big, yy, ey) in c.beats:
        tipo, k, ult = c.style.get(round(t, 3), ("normal", 0, False))
        if tipo in ("normal", "passa", "passo"):
            jed.specs += [(t - 0.34, aj["hi"]), (t + 0.32, aj["rest"])]
            sit.specs += [(t - 0.34, asr["hi"]), (t + 0.32, asr["rest"])]
        elif tipo == "estocada":
            jed.specs += [(t - 0.32, aj["lo"]), (t + 0.32, aj["rest"])]
            sit.specs += [(t - 0.34, asr["hi"]), (t + 0.32, asr["rest"])]
        elif tipo == "salto":
            jed.specs += [(t - 0.5, aj["over"]), (t + 0.32, aj["rest"])]
            sit.specs += [(t - 0.4, asr["hi"]), (t + 0.32, asr["rest"])]
        elif tipo == "raj":
            jed.specs.append((t - 0.1, aj["hi"] if k % 2 == 0 else aj["lo"]))
            sit.specs.append((t - 0.1, asr["hi"] if k % 2 == 0 else asr["alt"]))
            if ult:
                jed.specs.append((t + 0.28, aj["rest"])); sit.specs.append((t + 0.28, asr["rest"]))
        elif tipo == "trv" and ult:
            jed.specs.append((t + 0.3, aj["rest"])); sit.specs.append((t + 0.3, asr["rest"]))
    for (t, xc, side_, big, yy, ey) in c.beats:
        clash(t, jed, sit, big)

    # esquivas: o Sith varre o sabre na altura da cabeca e o Jedi se abaixa
    for te, sd, _, _ in getattr(c, "esqs", []):
        alvo = (jed.x(te) - sd * 4, GROUND - 98)
        sit.specs += [(te - 0.32, asr["hi"]), (te, ("C", alvo)), (te + 0.28, asr["alt"]), (te + 0.6, asr["rest"])]
        jed.specs += [(te - 0.3, aj["rest"]), (te, aj["mid"]), (te + 0.5, aj["rest"])]
        gd.SWOOSH.append(swoosh(sit, te, te - 0.3)) if False else None

    efeitos = ""
    forca = ""
    # ---- poder do duelo
    if slot1 == "raio":
        t_l = 17.8
        jp = jed.pivot_w(t_l)
        reach = J["ctor"][5][1] * J["ctor"][2]
        tip = (jp[0] + reach * math.cos(math.radians(-80)), jp[1] + reach * math.sin(math.radians(-80)))
        jed.specs += [(16.6, aj["rest"]), (17.0, aj["hi"]), (20.4, aj["hi"])]
        sit.specs += [(16.7, asr["rest"]), (17.0, asr["alt"]), (20.7, asr["alt"]), (21.0, asr["rest"])]
        hand = (sit.x(t_l) - 52, GROUND - 118)
        body_y = (jed.x(t_l) - 6, GROUND - 52)
        efeitos += lightning(hand, [(tip, 2.8), (body_y, 1.9)], 17.0, 20.6, rng) + flicker(tip, 17.0, 20.6)
        efeitos += (f'<g opacity="0">{a_opacity([(16.8, 0), (17.0, 1), (20.6, 1), (20.8, 0)])}<g transform="translate({_f(hand[0])} {_f(hand[1])})">'
                    '<circle r="10" fill="#bfe8ff" opacity="0.55" filter="url(#bl)"/><circle r="5" fill="#fff"/></g></g>')
        alvo_e = (sit.x(21.0) - 10, GROUND - 115)
        jed.specs += [(20.6, aj["hi"]), (20.7, ("C", alvo_e)), (21.7, ("C", alvo_e)), (22.0, aj["rest"])]
        py2 = jed.pivot_w(20.7)
        u = math.atan2(alvo_e[1] - py2[1], alvo_e[0] - py2[0])
        tip2 = (py2[0] + reach * math.cos(u), py2[1] + reach * math.sin(u))
        efeitos += lightning(tip2, [(alvo_e, 2.6)], 20.7, 21.7, rng) + flicker(alvo_e, 20.7, 21.7)
        gd.SHOCK.append(shock(alvo_e, 20.8, "#ffd98a", 90))
    elif slot1 == "sufocar":
        t0, t1 = sufoca
        jed.specs += [(16.6, aj["rest"]), (17.2, -130), (20.3, -130), (20.5, aj["hi"]), (21.4, aj["lo"]), (22.0, aj["rest"])]
        sit.specs += [(16.7, asr["rest"]), (20.4, asr["rest"])]
        dv = -1
        ombro = (sit.x(t0 + 0.6) + dv * 18, GROUND - 0.9 * 128)
        pesc = (jed.x(t0 + 1.0) + 4, GROUND - 78 - 142)
        L = math.hypot(pesc[0] - ombro[0], pesc[1] - ombro[1])
        ang = -math.degrees(math.atan2(ombro[1] - pesc[1], abs(pesc[0] - ombro[0])))
        arm = (f'<rect x="0" y="-5" width="{_f(L - 14)}" height="10" rx="5" fill="#101018" stroke="#1c1c28"/>'
               f'<circle cx="{_f(L - 12)}" cy="0" r="6" fill="#0c0c12" stroke="#1c1c28"/>'
               f'<path d="M{_f(L - 8)} -5l9 -6M{_f(L - 6)} 0l12 0M{_f(L - 8)} 5l9 6" stroke="#0c0c12" stroke-width="2.4" stroke-linecap="round"/>')
        efeitos += (f'<g opacity="0">{a_opacity([(t0 + 0.3, 0), (t0 + 0.45, 1), (t1, 1), (t1 + 0.2, 0)])}'
                    f'<g transform="translate({_f(ombro[0])} {_f(ombro[1])}) scale({dv} 1)"><g>{gd.a_rotate([(t0 + 0.3, -4), (t0 + 0.9, ang), (t1, ang)], 0, 0)}{arm}</g></g></g>')
        efeitos += (f'<g opacity="0">{a_opacity([(t0 + 0.5, 0), (t0 + 0.9, 1), (t1, 1), (t1 + 0.15, 0)])}<g transform="translate({_f(pesc[0])} {_f(pesc[1])})">'
                    '<circle r="10" fill="none" stroke="#ff8a8a" stroke-width="2.4" filter="url(#bl)"><animate attributeName="r" values="8;26" dur="0.55s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.95;0" dur="0.55s" repeatCount="indefinite"/></circle>'
                    '<circle r="6" fill="#ffd0d0" opacity="0.55" filter="url(#bl)"/></g></g>')
        # Obi-Wan se solta e empurra Vader com a Forca
        efeitos += force_push((jed.x(20.5) + 40, GROUND - 100), 1, 20.5)
        alvo_v = (sit.x(21.0) - 10, GROUND - 110)
        gd.SHOCK.append(shock(alvo_v, 20.75, "#bfe8ff", 120))
        gd.IMPACTS.append((20.8, alvo_v, 1.4))

    # ---- choque de Forcas (25.0)
    cf = (850, GROUND - 95)
    jed.specs += [(24.6, aj["rest"]), (24.9, ("C", cf)), (25.6, ("C", cf)), (26.1, aj["rest"])]
    sit.specs += [(24.5, asr["rest"]), (24.9, ("C", cf)), (25.6, ("C", cf)), (26.1, asr["rest"])]
    gd.IMPACTS.append((25.35, cf, 2.0))
    forca += force_push((jed.x(25.0) + 40, GROUND - 78), 1, 25.0) + force_push((sit.x(25.0) - 50, GROUND - 120), -1, 25.0)
    gd.SHOCK.append(shock(cf, 25.35, "#ffffff", 210))
    gd.SHOCK.append(shock(cf, 25.45, cfg["impact"], 150))

    # ---- objetos arremessados pelo Sith
    sit.specs += [(26.6, asr["rest"]), (27.4, asr["rest"]), (28.0, asr["up"]), (32.9, asr["up"]), (33.5, asr["rest"])]
    jed.specs += [(26.6, aj["rest"]), (29.4, aj["rest"]), (29.7, aj["hi"]), (30.1, aj["mid"]), (30.4, aj["hi"])]
    ex_ = 1130
    obj = []
    rest = [(1050, 250), (1110, 255), (1170, 250), (1215, 258)]
    hover = [(1000, 92), (1085, 60), (1170, 78), (1235, 108)]
    ths = [29.9, 30.8, 31.7, 32.6]
    mf = cfg["objeto"]
    for k, th in enumerate(ths):
        t_throw = th - 0.55
        if k in (0, 2):
            alvo = (jed.x(th) + 4, GROUND - 40)
            obj.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo, meia=mf))
        elif k == 1:
            jp1 = jed.pivot_w(th)
            alvo = (jp1[0] + 72, jp1[1] - 8)
            jed.specs += [(30.4, aj["hi"]), (th, ("C", alvo)), (th + 0.3, aj["rest"])]
            obj.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo, cut=True, meia=mf))
            gd.IMPACTS.append((th, alvo, 1.6))
        else:
            jp3 = jed.pivot_w(th - 0.1)
            alvo = (jp3[0] + 88, GROUND - 76)
            dev = (sit.x(th + 0.6) - 40, GROUND - 120)
            jed.specs += [(32.2, aj["mid"]), (th - 0.1, aj["lo"]), (th + 0.5, aj["lo"]), (th + 0.8, aj["rest"])]
            obj.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo, devolve=dev, meia=mf))
            forca += force_push((jp3[0] + 30, GROUND - 76), 1, th - 0.05)
            forca += explosao(dev, th + 0.62, 40)
            gd.SHOCK.append(shock(dev, th + 0.62, cfg["impact"], 110))
            gd.IMPACTS.append((th + 0.62, dev, 1.3))
    ap = (ex_ - 62, GROUND - 185)
    aura = (f'<g opacity="0">{a_opacity([(27.6, 0), (28.0, 1), (33.4, 1), (33.7, 0)])}<g transform="translate({_f(ap[0])} {_f(ap[1])})">'
            f'<circle r="12" fill="none" stroke="{cfg["aura"]}" stroke-width="2.2" filter="url(#bl)"><animate attributeName="r" values="9;30" dur="0.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.95;0" dur="0.6s" repeatCount="indefinite"/></circle>'
            f'<circle r="7" fill="#fff" opacity="0.5" filter="url(#bl)"/></g></g>')

    # ---- choque final (49.6)
    jed.specs += [(47.4, aj["rest"]), (48.6, aj["mid"]), (49.1, aj["hi"])]
    sit.specs += [(47.5, asr["rest"]), (48.6, asr["hi"]), (49.1, asr["hi"])]
    cfn = clash(49.6, jed, sit, 2.4)
    jed.specs += [(50.3, aj["mid"]), (51.4, aj["rest"]), (53.6, aj["rest"]), (54.2, aj["hi"]), (55.6, aj["hi"]), (56.4, aj["rest"]), (60, aj["rest"])]
    sit.specs += [(50.4, asr["down"]), (51.6, asr["rest"]), (60, asr["rest"])]
    for dt, cor, r in ((0.05, "#ffffff", 260), (0.2, cfg["impact"], 200), (0.35, "#bfe8ff", 140)):
        gd.SHOCK.append(shock(cfn, 49.6 + dt, cor, r))
    forca += force_push((cfn[0] - 20, cfn[1]), -1, 49.65) + force_push((cfn[0] + 20, cfn[1]), 1, 49.65)

    for f, rest_a in ((jed, aj["rest"]), (sit, asr["rest"])):
        f.specs.append((0.0, rest_a))
        f.specs = sorted({round(t, 3): (t, sp) for t, sp in f.specs}.values(), key=lambda a: a[0])
        if f.specs[-1][0] < 59.5:
            f.specs.append((59.5, rest_a))
        f.resolve()

    # ---- efeitos por choque
    for t, xc, side_, big, yy, ey in c.beats:
        tipo, k, ult = c.style.get(round(t, 3), ("normal", 0, False))
        if tipo == "trv":
            continue
        gap = 0.12 if tipo == "raj" else 0.4
        if tipo != "raj" or k % 2 == 0:
            gd.SWOOSH.append(swoosh(jed, t, t - gap))
        if tipo != "raj" or k % 2 == 1:
            gd.SWOOSH.append(swoosh(sit, t, t - gap))
        if tipo != "raj" or k == 0:
            if yy == 0:
                gd.add_dust(jed.x(t), t + 0.04)
            if ey == 0:
                gd.add_dust(sit.x(t), t + 0.04)
    for te, sd, _, _ in getattr(c, "esqs", []):
        gd.SWOOSH.append(swoosh(sit, te, te - 0.3))
    for tp, xc_, sd in getattr(c, "apart", []):
        mid = (xc_, GROUND - 100)
        gd.SHOCK.append(shock(mid, tp, "#ffffff", 170))
        gd.SHOCK.append(shock(mid, tp + 0.12, cfg["impact"], 120))
        gd.IMPACTS.append((tp, mid, 1.5))
        gd.add_dust(jed.x(tp + 0.55), tp + 0.55)
        gd.add_dust(sit.x(tp + 0.55), tp + 0.55)
    for x, t in [(470, 51.2), (1230, 51.4), (730, 32.1), (650, 30.3), (700, 16.6), (1165, 33.9)]:
        gd.add_dust(x, t)

    sparks = "".join(spark(cc, tt, bg) for tt, cc, bg in gd.IMPACTS)
    bursts = "".join(burst(cc, tt, bg, random.Random(int(tt * 100))) for tt, cc, bg in gd.IMPACTS)
    lights = "".join(
        f'<g transform="translate({_f(cc[0])} {_f(cc[1])})" opacity="0">{a_opacity([(tt - 0.03, 0), (tt, 0.30 * min(bg, 1.5)), (tt + 0.4, 0)])}<ellipse rx="{_f(95 * bg + 40)}" ry="{_f(62 * bg + 28)}" fill="url(#hitL)"/></g>'
        for tt, cc, bg in gd.IMPACTS)

    glow_s = S["glow"](sit.alpha, twirls) if twirls else S["glow"](sit.alpha)
    bodies = [jed.render(J["body"](jed.alpha), J["glow"](jed.alpha), J["rim"], J["pool"], names[cfg["jk"]], J["lab"]),
              sit.render(S["body"](sit.alpha), glow_s, S["rim"], S["pool"], names[cfg["sk"]], S["lab"])]

    # ---- camera
    def meio(t):
        yx, ex = jed.x(t), sit.x(t)
        return ((yx + ex) / 2, 192), abs(ex - yx)

    ev = []
    if slot1 == "raio":
        ev.append((16.6, 22.2, [(16.7, 1.2, meio(16.8)[0]), (17.1, 1.55, ((jed.x(17.5) + sit.x(17.5)) / 2, 175)),
                                (20.5, 1.55, ((jed.x(17.5) + sit.x(17.5)) / 2, 175)), (20.75, 2.0, (jed.x(20.7) + 160, 160)),
                                (21.7, 1.6, (sit.x(21.4) - 60, 185)), (22.1, 1.3, meio(22.1)[0])]))
    elif slot1 == "sufocar":
        ev.append((16.6, 22.2, [(16.7, 1.2, meio(16.8)[0]), (17.0, 1.45, (830, 112)), (19.9, 1.45, (830, 112)),
                                (20.4, 1.9, (jed.x(20.6) + 60, 175)), (21.5, 1.5, meio(21.5)[0]), (22.1, 1.3, meio(22.1)[0])]))
    ev.append((24.1, 26.8, [(24.2, 1.3, cf), (24.9, 1.9, cf), (25.8, 1.9, cf), (26.3, 1.2, cf)]))
    ev.append((27.0, 34.0, [(27.1, 0.95, (860, 170)), (29.2, 1.0, (860, 175)), (30.45, 1.5, (jed.x(30.8) + 90, 200)),
                            (31.2, 1.0, (880, 180)), (32.25, 1.5, (jed.x(32.6) + 120, 190)), (33.1, 1.7, (sit.x(33.2) - 40, 170)),
                            (33.8, 1.1, (880, 190))]))
    ev.append((47.2, 52.4, [(47.3, 1.25, meio(47.4)[0]), (48.9, 1.6, (cfn[0], 192)), (49.2, 2.0, cfn), (50.3, 2.3, cfn),
                            (50.5, 1.0, (800, 175)), (51.2, 0.85, (850, 190)), (52.2, 0.85, (850, 190))]))
    quadros = [(0.0, 0.8, (620, 185)), (2.5, 0.9, (560, 190)), (5.0, 1.05, (700, 190)), (6.0, 1.2, meio(6.0)[0])]
    t = 6.4
    shots_t = []
    while t < 58.0:
        in_ev = next((e for e in ev if e[0] - 0.3 <= t <= e[1] + 0.3), None)
        if in_ev:
            t = in_ev[1] + 0.35
            continue
        prox = [b for b in c.beats if t + 0.7 <= b[0] <= t + 1.7 and b[3] >= 1.2 and b[0] > t]
        if prox:
            tb, xc_, side_, bg, yy, ey = prox[0]
            cb = next(cc for tt, cc, _ in gd.IMPACTS if abs(tt - tb) < 1e-6)
            zoom = 1.9 + 0.2 * min(bg, 1.5)
            quadros += [(tb - 0.7, 1.3, meio(tb - 0.7)[0]), (tb - 0.12, zoom, cb), (tb + 0.5, zoom, cb)]
            shots_t.append((tb, bg))
            t = tb + 0.9
        else:
            fx, sep = meio(t)
            quadros.append((t, min(1.5, max(0.85, 760 / (sep + 340))), fx))
            t += 0.9
    for l0, l1 in c.locks:
        cl = next(cc for tt, cc, _ in gd.IMPACTS if abs(tt - l0) < 1e-6)
        quadros.append((l1 + 0.1, 2.0, cl))
    for e in ev:
        quadros += [(a, S_, f) for a, S_, f in e[2]]
    quadros += [(56.0, 0.9, (850, 190)), (58.2, 0.8, (620, 185)), (60.0, 0.8, (620, 185))]
    quadros.sort(key=lambda q: q[0])
    cam = []
    for tt, Sz, f in quadros:
        x, y = clamp_focus(Sz, *f)
        cam.append((tt, Sz, x, y))
    for i in range(1, len(cam)):
        if cam[i][0] <= cam[i - 1][0] + 0.02:
            cam[i] = (cam[i - 1][0] + 0.03,) + cam[i][1:]
    cam = [q for q in cam if q[0] <= 60.0]
    if cam[-1][0] < 60.0:
        cam.append((60.0,) + cam[0][1:])
    cam[0] = (0.0,) + cam[0][1:]
    cam[-1] = (60.0, cam[0][1], cam[0][2], cam[0][3])

    far, mid_, piso, fore = cenario(cfg["env"], cfg["seed"])
    big_hits = [(tt, bg) for tt, cc, bg in gd.IMPACTS if bg >= 1.2]
    flashes = [(tt, 0.04 + 0.03 * bg) for tt, cc, bg in gd.IMPACTS if bg >= 1.3]
    streaks = "".join(
        f'<rect x="0" y="183" width="{W}" height="6" fill="url(#flare)" opacity="0">{a24([(tt - 0.03, 0), (tt, 0.9), (tt + 0.35, 0)])}</rect>'
        for tt, bg in shots_t if bg >= 1.0)
    glows = ('<ellipse cx="700" cy="262" rx="190" ry="85" fill="url(#glowL)"/><ellipse cx="1000" cy="262" rx="190" ry="85" fill="url(#glowR)"/>')
    main = (f'{piso}{glows}{lights}{"".join(bodies)}{efeitos}{forca}{aura}{"".join(obj)}{"".join(gd.SWOOSH)}{"".join(gd.DUSTS)}'
            f'{"".join(gd.SHOCK)}{sparks}{bursts}')
    legenda = text_path(GOTHIC, f"{names[cfg['jk']]}  ×  {names[cfg['sk']]}", 17, 4, 450, 330, YELLOW, "middle")
    titulo = f'<g opacity="0">{a24([(1.0, 0), (1.8, 1), (4.2, 1), (5.2, 0)])}{legenda}</g>'
    climax = (f'<circle cx="450" cy="186" r="40" fill="none" stroke="#fff" stroke-width="5" opacity="0">'
              f'{a24([(49.6, 0), (49.65, 0.95), (50.3, 0)])}<animate attributeName="r" values="40;40;760" keyTimes="0;{_f(49.65 / 60, 4)};{_f(50.3 / 60, 4)}" dur="60s" repeatCount="indefinite"/></circle>'
              f'<rect width="{W}" height="{H}" fill="#fff" opacity="0">{a24([(49.6, 0), (49.67, 0.5), (50.1, 0)])}</rect>')
    alt = T["alt_duel"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}">
<title>{alt}</title>
<defs>{gd.DEFS_OLD}
{gd.EXTRA_DEFS}</defs>
<g clip-path="url(#cpD)">
<rect width="{W}" height="{H}" fill="url(#bgD)"/>
<g>{a_translate(shake_frames(big_hits))}
{cam_layer(0.25, cam, far)}
{cam_layer(0.6, cam, mid_)}
{cam_layer(1.0, cam, main)}
{cam_layer(1.3, cam, fore)}
</g>
{titulo}
{streaks}
{climax}
<rect width="{W}" height="{H}" fill="#0a2a6a" opacity="0.05"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/>
<rect width="{W}" height="{H}" fill="#fff" opacity="0">{a_opacity(flash_frames(flashes))}</rect>
<rect width="{W}" height="{H}" filter="url(#grain)" opacity="0.035"/>
<rect width="{W}" height="22" fill="#000"/><rect y="{H - 22}" width="{W}" height="22" fill="#000"/>
<rect width="{W}" height="{H}" fill="#000" opacity="1">{a24([(0, 1), (0.9, 0), (57.6, 0), (58.7, 1)])}</rect>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="{YELLOW}" stroke-opacity="0.45"/>
</svg>
"""
    (OUT / f"_{cfg['slug']}_parte.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    for cfg in (OBI, MACE, ANAKIN):
        construir(cfg)
        print(cfg["slug"], (OUT / f"_{cfg['slug']}_parte.svg").stat().st_size // 1024, "KB")
