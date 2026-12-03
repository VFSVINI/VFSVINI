"""Gera assets/duelo.svg: dois duelos de sabre cinematograficos e simultaneos.

Obi-Wan x Vader e Yoda x Imperador, 12 s em loop, fora de sincronia. Cada lutador tem posicao,
mortal, direcao do olhar (vira de frente ao trocar de lado) e braco do sabre animados. Nos choques
o ponto de contato e o ponto medio entre os dois ombros, e o codigo valida que as laminas alcancam
esse ponto. Efeitos: faiscas, onda de choque, raio anamorfico, flash, tremor, poeira, rastro dos
sabres, Raio da Forca e vinheta. Projeto de fa; personagens pertencem a Lucasfilm/Disney.
"""
import math
import random

from fontkit import GOTHIC, text_path
from gen_static import OUT, starfield
from texts import T

W, H = 900, 372
DUR_CAM = 24.0   # ciclo da camera: dois atos de 12 s sobre a mesma coreografia
GROUND = 290
WORLD_W = 2600          # arena larga: 4 duelos lado a lado, a camera corta entre eles
DUELOS_DX = (1050, 1850)  # deslocamento em x dos duelos C e D em relacao ao duelo A
DUELOS_DT = (12.0, 6.0)   # defasagem no tempo (s): cada duelo mostra um trecho diferente da luta
DUR = 24.0
YELLOW = "#FFE81F"


# ====================================================================== animacao
def _f(v, n=1):
    return f"{v:.{n}f}".rstrip("0").rstrip(".") or "0"


def _norm(frames):
    frames = sorted(frames, key=lambda f: f[0])
    if frames[0][0] > 0:
        frames.insert(0, (0.0,) + tuple(frames[0][1:]))
    if frames[-1][0] < DUR:
        frames.append((DUR,) + tuple(frames[-1][1:]))
    return frames


def _kt(frames):
    return ";".join(_f(min(max(t / DUR, 0.0), 1.0), 4) for t, *_ in frames)


def a_translate(frames):
    f = _norm(frames)
    vals = ";".join(f"{_f(x)} {_f(y)}" for _, x, y in f)
    return f'<animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{_kt(f)}" dur="{DUR}s" repeatCount="indefinite"/>'


def a_rotate(frames, cx, cy):
    f = _norm(frames)
    vals = ";".join(f"{_f(a)} {cx} {cy}" for _, a in f)
    return f'<animateTransform attributeName="transform" type="rotate" values="{vals}" keyTimes="{_kt(f)}" dur="{DUR}s" repeatCount="indefinite"/>'


def a_scale(frames):
    f = _norm(frames)
    vals = ";".join(_f(v, 2) for _, v in f)
    return f'<animateTransform attributeName="transform" type="scale" values="{vals}" keyTimes="{_kt(f)}" dur="{DUR}s" repeatCount="indefinite"/>'


def a_opacity(frames):
    f = _norm(frames)
    vals = ";".join(_f(v, 2) for _, v in f)
    return f'<animate attributeName="opacity" values="{vals}" keyTimes="{_kt(f)}" dur="{DUR}s" repeatCount="indefinite"/>'


def a_facing(frames, sc, n):
    """Escala discreta: inverte o desenho quando o lutador vira de frente (frames [(t, +1|-1)])."""
    fr = sorted(frames)
    if fr[0][0] > 0:
        fr.insert(0, (0.0, fr[0][1]))
    vals = ";".join(f"{_f(sc * f * n, 3)} {_f(sc, 3)}" for _, f in fr)
    kts = ";".join(_f(min(t / DUR, 1.0), 4) for t, _ in fr)
    return f'<animateTransform attributeName="transform" type="scale" values="{vals}" keyTimes="{kts}" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete"/>'


def interp(frames, t):
    f = _norm(frames)
    for a, b in zip(f, f[1:]):
        if a[0] <= t <= b[0]:
            k = 0.0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * k for i in range(1, len(a)))
    return tuple(f[-1][1:])


def norm180(a):
    while a > 180:
        a -= 360
    while a <= -180:
        a += 360
    return a


# ====================================================================== lutador
class Fighter:
    def __init__(self, name, bx, sc, n, pivot, reach, cy, color, pos, face, flip, pivot2=None):
        self.name, self.bx, self.sc, self.n = name, bx, sc, n
        self.pv, self.r0, self.r1, self.cy, self.color = pivot, reach[0], reach[1], cy, color
        self.pos, self.face_f, self.flip = pos, sorted(face), flip
        self.pv2 = pivot2
        self.specs, self.specs2 = [], []   # (t, theta | ("C", ponto))
        self.theta, self.theta2 = [], []   # resolvidos
        self.alpha, self.alpha2 = [], []

    def x(self, t):
        return interp(self.pos, t)[0]

    def y(self, t):
        return interp(self.pos, t)[1]

    def f(self, t):
        cur = self.face_f[0][1]
        for ft, fv in self.face_f:
            if ft <= t + 1e-9:
                cur = fv
        return cur

    def pivot_w(self, t, which=1):
        p = self.pv if which == 1 else self.pv2
        return (self.x(t) + self.sc * self.f(t) * self.n * p[0], GROUND + self.y(t) + self.sc * p[1])

    def theta_to(self, t, c, which=1):
        px, py = self.pivot_w(t, which)
        phi = math.degrees(math.atan2(c[1] - py, c[0] - px))
        return phi if self.f(t) > 0 else norm180(180 - phi)

    def theta_at(self, t):
        return interp(self.theta, t)[0]

    def resolve(self):
        for which, specs, outt, outa in ((1, self.specs, "theta", "alpha"), (2, self.specs2, "theta2", "alpha2")):
            if not specs:
                continue
            frames = []
            for t, sp in sorted(specs, key=lambda s: s[0]):
                frames.append((t, self.theta_to(t, sp[1], which) if isinstance(sp, tuple) else sp))
            setattr(self, outt, frames)
            al = [a * self.n for _, a in frames]
            for i in range(1, len(al)):
                while al[i] - al[i - 1] > 180:
                    al[i] -= 360
                while al[i] - al[i - 1] < -180:
                    al[i] += 360
            setattr(self, outa, [(t, a) for (t, _), a in zip(frames, al)])

    def pos_off(self):
        return [(t, x - self.bx, y) for t, x, y in self.pos]

    def render(self, body, glow="", rim="rimBlue", pool="#4bd5ee", name="", name_color="#fff"):
        shadow = a_translate([(t, x - self.bx, 0) for t, x, y in self.pos])
        tag = text_path(GOTHIC, name, 13, 3, 0, 34 if self.n > 0 else 52, name_color, "middle") if name else ""
        return f"""<g transform="translate({self.bx} {GROUND})">
<g>{shadow}{tag}<ellipse cx="0" cy="3" rx="{_f(self.sc * 62)}" ry="7" fill="{pool}" opacity="0.2" filter="url(#bl)"/><ellipse cx="0" cy="2" rx="{_f(self.sc * 44)}" ry="4" fill="#000" opacity="0.7"/></g>
<g>{a_translate(self.pos_off())}
<g>{a_rotate(self.flip, 0, self.cy)}
<g>{a_facing(self.face_f, self.sc, self.n)}
<g filter="url(#{rim})">{body}</g>
{glow}
</g></g></g></g>"""


IMPACTS, RINGS, DUSTS, SWOOSH, SHOCK = [], [], [], [], []
DUST_EVENTS, SHOCK_EVENTS = [], []   # (x, t) e (x, y, t): servem de molde para os duelos clonados


def add_dust(x, t):
    DUST_EVENTS.append((x, t))
    DUSTS.append(dust(x, t))


def clash(t, a, b, big=1.0, dy=-4):
    pa, pb = a.pivot_w(t), b.pivot_w(t)
    c = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 + dy)
    for f, p in ((a, pa), (b, pb)):
        d = math.dist(p, c)
        lo, hi = f.r0 * f.sc, f.r1 * f.sc
        assert lo <= d <= hi, f"{f.name}: choque em t={t} fora de alcance ({d:.0f}, aceito {lo:.0f}..{hi:.0f})"
        f.specs.append((t, ("C", c)))
    IMPACTS.append((t, c, big))
    return c


# ====================================================================== desenho
def blade(x, y, w, length, color, core="#ffffff", direction=1):
    x0 = x if direction > 0 else x - length
    return (
        f'<rect x="{x0}" y="{y - w * 1.6}" width="{length}" height="{w * 3.2}" rx="{w * 1.6}" fill="{color}" filter="url(#bl)" opacity="0.9"/>'
        f'<rect x="{x0}" y="{y - w / 2}" width="{length}" height="{w}" rx="{w / 2}" fill="{core}" stroke="{color}" stroke-width="1.4"/>'
    )


def body_obi(arm):
    return f"""<path d="M-28 -150L-46 -4L46 -4L28 -150Z" fill="#5d4527"/>
<rect x="-17" y="-60" width="14" height="56" rx="4" fill="#2a1e12"/><rect x="3" y="-60" width="14" height="56" rx="4" fill="#2a1e12"/>
<rect x="-19" y="-14" width="17" height="12" rx="4" fill="#15100a"/><rect x="2" y="-14" width="17" height="12" rx="4" fill="#15100a"/>
<rect x="-24" y="-150" width="48" height="94" rx="12" fill="#c9ab78"/>
<rect x="-24" y="-92" width="48" height="9" fill="#4a3320"/><rect x="-6" y="-92" width="12" height="9" rx="2" fill="#c9a24a"/>
<rect x="-34" y="-146" width="12" height="52" rx="6" fill="#c9ab78"/><circle cx="-28" cy="-92" r="6" fill="#efc9a0"/>
<circle cx="0" cy="-168" r="17" fill="#efc9a0"/>
<path d="M-15 -164Q-17 -146 0 -142Q17 -146 15 -164Q8 -154 0 -154Q-8 -154 -15 -164Z" fill="#b9824a"/>
<path d="M-18 -170Q-18 -190 0 -190Q18 -190 18 -170Q10 -178 0 -177Q-10 -178 -18 -170Z" fill="#8a5a2b"/>
<ellipse cx="-6" cy="-167.6" rx="2.3" ry="1.2" fill="#2a1a0a"/><ellipse cx="6" cy="-167.6" rx="2.3" ry="1.2" fill="#2a1a0a"/>
<path d="M-10 -172.2L-3 -169.6M10 -172.2L3 -169.6" stroke="#5a3a1a" fill="none" stroke-width="1.9" stroke-linecap="round"/>
<path d="M-4.2 -161.2Q0 -163.6 4.2 -161.2" stroke="#7a4a28" fill="none" stroke-width="1.5" stroke-linecap="round"/>
<g>{a_rotate(arm, 24, -142)}
<rect x="24" y="-147" width="28" height="10" rx="5" fill="#c9ab78"/>
<circle cx="54" cy="-142" r="6" fill="#efc9a0"/>
<rect x="52" y="-145" width="16" height="6" rx="1.5" fill="#9aa3b2"/><rect x="58" y="-145" width="2" height="6" fill="#4a5160"/>
</g>"""


def body_vader(arm):
    return f"""<path d="M-40 -144L-66 0L66 0L40 -144Z" fill="#0a0a10"><animate attributeName="d" values="M-40 -144L-66 0L66 0L40 -144Z;M-40 -144L-62 0L70 0L40 -144Z;M-40 -144L-66 0L66 0L40 -144Z" dur="3.8s" repeatCount="indefinite"/></path>
<rect x="-20" y="-40" width="17" height="40" rx="5" fill="#101018"/><rect x="3" y="-40" width="17" height="40" rx="5" fill="#101018"/>
<rect x="-36" y="-146" width="72" height="76" rx="12" fill="#15151c"/>
<rect x="-17" y="-126" width="34" height="26" rx="3" fill="#262633" stroke="#3a3a4a"/>
<circle cx="-9" cy="-118" r="3" fill="#ff3b3b"><animate attributeName="opacity" values="1;0.2;1" dur="1.1s" repeatCount="indefinite"/></circle>
<circle cx="0" cy="-118" r="3" fill="#4bd5ee"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.7s" repeatCount="indefinite"/></circle>
<circle cx="9" cy="-118" r="3" fill="#4cff4c"><animate attributeName="opacity" values="1;0.3;1" dur="1.4s" repeatCount="indefinite"/></circle>
<rect x="-12" y="-110" width="24" height="4" rx="1" fill="#5a5a6e"/>
<rect x="-36" y="-76" width="72" height="10" fill="#2a2a35"/><rect x="-7" y="-75" width="14" height="8" rx="2" fill="#aeb6c4"/>
<rect x="39" y="-140" width="16" height="62" rx="8" fill="#101018"/>
<path d="M-27 -162C-33 -204 -15 -220 0 -220C15 -220 33 -204 27 -162L17 -148L-17 -148Z" fill="#0d0d13"/>
<path d="M-23 -168L-36 -144L36 -144L23 -168Z" fill="#12121a"/>
<ellipse cx="-8" cy="-206" rx="9" ry="14" fill="#fff" opacity="0.07"/>
<ellipse cx="-11" cy="-184" rx="8" ry="6" fill="#1b1b24" stroke="#3b3b4b" stroke-width="1.5" transform="rotate(12 -11 -184)"/>
<ellipse cx="11" cy="-184" rx="8" ry="6" fill="#1b1b24" stroke="#3b3b4b" stroke-width="1.5" transform="rotate(-12 11 -184)"/>
<path d="M-3.5 -176L0 -168L3.5 -176Z" fill="#2c2c38"/>
<rect x="-10" y="-164" width="20" height="12" rx="2" fill="#2c2c38"/>
<path d="M-6 -163V-153M-2 -163V-153M2 -163V-153M6 -163V-153" stroke="#555566" stroke-width="1.2"/>
<path d="M-20 -154L-24 -146M20 -154L24 -146" stroke="#333342" stroke-width="2"/>
<g>{a_rotate(arm, -44, -136)}
<rect x="-74" y="-141" width="30" height="10" rx="5" fill="#101018" stroke="#1c1c28"/>
<circle cx="-76" cy="-136" r="5.5" fill="#0c0c12" stroke="#1c1c28"/>
<rect x="-94" y="-139" width="16" height="6" rx="1.5" fill="#9aa3b2"/><rect x="-88" y="-139" width="2" height="6" fill="#4a5160"/>
</g>"""


