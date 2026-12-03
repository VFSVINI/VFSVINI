"""Gera assets/senado.svg: 60 s ininterruptos de Yoda contra o Imperador, inspirados no duelo do Senado.

Reaproveita o motor de gen_duel (Fighter, corpos, efeitos, camera) com o ciclo estendido para 60 s.
Roteiro: entrada, troca de golpes, Raio da Forca absorvido e devolvido, choque de Forcas, cadeiras do
Senado arremessadas, nova troca de golpes e o choque final que lanca os dois para longe.
Sem dialogo; inspirado no filme. Personagens pertencem a Lucasfilm/Disney.
"""
import math
import random

import gen_duel as gd
from gen_duel import (GROUND, H, W, YELLOW, Fighter, _f, a24, a_opacity, a_scale, a_translate, burst, cam_layer,
                      clamp_focus, embers, flash_frames, glow_emperor, glow_yoda, body_emperor, body_yoda,
                      lightning, flicker, force_push, shake_frames, shock, spark, swoosh, explosao, clash)
from fontkit import GOTHIC, text_path
from gen_static import OUT, starfield
from texts import T

DURS = 60.0
gd.DUR = DURS
gd.DUR_CAM = DURS
gd.WORLD_W = 1500
WORLD = gd.WORLD_W
G_X = 118          # separacao horizontal entre os ombros nos choques


def lados(side, xc, yy, ey):
    """Posicoes (x do Yoda, x do Imperador) para um choque com `side` (+1: Yoda a esquerda do Imperador)."""
    py = xc - side * G_X / 2
    pe = xc + side * G_X / 2
    return py - side * 12, pe + side * 24


class Cena:
    def __init__(self):
        self.yp, self.ep = [], []          # (t, x, y)
        self.yf, self.ef = [(0, 1)], [(0, -1)]
        self.yfl, self.efl = [(0, 0)], [(0, 0)]
        self.ycum = self.ecum = 0
        self.beats = []                    # (t, xc, side, big, yy, ey)

    def flip(self, which, t0, t1, delta):
        if which == "y":
            self.yfl += [(t0, self.ycum), (t1, self.ycum + delta)]
            self.ycum += delta
        else:
            self.efl += [(t0, self.ecum), (t1, self.ecum + delta)]
            self.ecum += delta


def grupo(c, beats, side0):
    """Registra uma sequencia de choques com saltos entre eles e troca de lado quando o `side` muda."""
    prev = None
    side_prev = side0
    for i, (t, xc, side, big, yy, ey) in enumerate(beats):
        yx, ex = lados(side, xc, yy, ey)
        if prev is not None:
            pt, pyx, pex, pyy, pey = prev
            gap = t - pt
            tm = pt + gap * 0.5
            if gap >= 1.0:
                troca = side != side_prev
                ly = -115 if troca else -55
                le = -70 if troca else (-30 if i % 2 else -10)
                c.yp.append((tm, (pyx + yx) / 2, ly))
                c.ep.append((tm, (pex + ex) / 2, le))
            if side != side_prev:
                c.yf.append((tm, side))
                c.ef.append((tm, -side))
                d = 360 if yx > pyx else -360
                c.flip("y", pt + 0.2, t - 0.15, d)
                c.flip("e", pt + 0.25, t - 0.2, -d)
        c.yp.append((t, yx, yy))
        c.ep.append((t, ex, ey))
        c.beats.append((t, xc, side, big, yy, ey))
        prev = (t, yx, ex, yy, ey)
        side_prev = side
    return side_prev


# ====================================================================== cadeiras do Senado
def _meia(lado):
    s = 1 if lado > 0 else -1
    return (f'<path d="M0 -17C{s * 22} -17 {s * 36} -11 {s * 36} -3L{s * 29} 9C{s * 20} 13 {s * 8} 13 0 13Z" fill="#202c52" stroke="#4a63a8" stroke-opacity="0.8"/>'
            f'<rect x="{0 if s > 0 else -30}" y="-5" width="30" height="3.4" rx="1.7" fill="#7fdcff" opacity="0.85"/>')