def body_yoda(arm):
    skin, skin_d, robe, robe_d = "#9bc376", "#6f9a50", "#c8a96e", "#8b6b43"
    return f"""<ellipse cx="-9" cy="-3" rx="8" ry="4" fill="{skin}"/><ellipse cx="9" cy="-3" rx="8" ry="4" fill="{skin}"/>
<path d="M-17 -50Q-24 -18 -22 -4L22 -4Q24 -18 17 -50Z" fill="{robe}"/>
<path d="M-17 -50Q0 -42 17 -50L19 -38Q0 -30 -19 -38Z" fill="{robe_d}"/>
<rect x="-18" y="-24" width="36" height="5" fill="#7a5a35"/>
<rect x="-27" y="-48" width="9" height="22" rx="4" fill="{robe}"/>
<path d="M-12 -70L-46 -84L-14 -56Z" fill="{skin}" stroke="{skin_d}"/><path d="M12 -70L46 -84L14 -56Z" fill="{skin}" stroke="{skin_d}"/>
<path d="M-14 -68L-36 -78L-15 -60Z" fill="{skin_d}" opacity="0.5"/><path d="M14 -68L36 -78L15 -60Z" fill="{skin_d}" opacity="0.5"/>
<ellipse cx="0" cy="-66" rx="15" ry="13" fill="{skin}"/>
<path d="M-6 -78Q-2 -92 2 -78M0 -78Q6 -90 9 -77M-9 -76Q-12 -86 -5 -78" stroke="#f0f0e8" fill="none" stroke-width="1.6" stroke-linecap="round"/>
<ellipse cx="-6" cy="-66.6" rx="3.4" ry="1.7" fill="#f4f1e0"/><ellipse cx="6" cy="-66.6" rx="3.4" ry="1.7" fill="#f4f1e0"/>
<circle cx="-5.2" cy="-66.6" r="1.3" fill="#2a1a06"/><circle cx="6.8" cy="-66.6" r="1.3" fill="#2a1a06"/>
<path d="M-11.5 -74.5L-2 -69.6M11.5 -74.5L2 -69.6" stroke="#3f5e2c" fill="none" stroke-width="2" stroke-linecap="round"/><path d="M-1.4 -75.5L-0.9 -71.6M1.4 -75.5L0.9 -71.6" stroke="{skin_d}" fill="none" stroke-width="1.1" stroke-linecap="round"/>
<path d="M-5.5 -56.6Q0 -59.6 5.5 -56.6" stroke="#3f5e2c" fill="none" stroke-width="1.6" stroke-linecap="round"/>
<g>{a_rotate(arm, 12, -46)}
<rect x="12" y="-50" width="26" height="8" rx="4" fill="{robe}"/>
<circle cx="40" cy="-46" r="4.5" fill="{skin}"/>
<rect x="36" y="-49" width="16" height="6" rx="1.5" fill="#9aa3b2"/><rect x="42" y="-49" width="2" height="6" fill="#4a5160"/>
</g>"""


def body_emperor(arm, arm2):
    robe, robe_d, pale = "#0f0f17", "#1d1d2b", "#c3be9c"
    return f"""<path d="M-30 -148C-56 -96 -74 -34 -78 -2L78 -2C74 -34 56 -96 30 -148Z" fill="{robe}"/>
<path d="M-10 -140C-14 -90 -18 -40 -20 -2M14 -140C18 -90 22 -40 26 -2M-40 -100C-46 -60 -54 -30 -58 -2" stroke="{robe_d}" stroke-width="3" fill="none"/>
<g>{a_rotate(arm, -24, -130)}
<rect x="-50" y="-135" width="26" height="10" rx="5" fill="{robe}" stroke="{robe_d}"/>
<circle cx="-52" cy="-130" r="5" fill="{pale}"/>
<rect x="-68" y="-133" width="16" height="6" rx="1.5" fill="#7d8594"/><rect x="-62" y="-133" width="2" height="6" fill="#2a2f39"/>
</g>
<path d="M-30 -132C-40 -176 -12 -194 0 -194C12 -194 40 -176 30 -132Z" fill="#0a0a10"/>
<ellipse cx="-4" cy="-150" rx="15" ry="19" fill="{pale}"/>
<path d="M-23 -156C-21 -178 13 -180 15 -156C7 -165 -15 -165 -23 -156Z" fill="#0a0a10"/>
<path d="M-25 -150C-35 -140 -33 -126 -29 -120L-20 -128Z" fill="#0a0a10"/><path d="M17 -150C27 -140 25 -126 21 -120L12 -128Z" fill="#0a0a10"/>
<ellipse cx="-11" cy="-153" rx="3" ry="1.3" fill="#ffd23f"/><ellipse cx="3" cy="-153" rx="3" ry="1.3" fill="#ffd23f"/>
<path d="M-17 -158.2L-7.5 -153.6M9 -158.2L-0.5 -153.6" stroke="#15151d" stroke-width="2" stroke-linecap="round" fill="none"/>
<path d="M-5 -150L-8 -141L-4 -141" stroke="#8d8868" fill="none" stroke-width="1.2"/>
<path d="M-12 -133.4Q-5 -138 3 -134.4" stroke="#5a5540" fill="none" stroke-width="1.7" stroke-linecap="round"/>
<path d="M-14 -146L-9 -148M0 -146L5 -148M-10 -139L-14 -138M2 -139L6 -138" stroke="#8d8868" stroke-width="1"/>
<path d="M-14 -128L0 -112L14 -128Z" fill="#17171f"/>
<g>{a_rotate(arm2, -16, -124)}
<rect x="-46" y="-129" width="30" height="10" rx="5" fill="{robe}" stroke="{robe_d}"/>
<circle cx="-48" cy="-124" r="5.5" fill="{pale}"/>
<path d="M-52 -128L-58 -131M-53 -124L-60 -125M-52 -120L-58 -118" stroke="{pale}" stroke-width="2" stroke-linecap="round"/>
</g>"""



# ---------------------------------------------------------------- camada de brilho (nao escurece)
def glow_obi(arm):
    return f'<g>{a_rotate(arm, 24, -142)}{blade(68, -142, 5.5, 88, "#5ab8ff", "#e6f4ff")}</g>'


def glow_vader(arm):
    leds = (
        '<circle cx="-9" cy="-118" r="3.2" fill="#ff3b3b"><animate attributeName="opacity" values="1;0.2;1" dur="1.1s" repeatCount="indefinite"/></circle>'
        '<circle cx="0" cy="-118" r="3.2" fill="#4bd5ee"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.7s" repeatCount="indefinite"/></circle>'
        '<circle cx="9" cy="-118" r="3.2" fill="#4cff4c"><animate attributeName="opacity" values="1;0.3;1" dur="1.4s" repeatCount="indefinite"/></circle>'
    )
    lens = (
        '<ellipse cx="-11" cy="-184" rx="5" ry="2.4" fill="#ff3a2a" opacity="0.55" filter="url(#bl)" transform="rotate(12 -11 -184)"/>'
        '<ellipse cx="11" cy="-184" rx="5" ry="2.4" fill="#ff3a2a" opacity="0.55" filter="url(#bl)" transform="rotate(-12 11 -184)"/>'
    )
    return f'<g>{a_rotate(arm, -44, -136)}{blade(-94, -136, 5.5, 100, "#ff2a2a", "#ffe3e3", direction=-1)}</g>{leds}{lens}'


def glow_yoda(arm):
    return f'<g>{a_rotate(arm, 12, -46)}{blade(52, -46, 5, 60, "#4cff4c", "#e6ffe6")}</g>'


def glow_emperor(arm):
    eyes = (
        '<ellipse cx="-11" cy="-153" rx="5" ry="3" fill="#ffd23f" opacity="0.5" filter="url(#bl)"/>'
        '<ellipse cx="3" cy="-153" rx="5" ry="3" fill="#ffd23f" opacity="0.5" filter="url(#bl)"/>'
        '<ellipse cx="-11" cy="-153" rx="3" ry="1.6" fill="#ffe27a"/><ellipse cx="3" cy="-153" rx="3" ry="1.6" fill="#ffe27a"/>'
    )
    return f'<g>{a_rotate(arm, -24, -130)}{blade(-68, -130, 5, 70, "#ff2a2a", "#ffe3e3", direction=-1)}</g>{eyes}'


# ====================================================================== efeitos

# ---------------------------------------------------------------- novos lutadores
def body_anakin(arm):
    """Moldura de Obi-Wan (ombro do sabre em 24,-142): manto escuro, cabelo escuro e a cicatriz."""
    return f"""<path d="M-28 -150L-46 -4L46 -4L28 -150Z" fill="#5b452e"/>
<rect x="-17" y="-60" width="14" height="56" rx="4" fill="#2e251c"/><rect x="3" y="-60" width="14" height="56" rx="4" fill="#2e251c"/>
<rect x="-19" y="-14" width="17" height="12" rx="4" fill="#0e0b08"/><rect x="2" y="-14" width="17" height="12" rx="4" fill="#0e0b08"/>
<rect x="-24" y="-150" width="48" height="94" rx="12" fill="#43362a"/>
<rect x="-24" y="-92" width="48" height="9" fill="#1d1610"/><rect x="-6" y="-92" width="12" height="9" rx="2" fill="#a89464"/>
<rect x="-34" y="-146" width="12" height="52" rx="6" fill="#43362a"/><circle cx="-28" cy="-92" r="6" fill="#0e0b08"/>
<circle cx="0" cy="-168" r="17" fill="#e3b690"/>
<path d="M-19 -171Q-22 -196 0 -195Q22 -196 19 -171Q13 -181 0 -179Q-13 -181 -19 -171Z" fill="#1b130b"/>
<path d="M-17 -168L-17 -157L-13 -164Z M17 -168L17 -157L13 -164Z" fill="#1b130b"/>
<path d="M4 -176L9 -163" stroke="#b96a55" stroke-width="1.3" fill="none" stroke-linecap="round"/>
<ellipse cx="-6" cy="-167.6" rx="2.3" ry="1.2" fill="#2a1a0a"/><ellipse cx="6" cy="-167.6" rx="2.3" ry="1.2" fill="#2a1a0a"/>
<path d="M-10 -172.2L-3 -169.6M10 -172.2L3 -169.6" stroke="#1b130b" fill="none" stroke-width="1.9" stroke-linecap="round"/>
<path d="M-4.2 -160.6Q0 -163 4.2 -160.6" stroke="#8a4a38" fill="none" stroke-width="1.5" stroke-linecap="round"/>
<g>{a_rotate(arm, 24, -142)}
<rect x="24" y="-147" width="28" height="10" rx="5" fill="#43362a"/>
<circle cx="54" cy="-142" r="6" fill="#1a1410"/>
<rect x="52" y="-145" width="16" height="6" rx="1.5" fill="#9aa3b2"/><rect x="58" y="-145" width="2" height="6" fill="#4a5160"/>
</g>"""


def body_mace(arm):
    """Moldura de Obi-Wan: careca, pele escura e manto de tom terra."""
    return f"""<path d="M-28 -150L-48 -4L48 -4L28 -150Z" fill="#6b5736"/>
<rect x="-17" y="-60" width="14" height="56" rx="4" fill="#3a2d1c"/><rect x="3" y="-60" width="14" height="56" rx="4" fill="#3a2d1c"/>
<rect x="-19" y="-14" width="17" height="12" rx="4" fill="#1c140b"/><rect x="2" y="-14" width="17" height="12" rx="4" fill="#1c140b"/>
<rect x="-24" y="-150" width="48" height="94" rx="12" fill="#c2a878"/>
<rect x="-24" y="-92" width="48" height="9" fill="#4a3820"/><rect x="-6" y="-92" width="12" height="9" rx="2" fill="#c9a24a"/>
<rect x="-34" y="-146" width="12" height="52" rx="6" fill="#c2a878"/><circle cx="-28" cy="-92" r="6" fill="#86573a"/>
<circle cx="0" cy="-168" r="17" fill="#86573a"/>
<ellipse cx="-4" cy="-181" rx="9" ry="4" fill="#b07c55" opacity="0.5"/>
<path d="M-7 -178Q0 -180.5 7 -178M-5 -175.5Q0 -177 5 -175.5" stroke="#6a402a" fill="none" stroke-width="1"/>
<ellipse cx="-6" cy="-167.6" rx="2.3" ry="1.2" fill="#1a0f08"/><ellipse cx="6" cy="-167.6" rx="2.3" ry="1.2" fill="#1a0f08"/>
<path d="M-11 -172.5L-2.5 -169.4M11 -172.5L2.5 -169.4" stroke="#1e1008" fill="none" stroke-width="2.6" stroke-linecap="round"/>
<path d="M-4.6 -160.8Q0 -164 4.6 -160.8" stroke="#4a2a18" fill="none" stroke-width="1.7" stroke-linecap="round"/>
<g>{a_rotate(arm, 24, -142)}
<rect x="24" y="-147" width="28" height="10" rx="5" fill="#c2a878"/>
<circle cx="54" cy="-142" r="6" fill="#86573a"/>
<rect x="52" y="-145" width="16" height="6" rx="1.5" fill="#9aa3b2"/><rect x="58" y="-145" width="2" height="6" fill="#4a5160"/>
</g>"""


def body_dooku(arm):
    """Moldura de Vader (ombro do sabre em -44,-136): capa preta forrada de vermelho, cabelo e barba brancos, cabo curvo."""
    return f"""<path d="M-36 -146L-58 0L58 0L36 -146Z" fill="#120a0d"/><path d="M-13 -146L-24 0L24 0L13 -146Z" fill="#4a0d14"/>
<rect x="-20" y="-40" width="17" height="40" rx="5" fill="#1a1115"/><rect x="3" y="-40" width="17" height="40" rx="5" fill="#1a1115"/>
<path d="M-14 -150L14 -150L32 -138L31 -70L-31 -70L-32 -138Z" fill="#2a1e24"/><path d="M0 -148L0 -72M-16 -140L-18 -72M16 -140L18 -72" stroke="#14090d" stroke-width="1.6" fill="none"/>
<rect x="-31" y="-78" width="62" height="8" fill="#2e2026"/><rect x="-6" y="-77" width="12" height="6" rx="2" fill="#aeb6c4"/>
<rect x="39" y="-140" width="15" height="60" rx="7" fill="#1d1418"/>
<path d="M-23 -148L-32 -178L-17 -162L-9 -180L0 -162L9 -180L17 -162L32 -178L23 -148Z" fill="#120a0d"/>
<circle cx="0" cy="-182" r="16" fill="#e4d2b4"/>
<path d="M-17 -184Q-19 -205 0 -205Q19 -205 17 -184Q12 -193 0 -192Q-12 -193 -17 -184Z" fill="#e9e9ee"/>
<path d="M-12 -176Q-13 -160 0 -157Q13 -160 12 -176Q6 -167 0 -167Q-6 -167 -12 -176Z" fill="#e0e0e6"/>
<ellipse cx="-6" cy="-182.8" rx="2.4" ry="1.2" fill="#2a1c10"/><ellipse cx="6" cy="-182.8" rx="2.4" ry="1.2" fill="#2a1c10"/>
<path d="M-10.5 -187.5L-3 -184.4M10.5 -187.5L3 -184.4" stroke="#8d8d98" fill="none" stroke-width="1.9" stroke-linecap="round"/>
<path d="M-4 -171.5Q0 -174.5 4 -171.5" stroke="#8a6a5a" fill="none" stroke-width="1.4" stroke-linecap="round"/>
<g>{a_rotate(arm, -44, -136)}
<rect x="-74" y="-141" width="30" height="10" rx="5" fill="#1d1418" stroke="#2a2026"/>
<circle cx="-76" cy="-136" r="5.5" fill="#e4d2b4"/>
<path d="M-78 -141Q-88 -142 -99 -132L-101 -136Q-90 -148 -78 -146Z" fill="#9aa3b2"/><path d="M-84 -143Q-90 -141 -95 -137" stroke="#4a5160" stroke-width="1.6" fill="none"/>
</g>"""