def cadeira(t_in, t_hover, t_throw, th, p0, ph, alvo, cut=False, devolve=None):
    """Cadeira flutuante: sobe do fosso, paira, e e arremessada contra `alvo` (chega em th).
    cut: no impacto as duas metades se separam. devolve: ponto para onde volta, empurrada de volta."""
    path = [(t_in, p0[0], p0[1]), (t_hover, ph[0], ph[1])]
    t = t_hover
    while t < t_throw - 0.15:
        t += 0.35
        path.append((min(t, t_throw - 0.1), ph[0] + 4 * (1 if int(t * 5) % 2 else -1), ph[1] + 5 * (1 if int(t * 3) % 2 else -1)))
    path.append((t_throw, ph[0], ph[1]))
    path.append((th, alvo[0], alvo[1]))
    fim_t = th + 0.6
    if devolve:
        path.append((th + 0.62, devolve[0], devolve[1]))
        fim_t = th + 0.62
    elif not cut:
        sx = alvo[0] - ph[0]
        path.append((th + 0.55, alvo[0] + sx * 0.6, alvo[1] + 30))
        fim_t = th + 0.55
    spin = [(t_in, 0), (t_throw, 80), (th, 540)] + ([(fim_t, -200)] if devolve else [(fim_t, 760)])
    op = [(t_in - 0.01, 0), (t_in + 0.4, 1), (fim_t - 0.08, 1), (fim_t, 0)]
    dxm = 46
    esq = a_translate([(0, 0, 0), (th, 0, 0), (th + 0.55, -dxm, -26 if cut else 0)])
    dir_ = a_translate([(0, 0, 0), (th, 0, 0), (th + 0.55, dxm, 30 if cut else 0)])
    if not cut:
        esq = dir_ = ""
    return (f'<g opacity="0">{a_opacity(op)}<g>{a_translate(path)}<g>{gd.a_rotate(spin, 0, 0)}'
            f'<g>{esq}{_meia(-1)}</g><g>{dir_}{_meia(1)}</g></g></g></g>')