def body_maul(arm):
    """Moldura de Vader: pele vermelha tatuada de preto, chifres e sabre de duas laminas."""
    return f"""<path d="M-36 -146L-62 0L62 0L36 -146Z" fill="#0c0c10"/>
<rect x="-20" y="-40" width="17" height="40" rx="5" fill="#0f0f14"/><rect x="3" y="-40" width="17" height="40" rx="5" fill="#0f0f14"/>
<path d="M-14 -150L14 -150L33 -138L32 -70L-32 -70L-33 -138Z" fill="#23232c"/><path d="M0 -148L0 -72M-16 -140L-18 -72M16 -140L18 -72" stroke="#0f0f14" stroke-width="1.6" fill="none"/>
<rect x="-32" y="-78" width="64" height="9" fill="#2a2a33"/><rect x="-6" y="-77" width="12" height="7" rx="2" fill="#aeb6c4"/>
<rect x="39" y="-140" width="15" height="60" rx="7" fill="#17171d"/><circle cx="46" cy="-80" r="6" fill="#c1241c"/>
<rect x="-9" y="-166" width="18" height="22" rx="5" fill="#a81d17"/><path d="M-9 -152L9 -152" stroke="#120a0a" stroke-width="2.4"/>
<g transform="translate(0 10)">
<path d="M-14 -197L-20 -214L-8 -201Z M-7 -200L-8 -220L-1 -202Z M0 -201L2 -222L7 -201Z M8 -200L14 -217L12 -198Z M14 -196L22 -209L16 -193Z" fill="#120a0a"/>
<circle cx="0" cy="-182" r="17" fill="#c1241c"/>
<path d="M-17 -183Q-9 -192 0 -183Q9 -192 17 -183Q9 -177 0 -179Q-9 -177 -17 -183Z" fill="#120a0a"/>
<path d="M0 -199L0 -165" stroke="#120a0a" stroke-width="3.2"/><path d="M-14 -172L-6 -168M14 -172L6 -168M-12 -177L-6 -175M12 -177L6 -175" stroke="#120a0a" stroke-width="2.2" fill="none"/>
<ellipse cx="-6" cy="-182" rx="3.3" ry="1.5" fill="#ffd23f"/><ellipse cx="6" cy="-182" rx="3.3" ry="1.5" fill="#ffd23f"/>
<path d="M-11.5 -187.5L-3 -183.4M11.5 -187.5L3 -183.4" stroke="#120a0a" fill="none" stroke-width="2.4" stroke-linecap="round"/>
<path d="M-5 -170.6Q0 -174.6 5 -170.6" stroke="#120a0a" fill="none" stroke-width="1.9" stroke-linecap="round"/>
</g>
<g>{a_rotate(arm, -44, -136)}
<rect x="-74" y="-141" width="30" height="10" rx="5" fill="#17171d" stroke="#25252d"/>
<circle cx="-76" cy="-136" r="5.5" fill="#c1241c"/>
<rect x="-110" y="-139" width="62" height="6" rx="2" fill="#9aa3b2"/><rect x="-84" y="-140.5" width="12" height="9" rx="1.5" fill="#4a5160"/>
</g>"""


def glow_anakin(arm):
    return f'<g>{a_rotate(arm, 24, -142)}{blade(68, -142, 5.5, 88, "#3d8bff", "#e3efff")}</g>'


def glow_mace(arm):
    return f'<g>{a_rotate(arm, 24, -142)}{blade(68, -142, 5.5, 88, "#b45cff", "#f6e6ff")}</g>'


def glow_dooku(arm):
    return f'<g>{a_rotate(arm, -44, -136)}{blade(-100, -136, 5.5, 100, "#ff5a2a", "#ffe9de", direction=-1)}</g>'


def glow_maul(arm, twirls=()):
    """Sabre de duas laminas. Nos intervalos `twirls` (t0, t1) ele gira em torno da mao e forma um disco de luz."""
    eyes = ('<ellipse cx="-6" cy="-172" rx="5" ry="3" fill="#ffd23f" opacity="0.5" filter="url(#bl)"/>'
            '<ellipse cx="6" cy="-172" rx="5" ry="3" fill="#ffd23f" opacity="0.5" filter="url(#bl)"/>')
    laminas = (blade(-110, -136, 5.5, 92, "#ff2a2a", "#ffe3e3", direction=-1)
               + blade(-48, -136, 5.5, 78, "#ff2a2a", "#ffe3e3"))
    if twirls:
        fr, ang = [(0, 0)], 0
        ring = [(0, 0)]
        for t0, t1 in twirls:
            fr += [(t0, ang), (t1, ang + 720)]
            ang += 720
            ring += [(t0 - 0.02, 0), (t0 + 0.1, 0.55), (t1 - 0.1, 0.55), (t1, 0)]
        fr.append((DUR, ang))
        laminas = (f'<g>{a_rotate(fr, -79, -136)}{laminas}</g>'
                   f'<circle cx="-79" cy="-136" r="108" fill="none" stroke="#ff4a3a" stroke-width="7" opacity="0" filter="url(#bl)">{a_opacity(ring)}</circle>')
    return f'<g>{a_rotate(arm, -44, -136)}{laminas}</g>{eyes}'




# ---------------------------------------------------------------- soldados (silhuetas claras, viradas para a direita)
def body_trooper():
    a, d, tr = "#eef1f6", "#1b2028", "#c9d1dc"
    return f"""<rect x="-14" y="-64" width="11" height="58" rx="4" fill="{a}"/><rect x="3" y="-64" width="11" height="58" rx="4" fill="{a}"/>
<rect x="-16" y="-12" width="14" height="10" rx="3" fill="{d}"/><rect x="2" y="-12" width="14" height="10" rx="3" fill="{d}"/>
<rect x="-21" y="-142" width="42" height="82" rx="9" fill="{a}"/>
<rect x="-21" y="-96" width="42" height="7" fill="{d}"/><rect x="-5" y="-95" width="10" height="5" rx="1" fill="{tr}"/>
<ellipse cx="-22" cy="-132" rx="9" ry="12" fill="{a}" stroke="{tr}"/>
<ellipse cx="0" cy="-160" rx="15" ry="17" fill="{a}"/>
<path d="M2 -168L15 -166L14 -154L5 -152Z" fill="{d}"/><path d="M7 -150L11 -143" stroke="{d}" stroke-width="3"/>
<rect x="4" y="-126" width="18" height="9" rx="4" fill="{a}"/>
<rect x="10" y="-125" width="52" height="7" rx="2" fill="#2a2f38"/><rect x="48" y="-123" width="12" height="3" fill="#555c68"/><rect x="2" y="-122" width="10" height="12" rx="2" fill="#2a2f38"/>"""


def body_rebel():
    return """<rect x="-14" y="-64" width="11" height="58" rx="4" fill="#7b6a48"/><rect x="3" y="-64" width="11" height="58" rx="4" fill="#7b6a48"/>
<rect x="-16" y="-12" width="14" height="10" rx="3" fill="#2e2a20"/><rect x="2" y="-12" width="14" height="10" rx="3" fill="#2e2a20"/>
<rect x="-20" y="-140" width="40" height="80" rx="9" fill="#8c7a55"/>
<rect x="-20" y="-134" width="40" height="46" rx="6" fill="#4a4030"/><rect x="-20" y="-94" width="40" height="6" fill="#2e2a20"/>
<circle cx="0" cy="-158" r="14" fill="#c9a98a"/>
<path d="M-15 -160Q-15 -178 0 -178Q15 -178 15 -160L12 -164Q0 -168 -12 -164Z" fill="#59603a"/>
<rect x="-1" y="-166" width="16" height="6" rx="3" fill="#2a2a20"/>
<rect x="4" y="-126" width="18" height="9" rx="4" fill="#8c7a55"/><circle cx="25" cy="-121" r="5" fill="#c9a98a"/>
<rect x="24" y="-125" width="18" height="6" rx="2" fill="#2a2f38"/>"""


def _actor(body, sc, facing_right, pos_frames, rot_frames, op_frames):
    """Soldado: posicao (x, y relativo ao chao), queda (rotacao em torno dos pes) e aparecimento."""
    sx = sc if facing_right else -sc
    return (f'<g opacity="0">{a_opacity(op_frames)}<g transform="translate(0 {GROUND})"><g>{a_translate(pos_frames)}'
            f'<g>{a_rotate(rot_frames, 0, -6)}<g transform="scale({_f(sx, 3)} {sc})" filter="url(#rimWhite)">{body}</g></g></g></g></g>')


def bolt(t0, p0, p1, color="#ff4a3a"):
    ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    dur = 0.2
    return (f'<g opacity="0">{a_opacity([(t0 - 0.005, 0), (t0, 1), (t0 + dur, 1), (t0 + dur + 0.01, 0)])}'
            f'<g>{a_translate([(t0, p0[0], p0[1]), (t0 + dur, p1[0], p1[1])])}<g transform="rotate({ang:.1f})">'
            f'<rect x="-12" y="-3.6" width="24" height="7.2" rx="3.6" fill="{color}" opacity="0.55" filter="url(#bl)"/>'
            f'<rect x="-9" y="-1.3" width="18" height="2.6" rx="1.3" fill="#ffe2dc"/></g></g></g>')


def force_push(o, direction, t0):
    """Onda da Forca: anel na origem e tres arcos que correm na direcao do empurrao."""
    out = [f'<g transform="translate({_f(o[0])} {_f(o[1])})" opacity="0">{a_opacity([(t0 - 0.03, 0), (t0, 0.9), (t0 + 0.4, 0)])}'
           f'<g>{a_scale([(t0 - 0.03, 0.2), (t0 + 0.4, 2.6)])}<circle r="22" fill="none" stroke="#bfe8ff" stroke-width="3"/></g></g>']
    for k in range(3):
        d = t0 + 0.07 * k
        arc = f'<path d="M0 -62Q34 0 0 62" fill="none" stroke="#e6f6ff" stroke-width="{4 - k}" stroke-linecap="round" filter="url(#bl)"/>'
        out.append(f'<g opacity="0">{a_opacity([(d - 0.02, 0), (d, 0.85), (d + 0.55, 0)])}<g>{a_translate([(d, o[0], o[1]), (d + 0.55, o[0] + direction * 300, o[1])])}'
                   f'<g transform="scale({direction} 1)">{arc}</g></g></g>')
    return "".join(out)


def pick_window(f, length, dx_max, start_from, step=0.1):
    """Primeiro instante >= start_from em que o lutador nao troca de lado e anda pouco durante `length` segundos."""
    t = start_from
    while t + length <= 23.8:
        ts = [t + step * k for k in range(int(length / step) + 1)]
        lado = f.f(t)
        xs = [f.x(u) for u in ts]
        if all(f.f(u) == lado for u in ts) and max(xs) - min(xs) <= dx_max:
            return round(t, 1), lado
        t += step
    return None


def esquadrao(jedi, s0, duelo):
    """Tres stormtroopers vem atirando contra o Jedi; ele os empurra com a Forca e eles caem. Devolve (svg, evento de camera)."""
    sd = jedi.f(s0)               # lado em que ficam os soldados (a frente do Jedi)
    fim = s0 + 3.5
    tp = s0 + 1.9
    out = []
    for i in range(3):
        off, lane = 160 + i * 46, 22 + (i % 2) * 12
        xs_hit = jedi.x(tp) + sd * off
        pos = []
        t = s0
        while t <= tp + 1e-9:
            entra = max(0.0, 1.0 - (t - s0) / 0.7)
            pos.append((t, jedi.x(t) + sd * (off + 130 * entra), lane))
            t += 0.15
        th = tp + 0.06 * i
        pos += [(th, xs_hit, lane), (th + 0.28, xs_hit + sd * 70, lane - 84), (th + 0.66, xs_hit + sd * 128, lane)]
        rot = [(s0, 0), (th, 0), (th + 0.66, sd * 100), (fim, sd * 100)]
        op = [(s0 - 0.01, 0), (s0 + 0.01, 0), (s0 + 0.35, 1), (fim - 0.45, 1), (fim, 0)]
        out.append(_actor(body_trooper(), 0.92, sd == -1, pos, rot, op))
        # tiros: tres por soldado, ate o empurrao
        for k in range(3):
            tl = s0 + 0.5 + 0.4 * k + 0.11 * i
            if tl + 0.2 > tp:
                break
            tx = jedi.x(tl) + sd * (off + 0)
            mx, my = tx - sd * 56, GROUND + lane - 114
            gx, gy = jedi.x(tl + 0.2) + sd * 30, GROUND + jedi.y(tl + 0.2) - 108
            out.append(bolt(tl, (mx, my), (gx, gy)))
            out.append(spark((gx, gy), tl + 0.2, 0.35))
    o = (jedi.x(tp) + sd * 30, GROUND + jedi.y(tp) - 112)
    out.append(force_push(o, sd, tp))
    return "".join(out), (tp + 0.2, (jedi.x(tp) + sd * 120, GROUND - 110), 1.4, duelo)


def sufocar(sith, s0, duelo):
    """Gesto classico de Vader: estende a mao, levanta um soldado e o sufoca; depois o larga."""
    dv = sith.f(s0)               # direcao para onde ele olha (n=-1: f=-1 e esquerda)
    fim = s0 + 3.7
    xv = sith.x(s0 + 0.6) + dv * 122
    lane = 22
    ombro = (sith.x(s0 + 0.6) + dv * 18, GROUND - 0.9 * 128)
    pesc_alto = (xv, GROUND + lane - 62 - 150)
    L = math.hypot(pesc_alto[0] - ombro[0], pesc_alto[1] - ombro[1])
    ang = -math.degrees(math.atan2(ombro[1] - pesc_alto[1], abs(pesc_alto[0] - ombro[0])))
    t_up, t_dn = s0 + 0.9, s0 + 2.4
    pos = [(s0, xv, lane), (s0 + 0.35, xv, lane), (t_up, xv, lane - 62)]
    t = t_up
    while t < t_dn:
        t += 0.12
        pos.append((t, xv + (3 if int(t * 10) % 2 else -3), lane - 62 + (4 if int(t * 7) % 2 else -2)))
    pos += [(t_dn + 0.28, xv, lane), (fim, xv, lane)]
    rot = [(s0, 0), (t_up, 0), (t_dn, 0), (t_dn + 0.28, dv * 82), (fim, dv * 82)]
    op = [(s0 - 0.01, 0), (s0 + 0.01, 0), (s0 + 0.3, 1), (fim - 0.45, 1), (fim, 0)]
    vit = _actor(body_rebel(), 0.9, dv == -1, pos, rot, op)
    # braco estendido de Vader (luva em garra), sobe junto com o soldado
    arm = (f'<rect x="0" y="-5" width="{_f(L - 14)}" height="10" rx="5" fill="#101018" stroke="#1c1c28"/>'
           f'<circle cx="{_f(L - 12)}" cy="0" r="6" fill="#0c0c12" stroke="#1c1c28"/>'
           f'<path d="M{_f(L - 8)} -5l9 -6M{_f(L - 6)} 0l12 0M{_f(L - 8)} 5l9 6" stroke="#0c0c12" stroke-width="2.4" stroke-linecap="round"/>')
    braco = (f'<g opacity="0">{a_opacity([(s0 + 0.3, 0), (s0 + 0.45, 1), (t_dn, 1), (t_dn + 0.2, 0)])}'
             f'<g transform="translate({_f(ombro[0])} {_f(ombro[1])}) scale({dv} 1)"><g>{a_rotate([(s0 + 0.3, -4), (t_up, ang), (t_dn, ang)], 0, 0)}{arm}</g></g></g>')
    aura = (f'<g opacity="0">{a_opacity([(s0 + 0.5, 0), (t_up, 1), (t_dn, 1), (t_dn + 0.15, 0)])}'
            f'<g transform="translate({_f(xv)} {_f(pesc_alto[1])})">'
            '<circle r="10" fill="none" stroke="#9fd8ff" stroke-width="2.4" filter="url(#bl)"><animate attributeName="r" values="8;26" dur="0.55s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.95;0" dur="0.55s" repeatCount="indefinite"/></circle>'
            '<circle r="6" fill="#e6f6ff" opacity="0.55" filter="url(#bl)"/></g>'
            f'<path d="M{_f(ombro[0] + dv * (L - 6) * 0.9)} {_f(ombro[1] - 20)}L{_f(xv)} {_f(pesc_alto[1])}" stroke="#bfe8ff" stroke-width="1.6" stroke-dasharray="3 5" fill="none"><animate attributeName="stroke-dashoffset" from="16" to="0" dur="0.4s" repeatCount="indefinite"/></path></g>')
    return vit + braco + aura, (s0 + 1.5, (xv, GROUND - 190), 1.5, duelo)


def spark(c, t0, big=1.0):
    x, y = c
    rays = "".join(
        f'<line x1="0" y1="0" x2="{30 * math.cos(math.radians(a)):.1f}" y2="{30 * math.sin(math.radians(a)):.1f}" stroke="#fff6c2" stroke-width="2" stroke-linecap="round"/>'
        for a in range(0, 360, 40)
    )
    op = [(t0 - 0.06, 0), (t0, 1), (t0 + 0.34, 0)]
    sc = [(t0 - 0.06, 0.1), (t0, 1.5 * big), (t0 + 0.34, 0.4)]
    ring_op = [(t0 - 0.02, 0), (t0, 0.9), (t0 + 0.45, 0)]
    ring_sc = [(t0 - 0.02, 0.15), (t0 + 0.45, 1.5 * big + 0.6)]
    streak_op = [(t0 - 0.04, 0), (t0, 0.85 * min(big, 1.4)), (t0 + 0.3, 0)]
    return (
        f'<g transform="translate({_f(x)} {_f(y)})">'
        f'<g opacity="0">{a_opacity(streak_op)}<ellipse rx="{_f(70 * big + 40)}" ry="2.6" fill="url(#streak)"/></g>'
        f'<g opacity="0">{a_opacity(op)}<g>{a_scale(sc)}<circle r="20" fill="url(#spark)"/>{rays}</g></g>'
        f'<g opacity="0">{a_opacity(ring_op)}<g>{a_scale(ring_sc)}<circle r="32" fill="none" stroke="#fff6c2" stroke-width="2.5"/></g></g>'
        f"</g>"
    )


def dust(x, t0):
    op = [(t0 - 0.02, 0), (t0, 0.75), (t0 + 0.55, 0)]
    sc = [(t0 - 0.02, 0.3), (t0 + 0.55, 2.2)]
    drift_l = [(t0, 0, 0), (t0 + 0.55, -26, -6)]
    drift_r = [(t0, 0, 0), (t0 + 0.55, 26, -6)]
    return (
        f'<g transform="translate({_f(x)} {GROUND + 2})" opacity="0">{a_opacity(op)}'
        f'<g>{a_translate(drift_l)}<g>{a_scale(sc)}<ellipse rx="14" ry="4" fill="#cdbd9a"/></g></g>'
        f'<g>{a_translate(drift_r)}<g>{a_scale(sc)}<ellipse rx="14" ry="4" fill="#cdbd9a"/></g></g></g>'
    )


def swoosh(f, t, t_prev):
    """Rastro do sabre: arco em volta do ombro, da posicao de preparo ate o ponto do choque."""
    p = f.pivot_w(t)
    th0, th1 = f.theta_at(t_prev), f.theta_at(t)
    def world(th, tt):
        return th if f.f(tt) > 0 else 180 - th
    a0, a1 = world(th0, t_prev), world(th1, t)
    while a1 - a0 > 180:
        a1 -= 360
    while a1 - a0 < -180:
        a1 += 360
    r = f.sc * (f.r0 + f.r1) / 2 * 1.05
    pts = [(p[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / 9)), p[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / 9))) for k in range(10)]
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    op = [(t - 0.34, 0), (t - 0.12, 0.65), (t + 0.04, 0)]
    return f'<path d="{d}" fill="none" stroke="{f.color}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0" filter="url(#bl)">{a_opacity(op)}</path>'


def shock(c, t0, color="#bfe8ff", r=130):
    x, y = c
    out = []
    for k, (dt, w) in enumerate(((0.0, 3.5), (0.14, 2.2), (0.28, 1.4))):
        op = [(t0 + dt - 0.02, 0), (t0 + dt, 0.9), (t0 + dt + 0.55, 0)]
        sc = [(t0 + dt - 0.02, 0.1), (t0 + dt + 0.55, 1.0)]
        out.append(f'<g opacity="0">{a_opacity(op)}<g>{a_scale(sc)}<circle r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/></g></g>')
    return f'<g transform="translate({_f(x)} {_f(y)})">{"".join(out)}</g>'


def bolt_points(p0, p1, rng, n=9, amp=9.0):
    pts = [p0]
    for i in range(1, n):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + rng.uniform(-amp, amp)))
    pts.append(p1)
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def lightning(p0, targets, t0, t1, rng):
    parts = []
    for p1, w in targets:
        ds = [bolt_points(p0, p1, rng) for _ in range(4)]
        anim = f'<animate attributeName="d" values="{";".join(ds + [ds[0]])}" keyTimes="0;0.25;0.5;0.75;1" dur="0.24s" repeatCount="indefinite" calcMode="discrete"/>'
        parts.append(f'<path d="{ds[0]}" fill="none" stroke="#3fa8ff" stroke-width="{w * 3}" stroke-linejoin="round" opacity="0.55" filter="url(#bl)">{anim}</path>')
        parts.append(f'<path d="{ds[0]}" fill="none" stroke="#e6f9ff" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round">{anim}</path>')
    return f'<g opacity="0">{a_opacity([(t0 - 0.05, 0), (t0, 1), (t1, 1), (t1 + 0.05, 0)])}{"".join(parts)}</g>'


def flicker(c, t0, t1):
    frames, t, on = [(t0 - 0.05, 0)], t0, 1
    while t < t1:
        frames.append((t, 1 if on else 0.25))
        on ^= 1
        t += 0.09
    frames.append((t1, 0))
    return f'<g transform="translate({_f(c[0])} {_f(c[1])})"><g opacity="0">{a_opacity(frames)}<circle r="14" fill="url(#spark)"/></g></g>'


# ====================================================================== coreografia
def build_fighters():
    # ---------------- duelo A: Obi-Wan (azul) x Vader (vermelho)
    obi = Fighter(
        "Obi-Wan", 120, 1.0, +1, (24, -142), (44, 132), -90, "#5ab8ff",
        pos=[(0, 120, 0), (0.8, 120, 0), (1.2, 130, 0), (1.4, 130, 0), (1.65, 95, -75), (2.0, 60, 0), (2.5, 60, 0),
             (2.8, 130, -60), (3.1, 240, -72), (3.4, 330, -60), (3.75, 400, 0), (4.3, 400, 0), (5.0, 400, 0),
             (5.35, 415, -60), (5.7, 410, 0), (7.3, 410, 0), (7.6, 395, -45), (8.0, 300, -72), (8.35, 200, -55),
             (8.7, 120, 0), (9.4, 120, 0), (10.0, 150, 0), (10.4, 135, 0), (10.7, 150, -30), (11.0, 175, -70),
             (11.4, 140, -10), (11.7, 125, 0), (12.0, 120, 0)],
        face=[(0, 1), (3.35, -1), (8.1, 1)],
        flip=[(0, 0), (1.4, 0), (1.95, -360), (2.7, -360), (3.05, 0), (5.05, 0), (5.65, 360), (7.55, 360), (8.0, 0),
              (10.5, 0), (10.9, 360)],
    )
    vader = Fighter(
        "Vader", 330, 0.9, -1, (-44, -136), (50, 150), -90, "#ff4a4a",
        pos=[(0, 330, 0), (0.8, 330, 0), (1.2, 300, 0), (1.5, 300, 0), (2.0, 250, 0), (2.35, 230, 0), (3.0, 230, 0),
             (3.8, 232, 0), (4.3, 240, 0), (5.4, 240, 0), (5.9, 250, 0), (6.1, 255, -60), (6.5, 262, -70),
             (6.9, 285, 0), (7.4, 300, 0), (8.5, 320, 0), (9.0, 330, 0), (10.0, 320, 0), (10.4, 310, 0),
             (11.0, 330, 0), (12.0, 330, 0)],
        face=[(0, -1), (3.4, 1), (8.1, -1)],
        flip=[(0, 0), (5.9, 0), (6.3, 360)],
    )
    # ---------------- duelo B: Yoda (verde) x Imperador (vermelho)
    yoda = Fighter(
        "Yoda", 590, 1.0, +1, (12, -46), (40, 98), -45, "#4cff4c",
        pos=[(0, 590, 0), (0.75, 590, 0), (1.0, 610, -60), (1.2, 628, -85), (1.35, 635, -80), (1.65, 645, -25),
             (1.85, 655, 0), (2.8, 665, 0), (3.1, 690, 0), (4.7, 690, 0), (5.0, 720, 0), (5.5, 725, 0), (5.9, 715, 0),
             (6.2, 715, -40), (6.65, 700, -100), (7.05, 690, -85), (7.4, 690, 0), (8.0, 700, 0), (8.9, 690, 0),
             (9.0, 680, -10), (9.3, 640, -60), (9.65, 590, 0), (10.3, 605, 0), (10.6, 590, 0), (10.9, 600, -30),
             (11.1, 615, -60), (11.5, 595, 0), (12.0, 590, 0)],
        face=[(0, 1), (2.7, -1), (8.95, 1)],
        flip=[(0, 0), (0.85, 0), (1.25, 360), (6.25, 360), (6.95, -360), (9.0, -360), (9.55, -720)],
    )
    emp = Fighter(
        "Imperador", 770, 1.0, -1, (-24, -130), (44, 114), -85, "#ff4a4a",
        pos=[(0, 770, 0), (1.5, 770, 0), (1.75, 760, 0), (2.0, 700, -55), (2.35, 640, -72), (2.65, 590, -50),
             (2.95, 560, 0), (7.5, 560, 0), (7.8, 610, -55), (8.2, 700, -72), (8.6, 770, -45), (8.9, 785, 0),
             (9.3, 780, 0), (10.0, 770, 0), (10.3, 750, 0), (10.6, 765, 0), (11.1, 770, 0), (12.0, 770, 0)],
        face=[(0, -1), (2.55, 1), (8.7, -1)],
        flip=[(0, 0), (1.75, 0), (2.4, -360), (7.7, -360), (8.4, 0)],
        pivot2=(-16, -124),
    )
    return obi, vader, yoda, emp


def extend_act2(obi, vader, yoda, emp):
    """Ato 2 (12-24 s): coreografia inedita. Todas as listas terminam no estado inicial para o ciclo fechar."""
    obi.pos += [(12.4, 120, 0), (12.7, 150, -45), (13.0, 170, 0), (13.8, 175, 0), (14.4, 175, 0), (14.8, 260, -105),
                (15.2, 350, -125), (15.6, 440, -45), (15.9, 470, 0), (16.6, 490, 0), (18.2, 490, 0), (18.45, 500, -25),
                (18.9, 520, -10), (19.3, 525, 0), (19.8, 490, -40), (20.1, 480, 0), (20.9, 480, 0), (21.3, 400, -100),
                (21.8, 300, -125), (22.3, 170, -60), (22.7, 120, 0), (24.0, 120, 0)]
    obi.flip += [(14.4, 360), (15.5, 720), (21.2, 720), (22.4, 0)]
    obi.face_f += [(15.3, -1), (22.3, 1)]
    vader.pos += [(12.4, 330, 0), (13.0, 335, 0), (13.8, 345, 0), (14.6, 345, 0), (15.0, 345, 0), (15.6, 300, 0),
                  (16.7, 300, 0), (17.0, 308, -55), (17.2, 314, -75), (17.5, 320, -50), (17.8, 325, 0), (18.3, 325, 0),
                  (19.0, 310, 0), (20.1, 305, 0), (20.9, 310, 0), (21.4, 330, 0), (24.0, 330, 0)]
    vader.flip += [(16.7, 360), (17.5, 720)]
    vader.face_f += [(15.3, 1), (22.1, -1)]
    yoda.pos += [(12.6, 590, 0), (12.9, 615, -75), (13.3, 630, 0), (14.6, 630, 0), (14.9, 660, -90), (15.4, 730, -150),
                 (15.8, 800, -70), (16.1, 840, 0), (16.7, 845, 0), (17.3, 850, 0), (18.5, 850, 0), (18.7, 855, -10),
                 (19.0, 850, 0), (20.7, 850, 0), (21.5, 840, 0), (21.9, 780, -70), (22.2, 700, -130), (22.5, 630, -60),
                 (22.8, 590, 0), (24.0, 590, 0)]
    yoda.flip += [(14.8, -720), (15.8, -1440), (21.8, -1440), (22.7, -2160)]
    yoda.face_f += [(15.4, -1), (22.4, 1)]
    emp.pos += [(12.5, 770, 0), (13.5, 770, 0), (14.3, 780, 0), (14.8, 760, 0), (15.2, 700, 0), (16.0, 700, 0),
                (16.7, 705, 0), (18.0, 700, 0), (18.7, 700, 0), (19.0, 660, -15), (19.4, 640, 0), (19.8, 640, 0),
                (20.8, 650, 0), (21.2, 700, 0), (22.0, 740, 0), (22.8, 770, 0), (24.0, 770, 0)]
    emp.face_f += [(15.5, 1), (22.2, -1)]
    for f in (obi, vader, yoda, emp):
        f.face_f = sorted(f.face_f)
        f.pos = sorted(f.pos, key=lambda x: x[0])
        f.flip = sorted(f.flip, key=lambda x: x[0])