# ====================================================================== cenario do Senado
def cenario():
    rng = random.Random(61)
    far = ""
    for k in range(3):
        far += f'<g transform="translate({k * 900 - 100} 0)">{starfield(random.Random(70 + k), 70)}</g>'
    far += ('<g opacity="0.9"><circle cx="700" cy="70" r="150" fill="url(#planetaG)"/>'
            '<circle cx="700" cy="70" r="150" fill="none" stroke="#6aa8ff" stroke-opacity="0.4" stroke-width="2"/></g>')
    # cidade ao fundo: torres com janelas acesas
    x = -60
    while x < WORLD + 60:
        w_ = rng.randint(26, 52)
        h_ = rng.randint(70, 175)
        far += f'<rect x="{x}" y="{GROUND - h_}" width="{w_}" height="{h_}" fill="#0a1226" opacity="0.95"/>'
        for _ in range(w_ // 7):
            far += f'<rect x="{x + rng.randint(2, w_ - 5)}" y="{GROUND - rng.randint(8, h_ - 4)}" width="2.2" height="3" fill="#ffd98a" opacity="{rng.uniform(0.3, 0.9):.2f}"/>'
        x += w_ + rng.randint(2, 12)
    mid = ""
    x = -40
    while x < WORLD + 40:
        y = rng.randint(30, 80)
        w_ = rng.choice([24, 28, 34, 40])
        mid += f'<rect x="{x}" y="{y}" width="{w_}" height="{GROUND - y}" fill="url(#colG)" opacity="0.94"/>'
        mid += f'<rect x="{x + w_ / 2 - 1}" y="{y + 12}" width="2" height="{GROUND - y - 40}" fill="#4bd5ee" opacity="0.22"/>'
        x += rng.randint(120, 170)
    for sx, cor in ((300, "shaftB"), (760, "shaftR"), (1180, "shaftB")):
        mid += f'<polygon points="{sx},0 {sx + 70},0 {sx + 190},{GROUND} {sx - 90},{GROUND}" fill="url(#{cor})"/>'
    mid += f'<rect x="-40" y="150" width="{WORLD + 80}" height="140" fill="url(#fogG)"/>'
    mid += f'<rect x="-40" y="{GROUND + 1}" width="{WORLD + 80}" height="2" fill="url(#floorD)"/>'
    mid += embers(random.Random(8), 30, 1.0, width=WORLD)
    piso = (f'<rect x="-200" y="{GROUND + 1}" width="{WORLD + 400}" height="700" fill="url(#pisoG)"/>'
            + "".join(f'<line x1="-200" y1="{GROUND + dy}" x2="{WORLD + 200}" y2="{GROUND + dy}" stroke="#4bd5ee" stroke-opacity="{op}" stroke-width="1"/>'
                      for dy, op in ((10, 0.22), (26, 0.16), (52, 0.11), (96, 0.07), (170, 0.045), (300, 0.025))))
    # fosso central do Senado: anel de luz no chao
    piso += f'<ellipse cx="{WORLD // 2}" cy="{GROUND + 6}" rx="420" ry="8" fill="none" stroke="#ffe81f" stroke-opacity="0.22" stroke-width="2"/>'
    fore = ""
    fr = random.Random(17)
    for xf in (-90, WORLD + 10):
        fore += f'<rect x="{xf}" y="{fr.randint(10, 46)}" width="{fr.randint(70, 100)}" height="340" fill="#04060d" opacity="0.92" filter="url(#bl)"/>'
    fore += f'<rect x="-60" y="300" width="{WORLD + 120}" height="80" fill="#03050a" opacity="0.55" filter="url(#bl)"/>'
    fore += embers(random.Random(9), 18, 2.0, blur=True, width=WORLD)
    return far, mid, piso, fore


def build():
    rng = random.Random(33)
    names = T["duel_names"]
    gd.IMPACTS.clear(), gd.DUSTS.clear(), gd.SWOOSH.clear(), gd.SHOCK.clear(), gd.DUST_EVENTS.clear(), gd.SHOCK_EVENTS.clear()
    c = Cena()

    # ------------------------------------------------ posicoes
    # ato 0: Yoda entra caminhando pela esquerda, o Imperador espera
    y1, e1 = lados(1, 780, 0, 0)
    c.yp += [(0, 250, 0), (1.4, 250, 0)]
    xw = 250
    t = 1.4
    while t < 5.6:
        t += 0.45
        xw += (y1 - 250) * 0.45 / 4.4
        c.yp.append((t, xw, -5 if int(t * 10) % 2 else 0))
    c.yp.append((6.0, y1 - 20, 0))
    c.ep += [(0, 1000, 0), (4.8, 1000, 0), (5.8, 1000, -6), (6.1, e1 + 40, 0)]
    # ato 1: troca de golpes
    B1 = [(6.6, 780, 1, 1.0, 0, 0), (7.7, 800, 1, 1.0, 0, 0), (8.8, 860, -1, 1.2, -80, -30), (10.0, 830, -1, 1.0, 0, 0),
          (11.1, 780, 1, 1.3, -70, -20), (12.2, 820, 1, 1.0, 0, 0), (13.2, 880, -1, 1.5, -100, -60),
          (14.4, 900, -1, 1.0, 0, 0), (15.4, 860, 1, 1.5, -90, -50)]
    side = grupo(c, B1, 1)
    assert side == 1
    # ato 2: Raio da Forca (17.0 a 20.6) absorvido pelo sabre e devolvido
    c.yp += [(15.9, 740, 0), (16.6, 700, 0), (21.0, 700, 0), (21.8, 700, 0)]
    c.ep += [(15.9, 960, -30), (16.5, 1000, 0), (20.6, 1000, 0), (21.2, 1070, -22), (21.6, 1090, 0), (22.0, 1090, 0)]
    # ato 2b: Yoda salta sobre o Imperador
    grupo(c, [(22.7, 1010, 1, 1.5, -60, -20)], 1)
    c.yp.insert(len(c.yp) - 1, (22.25, 840, -100))
    # ato 3: choque de Forcas (25.0)
    c.yp += [(23.4, 700, 0), (24.4, 640, 0), (25.0, 640, 0), (25.45, 590, 0), (26.6, 560, 0)]
    c.ep += [(23.6, 1060, 0), (24.4, 1060, 0), (25.0, 1060, 0), (25.45, 1110, 0), (26.6, 1130, 0)]
    # ato 4: cadeiras do Senado (29.9, 30.8, 31.7, 32.6)
    c.yp += [(28.6, 560, 0), (29.45, 590, 0), (29.9, 620, -105), (30.3, 650, 0), (31.0, 650, 0),
             (31.7, 700, -110), (32.1, 730, 0), (33.3, 730, 0), (34.3, 760, 0)]
    c.ep += [(33.2, 1130, 0), (33.5, 1165, -22), (33.9, 1165, 0), (34.6, 1060, 0)]
    c.flip("y", 31.2, 32.0, 360)
    # ato 5: segunda troca de golpes
    B2 = [(35.0, 900, 1, 1.0, -50, -20), (36.0, 940, 1, 1.0, 0, 0), (37.2, 880, -1, 1.3, -90, -40),
          (38.4, 840, -1, 1.0, 0, 0), (39.4, 900, 1, 1.5, -80, -30), (40.6, 960, 1, 1.0, 0, 0),
          (41.8, 900, -1, 1.3, -100, -50), (43.0, 860, -1, 1.0, 0, 0), (44.2, 820, 1, 1.5, -90, -40),
          (45.4, 860, 1, 1.0, 0, 0), (46.6, 900, -1, 1.5, -110, -70)]
    # o grupo parte do lado +1 (posicao do fim do ato 4)
    side = grupo(c, B2, 1)
    assert side == -1
    # ato 6: ultimo choque (49.6) e a queda
    c.yp += [(47.0, 850, -110), (47.6, 720, 0), (48.4, 700, 0), (49.0, 740, -60)]
    c.ep += [(47.0, 880, -50), (47.5, 900, 0), (48.4, 1050, 0), (49.0, 990, -40)]
    c.yf.append((47.0, 1))
    c.ef.append((47.0, -1))
    c.flip("y", 46.8, 47.5, -360)
    c.flip("e", 46.9, 47.6, 360)
    grupo(c, [(49.6, 850, 1, 2.4, -100, -60)], 1)
    c.yp += [(50.4, 560, -150), (51.2, 470, 0), (52.4, 520, 0), (58.0, 520, 0), (59.2, 250, 0)]
    c.ep += [(50.5, 1140, -110), (51.4, 1230, 0), (52.6, 1190, 0), (58.0, 1190, 0), (59.2, 1000, 0)]
    c.flip("y", 49.7, 51.0, -720)
    c.flip("e", 49.7, 50.8, 360)
    c.yf.append((59.0, 1))
    c.ef.append((59.0, -1))
    c.yfl += [(58.4, c.ycum), (59.1, 0)]
    c.efl += [(58.4, c.ecum), (59.1, 0)]

    for lst in (c.yp, c.ep, c.yf, c.ef, c.yfl, c.efl):
        lst.sort(key=lambda a: a[0])
    # remove tempos duplicados em listas de posicao (mantem o ultimo)
    def dedup(lst):
        out = {}
        for it in lst:
            out[round(it[0], 3)] = it
        return [out[k] for k in sorted(out)]
    c.yp, c.ep = dedup(c.yp), dedup(c.ep)

    yoda = Fighter("Yoda", 250, 1.0, +1, (12, -46), (40, 98), -45, "#4cff4c", pos=c.yp, face=c.yf, flip=c.yfl)
    emp = Fighter("Imperador", 1000, 1.0, -1, (-24, -130), (44, 114), -85, "#ff4a4a", pos=c.ep, face=c.ef, flip=c.efl,
                  pivot2=(-16, -124))

    # ------------------------------------------------ bracos
    yoda.specs += [(0, -25), (5.4, -25), (6.0, -60)]
    emp.specs += [(0, 35), (5.8, 35)]
    ultimo = 0.0
    for (t, xc, side_, big, yy, ey) in c.beats:
        prep = t - 0.34
        rest = t + 0.32
        yoda.specs += [(prep, -80), (rest, -25)]
        emp.specs += [(prep, 10), (rest, 35)]
    for (t, xc, side_, big, yy, ey) in c.beats:
        clash(t, yoda, emp, big)

    # Raio da Forca (17.0 a 20.6)
    t_l = 17.8
    yp_ = yoda.pivot_w(t_l)
    tip = (yp_[0] + 98 * math.cos(math.radians(-80)), yp_[1] + 98 * math.sin(math.radians(-80)))
    th2 = emp.theta_to(t_l, tip, which=2)
    emp.specs2 += [(0, 90), (16.7, 90), (17.0, th2), (17.3, th2 + 3), (17.6, th2 - 3), (17.9, th2 + 3), (18.2, th2 - 3),
                   (18.5, th2 + 3), (18.8, th2 - 3), (19.1, th2 + 3), (19.4, th2 - 3), (19.7, th2 + 3), (20.0, th2 - 3),
                   (20.3, th2), (20.6, th2), (20.9, 90)]
    yoda.specs += [(16.6, -25), (17.0, -80), (20.4, -80)]
    emp.specs += [(16.7, 35), (17.0, 15), (20.7, 15), (21.0, 35)]
    fp = emp.pivot_w(t_l, which=2)
    ang = math.atan2(tip[1] - fp[1], tip[0] - fp[0])
    hand = (fp[0] + 32 * math.cos(ang), fp[1] + 32 * math.sin(ang))
    body_y = (yoda.x(t_l) - 6, GROUND - 52)
    raios = lightning(hand, [(tip, 2.8), (body_y, 1.9)], 17.0, 20.6, rng) + flicker(tip, 17.0, 20.6)
    # devolve o raio (20.7 a 21.7): do sabre do Yoda ao peito do Imperador
    alvo_e = (emp.x(21.0) - 10, GROUND - 115)
    yoda.specs += [(20.6, -80), (20.7, ("C", alvo_e)), (21.7, ("C", alvo_e)), (22.0, -25)]
    py2 = yoda.pivot_w(20.7)
    u = math.atan2(alvo_e[1] - py2[1], alvo_e[0] - py2[0])
    tip2 = (py2[0] + 98 * math.cos(u), py2[1] + 98 * math.sin(u))
    raios += lightning(tip2, [(alvo_e, 2.6)], 20.7, 21.7, rng) + flicker(alvo_e, 20.7, 21.7)
    gd.SHOCK.append(shock((alvo_e[0], alvo_e[1]), 20.8, "#ffd98a", 90))

    # choque de Forcas (25.0)
    cf = (850, GROUND - 95)
    yoda.specs += [(24.6, -25), (24.9, ("C", cf)), (25.6, ("C", cf)), (26.1, -25)]
    emp.specs2 += [(24.5, 90), (24.9, emp.theta_to(25.0, cf, 2)), (25.6, emp.theta_to(25.0, cf, 2)), (26.1, 90)]
    emp.specs += [(24.5, 35), (25.0, 15), (25.6, 15), (26.1, 35)]
    gd.IMPACTS.append((25.35, cf, 2.0))
    forca = force_push((yoda.x(25.0) + 40, GROUND - 78), 1, 25.0) + force_push((emp.x(25.0) - 50, GROUND - 120), -1, 25.0)
    gd.SHOCK.append(shock(cf, 25.35, "#ffffff", 210))
    gd.SHOCK.append(shock(cf, 25.45, "#bfe8ff", 150))

    # cadeiras (th = 29.9, 30.8, 31.7, 32.6)
    emp.specs2 += [(26.1, 90), (27.2, 90), (27.9, -85), (33.2, -85), (33.7, 90)]
    emp.specs += [(26.6, 35), (27.4, 35), (28.0, -62), (32.9, -62), (33.5, 35)]
    yoda.specs += [(26.6, -25), (29.4, -25), (29.7, -85), (30.1, -30), (30.4, -75)]
    ex_ = 1130
    cad = []
    rest = [(1050, 250), (1110, 255), (1170, 250), (1215, 258)]
    hover = [(1000, 92), (1085, 60), (1170, 78), (1235, 108)]
    ths = [29.9, 30.8, 31.7, 32.6]
    for k, th in enumerate(ths):
        t_throw = th - 0.55
        if k == 0:
            alvo = (yoda.x(th) + 4, GROUND - 40)
            cad.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo))
        elif k == 1:
            yp1 = yoda.pivot_w(th)
            alvo = (yp1[0] + 72, yp1[1] - 8)
            yoda.specs += [(30.4, -75), (th, ("C", alvo)), (th + 0.3, -25)]
            cad.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo, cut=True))
            gd.IMPACTS.append((th, alvo, 1.6))
        elif k == 2:
            alvo = (yoda.x(th) + 4, GROUND - 40)
            cad.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo))
        else:
            yp3 = yoda.pivot_w(th - 0.1)
            alvo = (yp3[0] + 88, GROUND - 76)
            dev = (emp.x(th + 0.6) - 40, GROUND - 120)
            yoda.specs += [(32.2, -60), (th - 0.1, -4), (th + 0.5, -4), (th + 0.8, -25)]
            cad.append(cadeira(27.3 + 0.15 * k, 28.6, t_throw, th, rest[k], hover[k], alvo, devolve=dev))
            forca += force_push((yp3[0] + 30, GROUND - 76), 1, th - 0.05)
            forca += explosao(dev, th + 0.62, 40)
            gd.SHOCK.append(shock(dev, th + 0.62, "#ffd98a", 110))
            gd.IMPACTS.append((th + 0.62, dev, 1.3))
    aura = ""
    for t0, t1 in ((27.6, 33.4),):
        ap = (ex_ - 62, GROUND - 205)
        aura += (f'<g opacity="0">{a_opacity([(t0, 0), (t0 + 0.4, 1), (t1, 1), (t1 + 0.3, 0)])}<g transform="translate({_f(ap[0])} {_f(ap[1])})">'
                 '<circle r="12" fill="none" stroke="#c9a0ff" stroke-width="2.2" filter="url(#bl)"><animate attributeName="r" values="9;30" dur="0.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.95;0" dur="0.6s" repeatCount="indefinite"/></circle>'
                 '<circle r="7" fill="#e6d0ff" opacity="0.6" filter="url(#bl)"/></g></g>')

    # choque final (49.6)
    yoda.specs += [(47.4, -25), (48.6, -70), (49.1, -80)]
    emp.specs += [(47.5, 35), (48.6, 10), (49.1, 10)]
    cfn = clash(49.6, yoda, emp, 2.4)
    yoda.specs += [(50.3, -50), (51.4, -25), (53.6, -25), (54.2, -90), (55.6, -90), (56.4, -25), (60, -25)]
    emp.specs += [(50.4, 60), (51.6, 35), (60, 35)]
    gd.SHOCK.append(shock(cfn, 49.65, "#ffffff", 260))
    gd.SHOCK.append(shock(cfn, 49.8, "#ffd98a", 200))
    gd.SHOCK.append(shock(cfn, 49.95, "#bfe8ff", 140))
    forca += force_push((cfn[0] - 20, cfn[1]), -1, 49.65) + force_push((cfn[0] + 20, cfn[1]), 1, 49.65)

    emp.specs2 += [(60, 90)]
    # garante que specs/specs2 terminem no repouso
    yoda.specs.append((0.0, -25))
    emp.specs.append((0.0, 35))
    # dedup de specs por tempo (ultimo ganha) e fecha no tempo 60
    for f in (yoda, emp):
        for nome in ("specs", "specs2"):
            lst = getattr(f, nome)
            d = {}
            for tt, sp in lst:
                d[round(tt, 3)] = (tt, sp)
            lst2 = [d[k] for k in sorted(d)]
            setattr(f, nome, lst2)
    yoda.specs.append((59.5, -25)) if yoda.specs[-1][0] < 59.5 else None
    emp.specs.append((59.5, 35)) if emp.specs[-1][0] < 59.5 else None
    yoda.specs = sorted({round(t, 3): (t, s) for t, s in yoda.specs}.values(), key=lambda a: a[0])
    emp.specs = sorted({round(t, 3): (t, s) for t, s in emp.specs}.values(), key=lambda a: a[0])
    yoda.resolve()
    emp.resolve()

    # ------------------------------------------------ efeitos por choque
    for t, xc, side_, big, yy, ey in c.beats:
        gd.SWOOSH.append(swoosh(yoda, t, t - 0.4))
        gd.SWOOSH.append(swoosh(emp, t, t - 0.4))
        if yy == 0:
            gd.add_dust(yoda.x(t), t + 0.04)
        if ey == 0:
            gd.add_dust(emp.x(t), t + 0.04)
    for x, t in [(470, 51.2), (1230, 51.4), (730, 32.1), (650, 30.3), (1090, 21.6), (700, 16.6), (1165, 33.9)]:
        gd.add_dust(x, t)

    sparks = "".join(spark(cc, tt, bg) for tt, cc, bg in gd.IMPACTS)
    bursts = "".join(burst(cc, tt, bg, random.Random(int(tt * 100))) for tt, cc, bg in gd.IMPACTS)
    lights = "".join(
        f'<g transform="translate({_f(cc[0])} {_f(cc[1])})" opacity="0">{a_opacity([(tt - 0.03, 0), (tt, 0.30 * min(bg, 1.5)), (tt + 0.4, 0)])}<ellipse rx="{_f(95 * bg + 40)}" ry="{_f(62 * bg + 28)}" fill="url(#hitL)"/></g>'
        for tt, cc, bg in gd.IMPACTS)

    bodies = [yoda.render(body_yoda(yoda.alpha), glow_yoda(yoda.alpha), "rimGreen", "#4cff4c", names["yoda"], "#8FE08A"),
              emp.render(body_emperor(emp.alpha, emp.alpha2), glow_emperor(emp.alpha), "rimRed", "#ff3a3a", names["emp"], "#FF5A5A")]

    # ------------------------------------------------ camera
    def meio(t):
        yx, ex = yoda.x(t), emp.x(t)
        return ((yx + ex) / 2, 192), abs(ex - yx)

    ev = []   # janelas obrigatorias: (t0, t1, quadros)
    ev.append((16.6, 22.2, [(16.7, 1.2, meio(16.8)[0]), (17.1, 1.55, ((yoda.x(17.5) + emp.x(17.5)) / 2, 175)),
                            (20.5, 1.55, ((yoda.x(17.5) + emp.x(17.5)) / 2, 175)), (20.75, 2.0, (yoda.x(20.7) + 160, 160)),
                            (21.7, 1.6, (emp.x(21.4) - 60, 185)), (22.1, 1.3, meio(22.1)[0])]))
    ev.append((24.1, 26.8, [(24.2, 1.3, cf), (24.9, 1.9, cf), (25.8, 1.9, cf), (26.3, 1.2, cf)]))
    ev.append((27.0, 34.0, [(27.1, 0.95, (860, 170)), (29.2, 1.0, (860, 175)), (30.45, 1.5, (yoda.x(30.8) + 90, 200)),
                            (31.2, 1.0, (880, 180)), (32.25, 1.5, (yoda.x(32.6) + 120, 190)), (33.1, 1.7, (emp.x(33.2) - 40, 170)),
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
        # proximo choque forte dentro de 1.7 s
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
    for e in ev:
        quadros += [(a, S, f) for a, S, f in e[2]]
    quadros += [(56.0, 0.9, (850, 190)), (58.2, 0.8, (620, 185)), (60.0, 0.8, (620, 185))]
    quadros.sort(key=lambda q: q[0])
    cam = []
    for tt, S, f in quadros:
        x, y = clamp_focus(S, *f)
        cam.append((tt, S, x, y))
    for i in range(1, len(cam)):
        if cam[i][0] <= cam[i - 1][0] + 0.02:
            cam[i] = (cam[i - 1][0] + 0.03,) + cam[i][1:]
    # tira quadros depois de 60 s (se algum escapar)
    cam = [q for q in cam if q[0] <= 60.0]
    if cam[-1][0] < 60.0:
        cam.append((60.0,) + cam[0][1:])
    cam[0] = (0.0,) + cam[0][1:]
    cam[-1] = (60.0, cam[0][1], cam[0][2], cam[0][3])

    far, mid, piso, fore = cenario()
    big_hits = [(tt, bg) for tt, cc, bg in gd.IMPACTS if bg >= 1.2]
    flashes = [(tt, 0.04 + 0.03 * bg) for tt, cc, bg in gd.IMPACTS if bg >= 1.3]
    streaks = "".join(
        f'<rect x="0" y="183" width="{W}" height="6" fill="url(#flare)" opacity="0">{a24([(tt - 0.03, 0), (tt, 0.9), (tt + 0.35, 0)])}</rect>'
        for tt, bg in shots_t if bg >= 1.0)
    glows = (f'<ellipse cx="700" cy="262" rx="190" ry="85" fill="url(#glowL)"/><ellipse cx="1000" cy="262" rx="190" ry="85" fill="url(#glowR)"/>')
    main = (f'{piso}{glows}{lights}{"".join(bodies)}{raios}{forca}{aura}{"".join(cad)}{"".join(gd.SWOOSH)}{"".join(gd.DUSTS)}'
            f'{"".join(gd.SHOCK)}{sparks}{bursts}')
    legenda = text_path(GOTHIC, f"{names['yoda']}  ×  {names['emp']}", 17, 4, 450, 330, YELLOW, "middle")
    titulo = f'<g opacity="0">{a24([(1.0, 0), (1.8, 1), (4.2, 1), (5.2, 0)])}{legenda}</g>'
    climax = (f'<circle cx="450" cy="186" r="40" fill="none" stroke="#fff" stroke-width="5" opacity="0">'
              f'{a24([(49.6, 0), (49.65, 0.95), (50.3, 0)])}<animate attributeName="r" values="40;40;760" keyTimes="0;{_f(49.65 / DURS, 4)};{_f(50.3 / DURS, 4)}" dur="{DURS:g}s" repeatCount="indefinite"/></circle>'
              f'<rect width="{W}" height="{H}" fill="#fff" opacity="0">{a24([(49.6, 0), (49.67, 0.5), (50.1, 0)])}</rect>')
    alt = T["alt_senate"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}">
<title>{alt}</title>
<defs>{gd.DEFS_OLD}
{gd.EXTRA_DEFS}<linearGradient id="colG2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e1730"/><stop offset="1" stop-color="#070b18"/></linearGradient></defs>
<g clip-path="url(#cpD)">
<rect width="{W}" height="{H}" fill="url(#bgD)"/>
<g>{a_translate(shake_frames(big_hits))}
{cam_layer(0.25, cam, far)}
{cam_layer(0.6, cam, mid)}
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
    (OUT / "_senado_parte.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    build()
    print("parte do senado", (OUT / "_senado_parte.svg").stat().st_size // 1024, "KB")