def choreograph(obi, vader, yoda, emp, rng):
    # braços (theta: angulo relativo a frente, negativo = para cima)
    obi.specs += [(0, -40), (0.5, -85), (1.5, -40), (2.0, -75), (2.8, -30), (3.6, -10), (4.9, -40), (5.2, -70),
                  (5.7, -30), (6.2, -80), (6.9, -40), (7.3, -60), (7.9, -85), (9.0, -40), (10.6, -45), (11.5, -40), (12, -40)]
    vader.specs += [(0, -35), (0.6, -70), (1.5, -35), (1.9, -75), (2.8, -35), (3.6, -30), (4.8, -40), (5.0, -5),
                    (5.4, -35), (6.0, -80), (6.9, -35), (7.8, -35), (9.0, -35), (10.6, -40), (11.5, -35), (12, -35)]
    yoda.specs += [(0, -25), (0.7, -60), (1.7, -10), (2.4, -25), (3.0, -70), (3.5, -35), (3.7, -80), (3.95, -85),
                   (4.2, -75), (4.5, -82), (4.75, -78), (5.0, -40), (6.0, -60), (6.6, -85), (7.5, -25), (9.0, -25),
                   (9.9, -60), (10.6, -30), (10.9, -70), (11.5, -25), (12, -25)]
    emp.specs += [(0, 35), (0.9, 10), (1.7, 35), (2.5, 35), (2.9, 0), (3.5, 60), (4.9, 60), (5.5, 35), (6.5, 10),
                  (7.5, 35), (9.6, 35), (10.6, 35), (11.5, 35), (12, 35)]

    # choques do duelo A
    ca = [(1.2, 1.0), (2.35, 1.0), (4.3, 1.3), (6.5, 1.5), (9.4, 1.0), (10.2, 1.0), (11.0, 1.3)]
    for t, big in ca:
        clash(t, obi, vader, big)
    # choques do duelo B
    cb = [(1.35, 1.3), (3.1, 1.0), (7.05, 1.5), (10.3, 1.0), (11.1, 1.2)]
    for t, big in cb:
        clash(t, yoda, emp, big)

    # raio do Imperador (3.8 a 4.85): mao -> ponta do sabre do Yoda erguido
    t_l = 4.0
    yp = yoda.pivot_w(t_l)
    phi = math.radians(180 - (-80))  # Yoda olhando para a esquerda, sabre erguido
    tip = (yp[0] + 98 * math.cos(phi), yp[1] + 98 * math.sin(phi))
    th2 = emp.theta_to(t_l, tip, which=2)
    emp.specs2 += [(0, 90), (3.55, 90), (3.8, th2), (4.0, th2 + 3), (4.2, th2 - 3), (4.4, th2 + 3), (4.6, th2 - 2), (4.8, th2), (5.0, 90), (12, 90)]
    fp = emp.pivot_w(t_l, which=2)
    hand = (fp[0] + 32 * math.cos(math.atan2(tip[1] - fp[1], tip[0] - fp[0])), fp[1] + 32 * math.sin(math.atan2(tip[1] - fp[1], tip[0] - fp[0])))
    body_t = (yoda.x(t_l) - 6, GROUND - 52)
    bolts = lightning(hand, [(tip, 2.6), (body_t, 1.8)], 3.8, 4.85, rng)
    tip_flicker = flicker(tip, 3.8, 4.85)

    # ================= ATO 2
    obi.specs += [(12.6, -70), (13.2, -45), (13.6, -45), (14.1, -45), (14.7, -90), (15.5, -45), (16.3, -45), (16.8, -60),
                  (17.5, -40), (18.2, -40), (18.5, -10), (19.0, -30), (19.6, -70), (20.0, -80), (20.8, -40), (21.4, -60),
                  (22.0, -90), (22.6, -45), (22.9, -80), (24, -40)]
    vader.specs += [(12.6, -70), (13.2, -35), (13.6, -35), (14.1, -35), (14.6, -60), (15.4, -35), (16.3, -35), (16.8, -80),
                    (17.5, -35), (18.1, -35), (18.3, -5), (18.6, -35), (19.6, -45), (20.0, -80), (20.8, -35), (21.6, -35),
                    (22.6, -35), (22.9, -70), (24, -35)]
    yoda.specs += [(12.7, -60), (13.2, -25), (14.0, -30), (14.9, -80), (15.8, -40), (16.3, -25), (17.4, -25), (17.6, -80),
                   (18.7, -80), (18.9, -30), (19.6, -70), (20.2, -30), (20.8, -30), (21.6, -60), (22.5, -40), (22.9, -70),
                   (24, -25)]
    emp.specs += [(12.6, 10), (13.2, 35), (14.0, 20), (14.9, 35), (15.6, 35), (16.3, 10), (17.3, 35), (17.5, 60),
                  (18.7, 60), (19.0, 35), (19.7, 10), (20.3, 35), (21.0, 35), (22.0, 35), (22.9, 10), (24, 35)]
    ca2 = [(13.0, 1.0), (13.4, 1.0), (13.8, 1.3), (16.0, 1.0), (17.2, 1.5), (20.4, 1.5), (23.1, 1.5)]
    cb2 = [(13.5, 1.0), (14.3, 1.0), (16.6, 1.3), (19.9, 1.2), (20.6, 1.3), (23.15, 1.5)]
    for t, big in ca2:
        clash(t, obi, vader, big)
    for t, big in cb2:
        clash(t, yoda, emp, big)
    # Raio do Imperador no sabre do Yoda (17.6 a 18.75), com o Yoda virado para a esquerda
    t_l2 = 17.9
    yp2 = yoda.pivot_w(t_l2)
    phi2 = math.radians(180 - (-80))
    tip2 = (yp2[0] + 98 * math.cos(phi2), yp2[1] + 98 * math.sin(phi2))
    th2b = emp.theta_to(t_l2, tip2, which=2)
    emp.specs2 += [(17.3, 90), (17.6, th2b), (17.8, th2b + 3), (18.0, th2b - 3), (18.2, th2b + 3), (18.4, th2b - 2),
                   (18.6, th2b), (18.8, 90), (24, 90)]
    fp2 = emp.pivot_w(t_l2, which=2)
    ang2 = math.atan2(tip2[1] - fp2[1], tip2[0] - fp2[0])
    hand2 = (fp2[0] + 32 * math.cos(ang2), fp2[1] + 32 * math.sin(ang2))
    body2 = (yoda.x(t_l2) + 6, GROUND - 52)
    bolts2 = lightning(hand2, [(tip2, 2.6), (body2, 1.8)], 17.6, 18.75, rng)
    flicker2 = flicker(tip2, 17.6, 18.75)

    for f in (obi, vader, yoda, emp):
        f.resolve()

    # poeira nos pousos
    for x, t in [(1.85 * 0 + 655, 1.85), (560, 2.95), (400, 3.75), (410, 5.7), (285, 6.9), (120, 8.7), (785, 8.9),
                 (590, 9.65), (125, 11.7), (595, 11.5), (232, 3.8), (330, 9.0)]:
        add_dust(x, t)
    # rastros dos sabres antes de cada choque
    for t, _ in ca:
        SWOOSH.append(swoosh(obi, t, t - 0.4))
        SWOOSH.append(swoosh(vader, t, t - 0.4))
    for t, _ in cb:
        SWOOSH.append(swoosh(yoda, t, t - 0.4))
        SWOOSH.append(swoosh(emp, t, t - 0.4))
    # Forca de Vader em 5.0 empurra o Obi-Wan
    vp = vader.pivot_w(5.0)
    SHOCK.append(shock((vp[0] + 30, vp[1] + 4), 5.0))
    SHOCK_EVENTS.append((vp[0] + 30, vp[1] + 4, 5.0))
    for x, t in [(170, 13.0), (630, 13.3), (470, 15.9), (840, 16.1), (325, 17.8), (525, 19.3), (120, 22.7), (590, 22.8)]:
        add_dust(x, t)
    for t, _ in ca2:
        SWOOSH.append(swoosh(obi, t, t - 0.4))
        SWOOSH.append(swoosh(vader, t, t - 0.4))
    for t, _ in cb2:
        SWOOSH.append(swoosh(yoda, t, t - 0.4))
        SWOOSH.append(swoosh(emp, t, t - 0.4))
    vp2 = vader.pivot_w(18.3)
    SHOCK.append(shock((vp2[0] + 30, vp2[1] + 4), 18.3))
    SHOCK_EVENTS.append((vp2[0] + 30, vp2[1] + 4, 18.3))
    yp3 = yoda.pivot_w(18.75)
    SHOCK.append(shock((yp3[0] - 40, yp3[1] + 4), 18.75, color="#a8f0a8"))
    return bolts, tip_flicker, bolts2, flicker2


def shake_frames(extra):
    frames = [(0, 0, 0)]
    for t, big in extra:
        a = 3 * big
        frames += [(t - 0.02, 0, 0), (t, a, -a * 0.6), (t + 0.05, -a, a * 0.6), (t + 0.1, a * 0.6, -a * 0.3), (t + 0.16, 0, 0)]
    return sorted(frames, key=lambda f: f[0])


def flash_frames(events):
    frames = [(0, 0)]
    for t, v in events:
        frames += [(t - 0.04, 0), (t, v), (t + 0.14, 0)]
    return sorted(frames, key=lambda f: f[0])


def label(cx, text, color):
    return text_path(GOTHIC, text, 15, 3, cx, 322, color, "middle")



# ====================================================================== cinema: camera, camadas, particulas
def cam_layer(k, frames, content):
    """Camada com camera animada. k = fracao do zoom (parallax): 0.25 fundo, 0.6 meio, 1 acao, 1.5 primeiro plano."""
    fr = sorted(frames, key=lambda f: f[0])
    kt = ";".join(_f(t / DUR_CAM, 4) for t, *_ in fr)
    spl = ";".join("0.45 0 0.25 1" for _ in fr[:-1])
    sc = ";".join(_f(1 + (S - 1) * k, 3) for _, S, _, _ in fr)
    tr = ";".join(f"{_f(-(450 + (x - 450) * k))} {_f(-(186 + (y - 186) * k))}" for _, _, x, y in fr)
    anim = lambda typ, vals: (f'<animateTransform attributeName="transform" type="{typ}" values="{vals}" keyTimes="{kt}" '
                              f'keySplines="{spl}" calcMode="spline" dur="{DUR_CAM:g}s" repeatCount="indefinite"/>')
    return f'<g transform="translate(450 186)"><g>{anim("scale", sc)}<g>{anim("translate", tr)}{content}</g></g></g>'


def clamp_focus(S, x, y):
    """Mantem o enquadramento dentro da arena; com zoom menor que 1 (plano geral) centraliza."""
    lo, hi = 450 / S, WORLD_W - 450 / S
    fx = (lo + hi) / 2 if lo > hi else min(max(x, lo), hi)
    lo, hi = 186 / S, H - 186 / S
    fy = (lo + hi) / 2 if lo > hi else min(max(y, lo), hi)
    return (fx, fy)


def burst(c, t0, big, rng):
    """Chuva de faiscas: particulas em arco balistico a partir do ponto de choque."""
    out = []
    n = int(10 + 6 * big)
    for _ in range(n):
        ang = rng.uniform(-math.pi, 0) if rng.random() < 0.8 else rng.uniform(0, math.pi)
        v = rng.uniform(30, 95) * (0.8 + 0.4 * big)
        dx, dy = v * math.cos(ang), v * math.sin(ang)
        life = rng.uniform(0.45, 0.95)
        fall = rng.uniform(40, 90)
        tr = [(t0, 0, 0), (t0 + life * 0.45, dx * 0.62, dy * 0.62 - 6), (t0 + life, dx, dy + fall)]
        op = [(t0 - 0.01, 0), (t0, 1), (t0 + life * 0.7, 0.9), (t0 + life, 0)]
        r = rng.uniform(0.9, 2.1)
        col = rng.choice(["#fff6c2", "#ffd36b", "#ffffff", "#ffb347"])
        out.append(f'<g opacity="0">{a_opacity(op)}<g>{a_translate(tr)}<circle r="{_f(r, 2)}" cx="0" cy="0" fill="{col}"/></g></g>')
    return f'<g transform="translate({_f(c[0])} {_f(c[1])})">{"".join(out)}</g>'


def embers(rng, n, layer_scale, blur=False, width=W):
    out = []
    for i in range(n):
        x = rng.uniform(0, width)
        dur = rng.uniform(7, 14)
        r = rng.uniform(0.7, 1.9) * layer_scale
        sway = rng.uniform(10, 34) * rng.choice([-1, 1])
        col = rng.choice(["#ffb347", "#ff6a52", "#fff0b0", "#9fd8ff"])
        f = ' filter="url(#bl)"' if blur else ""
        out.append(
            f'<circle cx="{_f(x)}" r="{_f(r, 2)}" fill="{col}" opacity="0"{f}>'
            f'<animate attributeName="cy" values="{GROUND + 20};-20" dur="{_f(dur)}s" begin="{_f(-rng.uniform(0, dur))}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{_f(x)};{_f(x + sway)};{_f(x)}" dur="{_f(dur)}s" begin="{_f(-rng.uniform(0, dur))}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.8;0.8;0" keyTimes="0;0.15;0.75;1" dur="{_f(dur)}s" begin="{_f(-rng.uniform(0, dur))}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def a24(frames, attr="opacity"):
    fr = sorted(frames, key=lambda f: f[0])
    if fr[0][0] > 0:
        fr.insert(0, (0.0, fr[0][1]))
    if fr[-1][0] < DUR_CAM:
        fr.append((DUR_CAM, fr[-1][1]))
    vals = ";".join(_f(v, 3) for _, v in fr)
    kt = ";".join(_f(min(t / DUR_CAM, 1.0), 4) for t, _ in fr)
    return f'<animate attributeName="{attr}" values="{vals}" keyTimes="{kt}" dur="{DUR_CAM:g}s" repeatCount="indefinite"/>'



# ====================================================================== duelos clonados: mesma luta, outro tempo, outro lugar
def shift_cont(frames, dt, xoff=0.0):
    """Atrasa em dt segundos uma lista continua [(t, v...)] com o ciclo fechando (valor final = inicial)."""
    src = _norm(frames)
    dt %= DUR
    start = interp(src, (DUR - dt) % DUR)
    pts = []
    for k, (t, *vals) in enumerate(src):
        tn = t + dt
        if tn > DUR + 1e-9:
            tn -= DUR
        pts.append((tn, 0 if k == len(src) - 1 else 1, tuple(vals)))
    pts.sort(key=lambda p: (p[0], p[1]))
    mx = (lambda v: (v[0] + xoff,) + tuple(v[1:])) if xoff else (lambda v: tuple(v))
    out = [(0.0,) + mx(start)] + [(tn,) + mx(v) for tn, _, v in pts] + [(DUR,) + mx(start)]
    return out


def shift_face(face, dt):
    """Atrasa a lista discreta [(t, +1|-1)] de direcao do olhar."""
    dt %= DUR

    def at(t):
        cur = face[0][1]
        for ft, fv in face:
            if ft <= t + 1e-9:
                cur = fv
        return cur
    pts = sorted(((ft + dt) % DUR, fv) for ft, fv in face)
    return [(0.0, at((DUR - dt) % DUR))] + [(t, v) for t, v in pts if t > 1e-9]


def clone_fighter(src, name, color, dt, dx):
    f = Fighter(name, src.bx + dx, src.sc, src.n, src.pv, (src.r0, src.r1), src.cy, color,
                pos=shift_cont(src.pos, dt, xoff=dx), face=shift_face(src.face_f, dt), flip=shift_cont(src.flip, dt),
                pivot2=src.pv2)
    f.theta = shift_cont(src.theta, dt)
    f.alpha = shift_cont(src.alpha, dt)
    return f



# ====================================================================== guerra no ceu: naves, tiros, explosoes e cortes
CORTES = [(2.0, 4.2), (7.0, 9.2), (12.0, 14.2), (17.0, 19.2)]   # (inicio, fim) dos cortes para o espaco


def _p(v):
    return f"{v:.0f}"


def nave_destroyer(L):
    h = L * 0.17
    janelas = "".join(f'<rect x="{_p(-L * 0.40 + i * L * 0.07)}" y="{_p(-h * 0.08 + (i % 3) * 3)}" width="3" height="2" fill="#ffd88a" opacity="0.8"/>' for i in range(10))
    motores = "".join(f'<circle cx="{_p(-L / 2)}" cy="{_p(dy * h)}" r="{_p(h * 0.17)}" fill="url(#motor)"/>' for dy in (-0.22, 0.0, 0.22))
    return (f'<path d="M{_p(-L / 2)} {_p(-h * 0.5)}L{_p(L / 2)} 0L{_p(-L / 2)} {_p(h * 0.5)}Z" fill="#303a49" stroke="#9fc0ff" stroke-opacity="0.55" stroke-width="1.4"/>'
            f'<path d="M{_p(-L / 2)} {_p(-h * 0.18)}L{_p(L * 0.46)} 0L{_p(-L / 2)} {_p(h * 0.18)}Z" fill="#3b4759"/>'
            f'<rect x="{_p(-L * 0.33)}" y="{_p(-h * 0.88)}" width="{_p(L * 0.13)}" height="{_p(h * 0.50)}" rx="3" fill="#343f50" stroke="#9fc0ff" stroke-opacity="0.45"/>'
            f'<rect x="{_p(-L * 0.315)}" y="{_p(-h * 1.08)}" width="{_p(L * 0.05)}" height="{_p(h * 0.22)}" fill="#3c485a"/>{janelas}{motores}')


def nave_tie(sc=1.0):
    hexa = "M0 -22L13 -11L13 11L0 22L-13 11L-13 -11Z"
    painel = f'<path d="{hexa}" fill="#232b38" stroke="#9fc0ff" stroke-opacity="0.55"/><path d="M0 -21L0 21M-11 -9L11 -9M-11 9L11 9" stroke="#3b475a" stroke-width="1"/>'
    return (f'<g transform="scale({sc})"><g transform="translate(-21 0)">{painel}</g><g transform="translate(21 0)">{painel}</g>'
            '<rect x="-21" y="-2" width="42" height="4" fill="#2c3543"/><circle r="9" fill="#2b3442" stroke="#9fc0ff" stroke-opacity="0.5"/><circle cx="3" r="4" fill="#0b0f16"/></g>')


def nave_xwing(sc=1.0):
    motor = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ff7a4a" filter="url(#bl)"/>' for x, y, r in ((-30, -26, 3.2), (-30, 26, 3.2), (-36, -17, 2.6), (-36, 17, 2.6)))
    return (f'<g transform="scale({sc})"><path d="M-36 -3.5L22 -4.5L46 0L22 4.5L-36 3.5Z" fill="#b4bdca" stroke="#fff" stroke-opacity="0.55"/>'
            '<path d="M-22 -3L-34 -27L-27 -28L-6 -4Z M-22 3L-34 27L-27 28L-6 4Z" fill="#9aa4b3" stroke="#e8eef8" stroke-opacity="0.4"/>'
            '<path d="M-26 -2L-40 -17L-35 -19L-14 -3Z M-26 2L-40 17L-35 19L-14 3Z" fill="#8c96a6"/>'
            f'{motor}<path d="M-6 -2L6 -2L8 0L6 2L-6 2Z" fill="#c9515a"/></g>')


def nave_falcao(sc=1.0):
    return (f'<g transform="scale({sc})"><path d="M20 -16L66 -11L66 -5L32 -3Z M20 16L66 11L66 5L32 3Z" fill="#7b8696" stroke="#e8eef8" stroke-opacity="0.45"/>'
            '<circle r="40" fill="#8a95a5" stroke="#e8eef8" stroke-opacity="0.55" stroke-width="1.4"/><circle r="30" fill="#738092"/><circle r="12" fill="#5d6a7b" stroke="#b9c5d6" stroke-opacity="0.5"/>'
            '<path d="M0 -40L0 40M-40 0L40 0M-28 -28L28 28M-28 28L28 -28" stroke="#5a6676" stroke-width="1" opacity="0.6"/>'
            '<rect x="12" y="30" width="46" height="9" rx="4" fill="#8a95a5" stroke="#e8eef8" stroke-opacity="0.45"/><circle cx="56" cy="34.5" r="3.4" fill="#2a3340"/>'
            '<rect x="-46" y="-14" width="8" height="28" fill="#5d6a7b"/><ellipse cx="-47" cy="0" rx="7" ry="15" fill="url(#motor)"/></g>')


def nave_corveta(L=200):
    return (f'<path d="M{_p(-L / 2)} -13L{_p(L * 0.2)} -15L{_p(L * 0.2)} -24L{_p(L / 2)} -24L{_p(L / 2)} 24L{_p(L * 0.2)} 24L{_p(L * 0.2)} 15L{_p(-L / 2)} 13Z" fill="#c9d0db" stroke="#fff" stroke-opacity="0.55"/>'
            f'<rect x="{_p(-L * 0.4)}" y="-3" width="{_p(L * 0.5)}" height="6" fill="#9aa4b3"/>'
            f'<ellipse cx="{_p(-L / 2)}" cy="-7" rx="6" ry="6" fill="url(#motor)"/><ellipse cx="{_p(-L / 2)}" cy="7" rx="6" ry="6" fill="url(#motor)"/>')


def _nave(local, pos, rot=None, op=None, flip=False):
    inner = f'<g transform="scale({-1 if flip else 1} 1)">{local}</g>'
    if rot:
        inner = f'<g>{a_rotate(rot, 0, 0)}{inner}</g>'
    g = f'<g>{a_translate(pos)}{inner}</g>'
    return f'<g opacity="0">{a_opacity(op)}{g}</g>' if op else g


def laser_nave(t0, p0, p1, cor, dur=0.4, comp=38, esp=4.4):
    ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    return (f'<g opacity="0">{a_opacity([(t0 - 0.005, 0), (t0, 1), (t0 + dur, 1), (t0 + dur + 0.01, 0)])}<g>{a_translate([(t0, p0[0], p0[1]), (t0 + dur, p1[0], p1[1])])}'
            f'<g transform="rotate({ang:.1f})"><rect x="{-comp / 2}" y="{-esp * 1.4}" width="{comp}" height="{esp * 2.8}" rx="{esp * 1.4}" fill="{cor}" opacity="0.5" filter="url(#bl)"/>'
            f'<rect x="{-comp / 2 + 3}" y="{-esp / 3:.1f}" width="{comp - 6}" height="{esp * 0.66:.1f}" rx="{esp / 3:.1f}" fill="#fff"/></g></g></g>')


def explosao(c, t0, r=40, dur=0.9):
    rng = random.Random(int(t0 * 100) + int(c[0]))
    deb = ""
    for _ in range(7):
        a = rng.uniform(0, 2 * math.pi)
        v = rng.uniform(40, 100) * r / 40
        deb += (f'<g opacity="0">{a_opacity([(t0, 0), (t0 + 0.03, 1), (t0 + dur, 0)])}<g>{a_translate([(t0, 0, 0), (t0 + dur, v * math.cos(a), v * math.sin(a))])}'
                f'<rect x="-6" y="-1.2" width="12" height="2.4" rx="1.2" fill="#ffb347" transform="rotate({math.degrees(a):.0f})"/></g></g>')
    return (f'<g transform="translate({c[0]:.0f} {c[1]:.0f})"><g opacity="0">{a_opacity([(t0 - 0.02, 0), (t0, 1), (t0 + dur, 0)])}<g>{a_scale([(t0 - 0.02, 0.1), (t0 + dur, 1.7)])}<circle r="{r}" fill="url(#fogo)"/></g></g>'
            f'<g opacity="0">{a_opacity([(t0, 0), (t0 + 0.04, 0.9), (t0 + dur * 0.9, 0)])}<g>{a_scale([(t0, 0.2), (t0 + dur * 0.9, 2.6)])}<circle r="{r * 0.7:.0f}" fill="none" stroke="#ffd9a0" stroke-width="3"/></g></g>{deb}</g>')


def _estrelas(rng, n, t0, t1, deriva):
    pts = "".join(f'<circle cx="{rng.uniform(0, 900 + abs(deriva)):.0f}" cy="{rng.uniform(22, 350):.0f}" r="{rng.uniform(0.5, 1.7):.2f}" fill="#fff" opacity="{rng.uniform(0.4, 0.95):.2f}"/>' for _ in range(n))
    return f'<g>{a_translate([(t0, 0, 0), (t1, deriva, 0)])}{pts}</g>'


def _planeta(cx, cy, r):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#planetaG)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#6aa8ff" stroke-opacity="0.45" stroke-width="2"/>'


def _em(frames, t):
    return interp(frames, t)


def cena_ataque(t0, t1):
    """Tres X-Wings atacam em linha a um Star Destroyer, que responde com turbolasers."""
    rng = random.Random(3)
    d = t1 - t0
    out = [_estrelas(rng, 70, t0, t1, -70), _planeta(130, 440, 210)]
    out.append(_nave(nave_destroyer(640), [(t0, 290, 124), (t1, 380, 134)]))
    for k, (ox, oy, sc) in enumerate(((0, 0, 0.95), (-52, 26, 0.8), (-52, -22, 0.8))):
        pos = [(t0, -130 + ox, 262 + oy), (t1, 1040 + ox, 218 + oy)]
        out.append(_nave(nave_xwing(sc), pos))
        for j in range(4):
            tl = t0 + 0.35 + 0.5 * j + 0.09 * k
            x, y = _em(pos, tl)
            out.append(laser_nave(tl, (x + 34, y - 3), (x + 160 + 24 * j, 156 + 4 * k), "#58ff7a", 0.35))
    for j in range(6):
        tl = t0 + 0.4 + 0.38 * j
        x, y = _em([(t0, -130, 262), (t1, 1040, 218)], tl + 0.35)
        out.append(laser_nave(tl, (330 + 70 * j % 220, 160), (x, y), "#ff3b3b", 0.35, 44, 5))
    for tt, x in ((0.9, 430), (1.5, 360), (2.0, 520)):
        out.append(explosao((x, 152), t0 + tt, 26))
    return "".join(out)


def cena_falcao(t0, t1):
    """A Millennium Falcon, vista de cima, e perseguida por TIEs e derruba dois deles."""
    rng = random.Random(5)
    out = [_estrelas(rng, 60, t0, t1, -240)]
    for i in range(9):
        y, x0, r = rng.uniform(40, 330), rng.uniform(300, 1100), rng.uniform(8, 26)
        pts = " ".join(f"{r * math.cos(a) * rng.uniform(0.7, 1.1):.0f},{r * math.sin(a) * rng.uniform(0.7, 1.1):.0f}" for a in [k * math.pi / 3.5 for k in range(7)])
        out.append(f'<g>{a_translate([(t0, x0, y), (t1, x0 - 620, y + 10)])}<polygon points="{pts}" fill="#2a303c" stroke="#7f95b8" stroke-opacity="0.45"/></g>')
    falcao = [(t0, 270, 200), (t0 + 0.8, 340, 176), (t0 + 1.6, 410, 214), (t1, 480, 188)]
    out.append(_nave(nave_falcao(1.35), falcao, rot=[(t0, 0), (t0 + 0.8, -9), (t0 + 1.6, 8), (t1, -3)]))
    ties = [((t0, 10, 188), (t1, 215, 190), 1.2), ((t0, -60, 236), (t1, 150, 242), 1.85), ((t0, -10, 142), (t1, 175, 158), None)]
    for k, (a, b, morre) in enumerate(ties):
        pos = [a, b]
        op = [(t0 - 0.01, 1), (morre, 1), (morre + 0.02, 0)] if morre is not None and False else None
        if morre is not None:
            op = [(0, 1), (t0 + morre - 0.01, 1), (t0 + morre, 0), (24, 0)]
        out.append(_nave(nave_tie(1.0 - 0.1 * k), pos, op=op))
        for j in range(4):
            tl = t0 + 0.3 + 0.55 * j + 0.13 * k
            if morre is not None and tl > t0 + morre - 0.3:
                break
            x, y = _em(pos, tl)
            fx, fy = _em(falcao, tl + 0.4)
            out.append(laser_nave(tl, (x + 26, y), (fx + 60 + 10 * j, fy - 18 + 36 * (j % 2) + 4), "#ff3b3b", 0.4, 30, 3.6))
        if morre is not None:
            x, y = _em(pos, t0 + morre)
            fx, fy = _em(falcao, t0 + morre - 0.3)
            out.append(laser_nave(t0 + morre - 0.38, (fx - 20, fy), (x, y), "#9fe8ff", 0.36, 44, 4))
            out.append(explosao((x, y), t0 + morre, 34))
    return "".join(out)


def cena_corveta(t0, t1):
    """Um Star Destroyer persegue uma corveta rebelde, que e atingida e explode."""
    rng = random.Random(7)
    out = [_estrelas(rng, 60, t0, t1, -80), _planeta(760, 470, 190)]
    dest = [(t0, 760, 238), (t1, 680, 246)]
    out.append(_nave(nave_destroyer(820), dest, flip=True))
    corv = [(t0, 340, 190), (t1, 205, 184)]
    op = [(0, 1), (t0 + 1.8, 1), (t0 + 1.82, 0), (24, 0)]
    out.append(_nave(nave_corveta(190), corv, rot=[(t0, 0), (t1, -4)], op=op, flip=True))
    for j in range(7):
        tl = t0 + 0.2 + 0.32 * j
        if tl > t0 + 1.6:
            break
        x, y = _em(corv, tl + 0.4)
        out.append(laser_nave(tl, (_em(dest, tl)[0] - 395, 244 - 8 * (j % 3)), (x + 20, y + 6 * (j % 2)), "#ff3b3b", 0.4, 46, 5.2))
        if j % 2 == 0:
            out.append(explosao((x + 24, y + 2), tl + 0.4, 18, 0.6))
    for j in range(3):
        tl = t0 + 0.5 + 0.55 * j
        out.append(laser_nave(tl, (_em(corv, tl)[0] + 100, 188), (_em(dest, tl + 0.4)[0] - 300, 226), "#58ff7a", 0.4, 30, 3.6))
    x, y = _em(corv, t0 + 1.8)
    out.append(explosao((x, y), t0 + 1.8, 62, 1.1))
    out.append(explosao((x - 40, y + 8), t0 + 1.95, 40, 0.9))
    return "".join(out)


def cena_combate(t0, t1):
    """Dogfight: X-Wings e TIEs se cruzam em alta velocidade, com tiros e explosoes."""
    rng = random.Random(9)
    d = t1 - t0
    out = [_estrelas(rng, 80, t0, t1, -300), _planeta(780, 450, 200)]
    mortos = []
    for k in range(4):
        y = 70 + 62 * k + rng.uniform(-12, 12)
        a = (t0 - 0.2 * k, -120 - 70 * k, y + 20)
        b = (t1, 1060, y - 26)
        out.append(_nave(nave_xwing(0.85), [a, b]))
        for j in range(3):
            tl = t0 + 0.25 + 0.7 * j + 0.17 * k
            x0, y0 = _em([a, b], tl)
            out.append(laser_nave(tl, (x0 + 36, y0), (x0 + 330, y0 - 16 + 30 * (j % 2)), "#58ff7a", 0.45, 42, 4.4))
    for k in range(7):
        y = 60 + 44 * k + rng.uniform(-10, 10)
        morre = [0.7, 1.2, 1.55, 2.0, None, None, None][k]
        a = (t0 - 0.12 * k, 1060 + 60 * k, y - 16)
        b = (t1, -140, y + 18)
        op = [(0, 1), (t0 + morre - 0.01, 1), (t0 + morre, 0), (24, 0)] if morre is not None else None
        out.append(_nave(nave_tie(0.85), [a, b], op=op, flip=True))
        for j in range(2):
            tl = t0 + 0.2 + 0.8 * j + 0.15 * k
            if morre is not None and tl > t0 + morre - 0.2:
                continue
            x0, y0 = _em([a, b], tl)
            out.append(laser_nave(tl, (x0 - 26, y0), (x0 - 320, y0 + 10 - 24 * (j % 2)), "#ff3b3b", 0.45, 36, 4))
        if morre is not None:
            x0, y0 = _em([a, b], t0 + morre)
            out.append(explosao((x0, y0), t0 + morre, 30))
    return "".join(out)


def corte_espacial(t0, t1, conteudo):
    """Corte de camera para o espaco: tela cheia, com fusao rapida na entrada e na saida."""
    return (f'<g opacity="0">{a_opacity([(t0 - 0.09, 0), (t0, 1), (t1, 1), (t1 + 0.09, 0)])}<rect width="{W}" height="{H}" fill="url(#espacoG)"/>{conteudo}</g>')


def ambiente_ceu():
    """Naves miudas atravessando o fundo da arena (aparecem nos planos gerais)."""
    rng = random.Random(23)
    out = ""
    for k in range(7):
        y = rng.uniform(26, 150)
        x0 = rng.uniform(-80, 300)
        tipo = nave_tie(0.22) if k % 2 == 0 else nave_xwing(0.22)
        pos = [(0, x0, y), (24, x0 + rng.uniform(900, 1300), y + rng.uniform(-30, 30))]
        out += _nave(tipo, pos, op=[(0, 0), (2, 1), (22, 1), (24, 0)])
    out += _nave(nave_destroyer(300), [(0, -200, 70), (24, 1500, 90)], op=[(0, 0), (1, 0.85), (23, 0.85), (24, 0)])
    return out


def camera_arena(impacts, blocos=()):
    """Roteiro da camera para varios duelos simultaneos. impacts = [(t, ponto, forca, duelo)].

    Abre em plano geral, corta de um duelo para outro (o menos mostrado primeiro), aproxima antes de cada choque,
    segura a imagem e fecha em plano geral no climax. Devolve (quadros da camera, choques enquadrados)."""
    wide = (1250, 192)   # centro do conjunto dos quatro duelos
    centro = {}
    for _, c, _, d in impacts:
        centro.setdefault(d, []).append(c[0])
    centro = {d: sum(v) / len(v) for d, v in centro.items()}
    raw = [(0.0, 0.38, wide), (2.1, 0.38, wide)]
    shots, vistos, ultimo, t_cur = [], {d: 0 for d in centro}, None, 3.0
    while t_cur < 21.0:
        cand = [i for i in impacts if t_cur + 0.65 <= i[0] <= min(t_cur + 2.3, 21.9) and i[2] >= 1.0 and i[3] != ultimo
                and not any(b0 - 0.6 < i[0] < b1 + 0.1 for b0, b1 in blocos)]
        if not cand:
            t_cur += 0.4
            continue
        cand.sort(key=lambda i: (vistos[i[3]], -i[2], i[0]))
        t, c, big, d = cand[0]
        vistos[d] += 1
        ultimo = d
        zoom = 1.9 + 0.2 * min(big, 1.5)
        raw += [(t - 0.75, 1.3, (centro[d], 196)), (t - 0.12, zoom, c), (t + 0.5, zoom, c)]
        shots.append((t, big))
        t_cur = t + 0.9
    raw += [(22.4, 0.38, wide), (24.0, 0.38, wide)]
    out = []
    for t, S, f in raw:
        x, y = clamp_focus(S, *f)
        out.append((t, S, x, y))
    out.sort(key=lambda q: q[0])
    for i in range(1, len(out)):
        if out[i][0] <= out[i - 1][0]:
            out[i] = (out[i - 1][0] + 0.01,) + out[i][1:]
    return out, shots


def camera_script(I):
    """Roteiro da camera (t, zoom, foco). I[t] = ponto de cada choque. Ato 1 (0-12 s) e ato 2 (12-24 s)."""
    push = (350, 232)      # Forca de Vader (ato 1)
    bolt = (655, 178)      # Raio do Imperador no sabre do Yoda (ato 1)
    bolt2 = (815, 176)     # idem (ato 2)
    wide = (450, 186)
    raw = [
        (0.0, 1.0, wide), (0.8, 1.25, (330, 200)), (1.1, 1.95, I[1.2]), (1.75, 1.95, I[1.2]), (2.1, 1.35, (240, 200)),
        (2.3, 2.05, I[2.35]), (2.85, 2.05, I[2.35]), (3.4, 1.25, (450, 190)), (3.75, 1.85, bolt), (4.85, 1.85, bolt),
        (5.0, 2.15, push), (5.5, 2.15, push), (6.0, 1.3, (400, 210)), (6.45, 2.2, I[6.5]), (6.95, 2.2, I[6.5]),
        (7.2, 1.4, (450, 195)), (9.3, 1.9, I[9.4]), (9.9, 1.55, (450, 200)), (10.25, 1.85, I[10.3]), (10.7, 1.8, I[11.0]),
        (11.4, 1.5, (450, 192)), (11.9, 1.0, wide),
        # ---- ato 2
        (12.0, 1.0, wide), (12.6, 1.45, (250, 196)), (12.95, 2.0, I[13.0]), (13.9, 2.0, I[13.8]), (14.3, 1.5, (270, 190)),
        (15.0, 1.6, (350, 165)), (15.7, 1.55, (410, 195)), (15.95, 2.1, I[16.0]), (16.3, 2.1, I[16.0]),
        (16.55, 2.15, I[16.6]), (17.0, 2.0, I[16.6]), (17.1, 2.2, I[17.2]), (17.4, 2.2, I[17.2]),
        (17.6, 1.95, bolt2), (18.7, 1.95, bolt2), (18.85, 1.6, (700, 190)), (19.2, 1.5, (700, 196)),
        (19.85, 1.95, I[19.9]), (20.1, 1.6, (450, 196)), (20.35, 2.25, I[20.4]), (20.8, 2.0, I[20.6]),
        (21.2, 1.4, (450, 190)), (22.1, 1.3, (450, 170)), (22.7, 1.1, (450, 188)), (23.0, 1.0, wide), (24.0, 1.0, wide),
    ]
    out = []
    for t, S, f in raw:
        if S is None:
            continue
        x, y = clamp_focus(S, *f)
        out.append((t, S, x, y))
    out.sort(key=lambda f: f[0])
    # tempos estritamente crescentes
    for i in range(1, len(out)):
        if out[i][0] <= out[i - 1][0]:
            out[i] = (out[i - 1][0] + 0.01,) + out[i][1:]
    return out

DEFS_OLD = f"""
<filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.5"/></filter>
<filter id="rimBlue" x="-25%" y="-25%" width="150%" height="150%"><feColorMatrix in="SourceGraphic" type="matrix" values="0.13 0 0 0 0  0 0.17 0 0 0  0 0 0.28 0 0  0 0 0 1 0" result="dark"/><feOffset in="SourceAlpha" dx="-2.4" dy="1.3" result="off"/><feComposite in="SourceAlpha" in2="off" operator="out" result="edge"/><feFlood flood-color="#7fdcff" flood-opacity="0.95" result="c"/><feComposite in="c" in2="edge" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="0.7" result="rimb"/><feMerge><feMergeNode in="dark"/><feMergeNode in="rimb"/></feMerge></filter>
<filter id="rimGreen" x="-25%" y="-25%" width="150%" height="150%"><feColorMatrix in="SourceGraphic" type="matrix" values="0.12 0 0 0 0  0 0.22 0 0 0  0 0 0.14 0 0  0 0 0 1 0" result="dark"/><feOffset in="SourceAlpha" dx="-2.4" dy="1.3" result="off"/><feComposite in="SourceAlpha" in2="off" operator="out" result="edge"/><feFlood flood-color="#8dff96" flood-opacity="0.95" result="c"/><feComposite in="c" in2="edge" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="0.7" result="rimb"/><feMerge><feMergeNode in="dark"/><feMergeNode in="rimb"/></feMerge></filter>
<filter id="rimRed" x="-25%" y="-25%" width="150%" height="150%"><feColorMatrix in="SourceGraphic" type="matrix" values="0.26 0 0 0 0  0 0.11 0 0 0  0 0 0.13 0 0  0 0 0 1 0" result="dark"/><feOffset in="SourceAlpha" dx="2.4" dy="1.3" result="off"/><feComposite in="SourceAlpha" in2="off" operator="out" result="edge"/><feFlood flood-color="#ff6a52" flood-opacity="0.95" result="c"/><feComposite in="c" in2="edge" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="0.7" result="rimb"/><feMerge><feMergeNode in="dark"/><feMergeNode in="rimb"/></feMerge></filter>
<linearGradient id="colG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e1730"/><stop offset="1" stop-color="#070b18"/></linearGradient>
<linearGradient id="fogG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6f8fd8" stop-opacity="0"/><stop offset="1" stop-color="#6f8fd8" stop-opacity="0.22"/></linearGradient>
<linearGradient id="shaftB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4bd5ee" stop-opacity="0.16"/><stop offset="1" stop-color="#4bd5ee" stop-opacity="0"/></linearGradient>
<linearGradient id="shaftR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3a3a" stop-opacity="0.16"/><stop offset="1" stop-color="#ff3a3a" stop-opacity="0"/></linearGradient>

<radialGradient id="spark"><stop offset="0" stop-color="#fff"/><stop offset="0.4" stop-color="#ffe81f"/><stop offset="1" stop-color="#ffe81f" stop-opacity="0"/></radialGradient>
<linearGradient id="streak" x1="0" x2="1"><stop offset="0" stop-color="#9fd8ff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#9fd8ff" stop-opacity="0"/></linearGradient>
<linearGradient id="bgD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03050c"/><stop offset="1" stop-color="#101a3a"/></linearGradient>
<linearGradient id="floorD" x1="0" x2="1"><stop offset="0" stop-color="#4bd5ee" stop-opacity="0"/><stop offset="0.5" stop-color="#ffe81f" stop-opacity="0.45"/><stop offset="1" stop-color="#ff2a2a" stop-opacity="0"/></linearGradient>
<linearGradient id="shoot" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
<radialGradient id="glowL"><stop offset="0" stop-color="#4bd5ee" stop-opacity="0.22"/><stop offset="1" stop-color="#4bd5ee" stop-opacity="0"/></radialGradient>
<radialGradient id="glowR"><stop offset="0" stop-color="#ff2a2a" stop-opacity="0.22"/><stop offset="1" stop-color="#ff2a2a" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.6"/></radialGradient>
<clipPath id="cpD"><rect width="{W}" height="{H}" rx="14"/></clipPath>
"""
PLANET_VAR = f"""<circle cx="118" cy="62" r="50" fill="#0b1633" stroke="#2c4fa8" stroke-opacity="0.55" stroke-width="1.5"/><circle cx="104" cy="52" r="46" fill="#0f2150" opacity="0.5"/>"""
COLUNAS_VAR = f"""<rect x="14" y="44" width="30" height="246" fill="url(#colG)" opacity="0.92"/><rect x="92" y="72" width="22" height="218" fill="url(#colG)" opacity="0.92"/><rect x="176" y="52" width="28" height="238" fill="url(#colG)" opacity="0.92"/><rect x="268" y="82" width="20" height="208" fill="url(#colG)" opacity="0.92"/><rect x="376" y="38" width="34" height="252" fill="url(#colG)" opacity="0.92"/><rect x="468" y="76" width="22" height="214" fill="url(#colG)" opacity="0.92"/><rect x="556" y="48" width="30" height="242" fill="url(#colG)" opacity="0.92"/><rect x="654" y="86" width="22" height="204" fill="url(#colG)" opacity="0.92"/><rect x="742" y="42" width="34" height="248" fill="url(#colG)" opacity="0.92"/><rect x="836" y="68" width="26" height="222" fill="url(#colG)" opacity="0.92"/><polygon points="140,0 200,0 300,290 70,290" fill="url(#shaftB)"/><polygon points="720,0 780,0 880,290 650,290" fill="url(#shaftR)"/><rect x="0" y="150" width="900" height="140" fill="url(#fogG)"/>"""


EXTRA_DEFS = """<linearGradient id="pisoG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1838"/><stop offset="0.35" stop-color="#070d22"/><stop offset="1" stop-color="#04060e"/></linearGradient>
<linearGradient id="espacoG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#02040a"/><stop offset="1" stop-color="#0a1530"/></linearGradient>
<radialGradient id="planetaG" cx="0.4" cy="0.35" r="0.8"><stop offset="0" stop-color="#2a5fb0"/><stop offset="0.6" stop-color="#0f2a5e"/><stop offset="1" stop-color="#060d22"/></radialGradient>
<radialGradient id="fogo"><stop offset="0" stop-color="#fff6d8"/><stop offset="0.3" stop-color="#ffd36b"/><stop offset="0.65" stop-color="#ff7a2a" stop-opacity="0.8"/><stop offset="1" stop-color="#ff3a1a" stop-opacity="0"/></radialGradient>
<radialGradient id="motor"><stop offset="0" stop-color="#e6f6ff"/><stop offset="0.4" stop-color="#6fc0ff"/><stop offset="1" stop-color="#2a6cff" stop-opacity="0"/></radialGradient>
<radialGradient id="hitL"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.6"/><stop offset="0.4" stop-color="#ff9a3a" stop-opacity="0.2"/><stop offset="1" stop-color="#ff5a2a" stop-opacity="0"/></radialGradient>
<linearGradient id="flare" x1="0" x2="1"><stop offset="0" stop-color="#7fdcff" stop-opacity="0"/><stop offset="0.5" stop-color="#e8fbff" stop-opacity="1"/><stop offset="1" stop-color="#7fdcff" stop-opacity="0"/></linearGradient>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.9 -0.35"/></filter>
<filter id="rimWhite" x="-25%" y="-25%" width="150%" height="150%"><feColorMatrix in="SourceGraphic" type="matrix" values="0.62 0 0 0 0  0 0.64 0 0 0  0 0 0.72 0 0  0 0 0 1 0" result="dark"/><feOffset in="SourceAlpha" dx="-2.2" dy="1.2" result="off"/><feComposite in="SourceAlpha" in2="off" operator="out" result="edge"/><feFlood flood-color="#dff0ff" flood-opacity="0.95" result="c"/><feComposite in="c" in2="edge" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="0.6" result="rimb"/><feMerge><feMergeNode in="dark"/><feMergeNode in="rimb"/></feMerge></filter>
<filter id="rimPurple" x="-25%" y="-25%" width="150%" height="150%"><feColorMatrix in="SourceGraphic" type="matrix" values="0.20 0 0 0 0  0 0.12 0 0 0  0 0 0.28 0 0  0 0 0 1 0" result="dark"/><feOffset in="SourceAlpha" dx="-2.4" dy="1.3" result="off"/><feComposite in="SourceAlpha" in2="off" operator="out" result="edge"/><feFlood flood-color="#d6a0ff" flood-opacity="0.95" result="c"/><feComposite in="c" in2="edge" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="0.7" result="rimb"/><feMerge><feMergeNode in="dark"/><feMergeNode in="rimb"/></feMerge></filter>
"""


def build():
    rng = random.Random(21)
    names = T["duel_names"]
    IMPACTS.clear(), DUSTS.clear(), SWOOSH.clear(), SHOCK.clear(), DUST_EVENTS.clear(), SHOCK_EVENTS.clear()
    obi, vader, yoda, emp = build_fighters()
    extend_act2(obi, vader, yoda, emp)
    bolts, tip_flicker, bolts2, flicker2 = choreograph(obi, vader, yoda, emp, rng)

    # ---- duelos C (Mace Windu x Darth Maul) e D (Anakin x Darth Tyranus): a coreografia do duelo A, defasada no tempo e no espaco
    A_TIMES = {1.2, 2.35, 4.3, 6.5, 9.4, 10.2, 11.0, 13.0, 13.4, 13.8, 16.0, 17.2, 20.4, 23.1}
    a_impacts = [(t, c, big) for t, c, big in IMPACTS if round(t, 2) in A_TIMES]
    tagged = [(t, c, big, "A" if round(t, 2) in A_TIMES else "B") for t, c, big in IMPACTS]
    elenco = {"C": (("MACE WINDU", "#b45cff", glow_mace, body_mace, "rimPurple", "#b45cff", "mace", "#C58CFF"),
                    ("DARTH MAUL", "#ff2a2a", glow_maul, body_maul, "rimRed", "#ff3a3a", "maul", "#FF6B6B")),
              "D": (("ANAKIN SKYWALKER", "#3d8bff", glow_anakin, body_anakin, "rimBlue", "#3d8bff", "anakin", "#6FA8FF"),
                    ("DARTH TYRANUS", "#ff5a2a", glow_dooku, body_dooku, "rimRed", "#ff3a3a", "tyranus", "#FF7A4A"))}
    extras = []
    duelistas = {"A": (obi, vader)}
    giros = {}
    for (duelo, dx, dt) in (("C", DUELOS_DX[0], DUELOS_DT[0]), ("D", DUELOS_DX[1], DUELOS_DT[1])):
        (jn, jc, jglow, jbody, jrim, jpool, jkey, jlab), (sn, sc_, sglow, sbody, srim, spool, skey, slab) = elenco[duelo]
        jedi = clone_fighter(obi, jn, jc, dt, dx)
        sith = clone_fighter(vader, sn, sc_, dt, dx)
        duelistas[duelo] = (jedi, sith)
        tempos_choque = sorted((t + dt) % DUR for t, c, big in a_impacts)
        giros[duelo] = [(a + 0.5, b - 0.4) for a, b in zip(tempos_choque, tempos_choque[1:]) if b - a > 1.5][:4]
        for t, c, big in a_impacts:
            tn = (t + dt) % DUR
            IMPACTS.append((tn, (c[0] + dx, c[1]), big))
            tagged.append((tn, (c[0] + dx, c[1]), big, duelo))
            SWOOSH.append(swoosh(jedi, tn, (tn - 0.4) % DUR))
            SWOOSH.append(swoosh(sith, tn, (tn - 0.4) % DUR))
        for x, t in DUST_EVENTS:
            if x < 540:
                DUSTS.append(dust(x + dx, (t + dt) % DUR))
        for x, y, t in SHOCK_EVENTS:
            SHOCK.append(shock((x + dx, y), (t + dt) % DUR))
        nome_j = names.get(jkey, jn)
        nome_s = names.get(skey, sn)
        extras.append(jedi.render(jbody(jedi.alpha), jglow(jedi.alpha), jrim, jpool, nome_j, jlab))
        sglow_arm = sglow(sith.alpha, giros[duelo]) if skey == "maul" else sglow(sith.alpha)
        extras.append(sith.render(sbody(sith.alpha), sglow_arm, srim, spool, nome_s, slab))

    bodies = [
        obi.render(body_obi(obi.alpha), glow_obi(obi.alpha), "rimBlue", "#4bd5ee", names["obi"], "#4BD5EE"),
        vader.render(body_vader(vader.alpha), glow_vader(vader.alpha), "rimRed", "#ff3a3a", names["vader"], "#FF6B6B"),
        yoda.render(body_yoda(yoda.alpha), glow_yoda(yoda.alpha), "rimGreen", "#4cff4c", names["yoda"], "#8FE08A"),
        emp.render(body_emperor(emp.alpha, emp.alpha2), glow_emperor(emp.alpha), "rimRed", "#ff3a3a", names["emp"], "#FF5A5A"),
    ] + extras

    forca_svg = []
    inicio_esq = {"A": 9.0, "C": 3.0, "D": 12.0}
    inicio_suf = {"A": 3.0, "C": 8.0, "D": 4.0}
    for duelo, (jd, sd_) in duelistas.items():
        w = pick_window(jd, 3.5, 420, inicio_esq[duelo])
        if w:
            svg_e, ev = esquadrao(jd, w[0], duelo)
            forca_svg.append(svg_e)
            tagged.append(ev)
        w = pick_window(sd_, 3.7, 70, inicio_suf[duelo])
        if w:
            svg_s, ev = sufocar(sd_, w[0], duelo)
            forca_svg.append(svg_s)
            tagged.append(ev)
    sparks = "".join(spark(c, t, big) for t, c, big in IMPACTS)
    bursts = "".join(burst(c, t, big, random.Random(int(t * 100))) for t, c, big in IMPACTS)
    cam, shots = camera_arena(tagged, CORTES)
    big_hits = [(t, big) for t, big in shots if big >= 1.0]
    flashes = [(t, 0.04 + 0.025 * big) for t, big in shots if big >= 1.3]

    lights = "".join(
        f'<g transform="translate({_f(c[0])} {_f(c[1])})" opacity="0">{a_opacity([(t - 0.03, 0), (t, 0.30 * min(big, 1.5)), (t + 0.4, 0)])}<ellipse rx="{_f(95 * big + 40)}" ry="{_f(62 * big + 28)}" fill="url(#hitL)"/></g>'
        for t, c, big in IMPACTS)
    streaks = "".join(
        f'<rect x="0" y="183" width="{W}" height="6" fill="url(#flare)" opacity="0">{a24([(t - 0.03, 0), (t, 0.9), (t + 0.35, 0)])}</rect>'
        for t, big in shots if big >= 1.0)

    glows = ""
    for dx in (0, *DUELOS_DX):
        glows += (f'<ellipse cx="{150 + dx}" cy="262" rx="150" ry="85" fill="url(#glowL)"/><ellipse cx="{320 + dx}" cy="262" rx="150" ry="85" fill="url(#glowR)"/>')
    glows += '<ellipse cx="610" cy="262" rx="150" ry="85" fill="url(#glowL)"/><ellipse cx="770" cy="262" rx="150" ry="85" fill="url(#glowR)"/>'

    fixed_world = "".join(bodies)
    fx_world = f"{''.join(SWOOSH)}{''.join(DUSTS)}{bolts}{tip_flicker}{bolts2}{flicker2}{''.join(SHOCK)}{sparks}{bursts}"

    # ---- cenario em camadas (parallax): fundo, meio, acao e primeiro plano
    far = ""
    for k in range(3):
        far += f'<g transform="translate({k * 900} 0)">{starfield(random.Random(40 + k), 90)}</g>'
    far += PLANET_VAR + '<g transform="translate(1180 20) scale(0.7)">' + PLANET_VAR + "</g>"
    far += ambiente_ceu()
    cr = random.Random(11)
    colunas = COLUNAS_VAR
    x = 900
    while x < 2300:
        y = cr.randint(36, 92)
        w_ = cr.choice([20, 22, 26, 30, 34])
        colunas += f'<rect x="{x}" y="{y}" width="{w_}" height="{GROUND - y}" fill="url(#colG)" opacity="0.92"/>'
        x += cr.randint(70, 110)
    for sx, cor in ((1020, "shaftB"), (1500, "shaftR"), (1950, "shaftB"), (2200, "shaftR")):
        colunas += f'<polygon points="{sx},0 {sx + 60},0 {sx + 160},{GROUND} {sx - 70},{GROUND}" fill="url(#{cor})"/>'
    colunas += f'<rect x="900" y="150" width="1500" height="140" fill="url(#fogG)"/>'
    mid = (f'{colunas}<rect x="-40" y="{GROUND + 1}" width="{WORLD_W + 80}" height="2" fill="url(#floorD)"/>'
           f'{embers(random.Random(5), 36, 1.0, width=2300)}')
    piso = (f'<rect x="-200" y="{GROUND + 1}" width="{WORLD_W + 400}" height="700" fill="url(#pisoG)"/>'
            + "".join(f'<line x1="-200" y1="{GROUND + dy}" x2="{WORLD_W + 200}" y2="{GROUND + dy}" stroke="#4bd5ee" stroke-opacity="{op}" stroke-width="1"/>'
                      for dy, op in ((10, 0.22), (26, 0.16), (52, 0.11), (96, 0.07), (170, 0.045), (300, 0.025))))
    main = f"{piso}{glows}{lights}{fixed_world}{''.join(forca_svg)}{fx_world}"
    fore = ""
    fr = random.Random(17)
    xf = -100
    while xf < 3900:
        wf = fr.randint(60, 110)
        fore += f'<rect x="{xf}" y="{fr.randint(10, 46)}" width="{wf}" height="340" fill="#04060d" opacity="0.92" filter="url(#bl)"/>'
        xf += fr.randint(560, 760)
    fore += f'<rect x="-60" y="300" width="4000" height="80" fill="#03050a" opacity="0.55" filter="url(#bl)"/>'
    fore += embers(random.Random(9), 22, 2.0, blur=True, width=3900)

    cortes_svg = "".join(corte_espacial(a, b, f(a, b)) for (a, b), f in zip(CORTES, (cena_ataque, cena_falcao, cena_corveta, cena_combate)))
    climax = [
        f'<circle cx="450" cy="186" r="40" fill="none" stroke="#fff" stroke-width="5" opacity="0">'
        f'{a24([(23.0, 0), (23.05, 0.95), (23.7, 0)])}<animate attributeName="r" values="40;40;760" keyTimes="0;{_f(23.05 / DUR_CAM, 4)};{_f(23.7 / DUR_CAM, 4)}" dur="{DUR_CAM:g}s" repeatCount="indefinite"/></circle>',
        f'<rect width="{W}" height="{H}" fill="#fff" opacity="0">{a24([(23.0, 0), (23.07, 0.4), (23.45, 0)])}</rect>',
    ]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{T["alt_duel"]}">
<title>{T["alt_duel"]}</title>
<defs>{DEFS_OLD}
{EXTRA_DEFS}</defs>
<g clip-path="url(#cpD)">
<rect width="{W}" height="{H}" fill="url(#bgD)"/>
<g>{a_translate(shake_frames(big_hits))}
{cam_layer(0.25, cam, far)}
{cam_layer(0.6, cam, mid)}
{cam_layer(1.0, cam, main)}
{cam_layer(1.3, cam, fore)}
</g>
{cortes_svg}
{streaks}
{"".join(climax)}
<rect width="{W}" height="{H}" fill="#0a2a6a" opacity="0.05"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/>
<rect width="{W}" height="{H}" fill="#fff" opacity="0">{a_opacity(flash_frames(flashes))}</rect>
<rect width="{W}" height="{H}" filter="url(#grain)" opacity="0.035"/>
<rect width="{W}" height="22" fill="#000"/><rect y="{H - 22}" width="{W}" height="22" fill="#000"/>
<rect width="{W}" height="{H}" fill="#000" opacity="1">{a24([(0, 1), (0.7, 0), (23.3, 0), (24, 1)])}</rect>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="{YELLOW}" stroke-opacity="0.45"/>
</svg>
"""
    (OUT / "_duelo_parte.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    build()
    print("parte do duelo", (OUT / "_duelo_parte.svg").stat().st_size // 1024, "KB")
