#!/usr/bin/env python3
"""Desenha as camadas SVG da cena da casa (img/cena/*.svg).

Só é necessário para redesenhar a ilustração: o site usa os SVGs prontos.
A casa é um modelo 3D simples, em metros, projetado em perspectiva:
x = direita, y = altura, z = profundidade (0 = muro da frente, negativo = rua).
Uso: python3 ferramentas/gerar_cena.py
"""
import math
import os
import random

SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "cena")

CENAS = {
    # quintal | casa | garagem: limites em x
    "larga": dict(w=2000, h=900, f=1330, eye=(-5.2, 7.6, -17.5), ox=742, hor=196,
                  esq=-9.0, casa=-3.0, gar=4.0, dir=8.6, centro=1.0),
    "alta": dict(w=900, h=900, f=1120, eye=(-3.2, 13.2, -26.0), ox=340, hor=104,
                 esq=-5.8, casa=-2.0, gar=2.4, dir=5.3, centro=0.3),
}
CAMERAS = ["portao", "garagem", "quintal", "porta"]


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def hexa(c):
    return "#" + "".join("%02x" % max(0, min(255, round(v))) for v in c)


def mix(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


def cor_no_modo(cor, sombra, modo, brilho):
    if brilho and modo != "noite":
        return hexa(mix(rgb("#ffe8b0"), rgb("#ffcf7a"), 1 - sombra))
    c = [v * sombra for v in rgb(cor)]
    lum = min(1, (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 255)
    if modo == "noite":
        base = mix(rgb("#0c1214"), rgb("#2e3f48"), lum ** 1.15)
        return hexa(mix(base, c, 0.035))
    if modo == "meia":
        return hexa([c[0] * .80 + 6, c[1] * .73 + 6, c[2] * .60 + 10])
    return hexa([c[0] * 1.06 + 6, c[1] * .99 + 3, c[2] * .84])


def n(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


class Cena:
    def __init__(self, nome, p):
        self.nome, self.p, self.itens = nome, p, []
        self.rng = random.Random(7)

    # ---- projeção
    def pr(self, x, y, z):
        ex, ey, ez = self.p["eye"]
        k = self.p["f"] / (z - ez)
        return self.p["ox"] + (x - ex) * k, self.p["hor"] - (y - ey) * k

    def k(self, z):
        return self.p["f"] / (z - self.p["eye"][2])

    # ---- primitivas
    def _add(self, tag, d, pts, cor, s, traco=None, brilho=False, op=None):
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        self.itens.append(dict(tag=tag, d=d, bb=(min(xs), min(ys), max(xs), max(ys)),
                               cor=cor, s=s, traco=traco, brilho=brilho, op=op))

    def poli(self, tag, pts3, cor, s=1.0, **kw):
        q = [self.pr(*a) for a in pts3]
        self._add(tag, "M" + "L".join(n(a) + " " + n(b) for a, b in q) + "Z", q, cor, s, **kw)

    def linhas(self, tag, segs, cor, larg, z, s=1.0, **kw):
        d, todos = "", []
        for seg in segs:
            q = [self.pr(*a) for a in seg]
            todos += q
            d += "M" + "L".join(n(a) + " " + n(b) for a, b in q)
        self._add(tag, d, todos, cor, s, traco=max(.5, larg * self.k(z)), **kw)

    def frente(self, tag, x0, x1, y0, y1, z, cor, s=1.0, **kw):
        self.poli(tag, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], cor, s, **kw)

    def lado(self, tag, x, y0, y1, z0, z1, cor, s=.7, **kw):
        self.poli(tag, [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], cor, s, **kw)

    def chao(self, tag, x0, x1, z0, z1, cor, s=1.0, y=0, **kw):
        self.poli(tag, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], cor, s, **kw)

    def caixa(self, tag, x0, x1, y0, y1, z0, z1, cor, topo=1.08):
        ex = self.p["eye"][0]
        if ex < x0:
            self.lado(tag, x0, y0, y1, z0, z1, cor, .7)
        if ex > x1:
            self.lado(tag, x1, y0, y1, z0, z1, cor, .62)
        self.chao(tag, x0, x1, z0, z1, cor, topo, y=y1)
        self.frente(tag, x0, x1, y0, y1, z0, cor, .92)

    def elipse(self, tag, x, y, z, rx, ry, cor, s=1.0, **kw):
        cx, cy = self.pr(x, y, z)
        a, b = rx * self.k(z), ry * self.k(z)
        d = "M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 -%s 0Z" % tuple(
            n(v) for v in (cx - a, cy, a, b, 2 * a, a, b, 2 * a))
        self._add(tag, d, [(cx - a, cy - b), (cx + a, cy + b)], cor, s, **kw)

    def disco(self, tag, x, z, rx, rz, cor, s=1.0, y=0.0, **kw):
        self.poli(tag, [(x + rx * math.cos(t * math.pi / 12), y, z + rz * math.sin(t * math.pi / 12))
                        for t in range(24)], cor, s, **kw)

    def forma(self, tag, x, y, z, cmds, cor, s=1.0, esc=1.0, vira=1, **kw):
        """Recorte 2D em metros, de frente para quem olha. cmds: [('M',x,y), ('Q',...)]"""
        d, pts = "", []
        for c in cmds:
            if c == "Z":
                d += "Z"
                continue
            q = [self.pr(x + vira * esc * c[i], y + esc * c[i + 1], z) for i in range(1, len(c), 2)]
            pts += q
            d += c[0] + " ".join(n(a) + " " + n(b) for a, b in q)
        if "traco" in kw:
            kw["traco"] = max(.5, kw["traco"] * self.k(z))
        self._add(tag, d, pts, cor, s, **kw)

    # ---- vegetação
    def folha(self, tag, x, y, z, ang, comp, larg, cor, s):
        c, q = math.cos(ang), math.sin(ang)
        px, py = -q * larg, c * larg
        mx, my = c * comp * .5, q * comp * .5 + comp * .1
        fx, fy = c * comp, q * comp - comp * .12
        self.forma(tag, x, y, z, [("M", 0, 0), ("Q", mx + px, my + py, fx, fy),
                                  ("Q", mx - px, my - py, 0, 0), "Z"], cor, s)

    def touceira(self, tag, x, z, alt, qtd, y=0, cor="#6f9a52"):
        for i in range(qtd):
            t = i / (qtd - 1)
            ang = math.radians(162 - 144 * t + self.rng.uniform(-6, 6))
            comp = alt * (.7 + .4 * math.sin(math.pi * t)) * self.rng.uniform(.85, 1.1)
            self.folha(tag, x, y, z, ang, comp, alt * .13, cor, self.rng.uniform(.62, 1.05))

    def copa(self, tag, x, y, z, r, cor="#5f8748", qtd=22):
        for i in range(qtd):
            a, d = self.rng.uniform(0, 6.283), r * math.sqrt(self.rng.random()) * .8
            cy = y + math.sin(a) * d * .75
            # luz vem de cima: bolas mais altas são mais claras
            s = .62 + .42 * (cy - y + r) / (2 * r)
            rr = r * self.rng.uniform(.3, .46)
            self.elipse(tag, x + math.cos(a) * d, cy, z, rr, rr * .86, cor, s)

    def vaso(self, tag, x, z, alt=.4, planta=.7):
        self.disco(tag, x, z, .3, .12, "#6b5b48", .5, op=.5)
        self.touceira(tag, x, z, planta, 9, y=alt * .9)
        self.forma(tag, x, 0, z, [("M", -.14, 0), ("L", .14, 0), ("L", .2, alt), ("L", -.2, alt), "Z"], "#b9714c")
        self.forma(tag, x, 0, z, [("M", -.22, alt - .07), ("L", .22, alt - .07), ("L", .22, alt + .02), ("L", -.22, alt + .02), "Z"], "#cc8560")

    # ---- telhado de quatro águas com fiadas de telha
    def telhado(self, tag, x0, x1, z0, z1, y0, y1, cor="#c8694a", fiadas=9):
        rec = min((x1 - x0), (z1 - z0)) / 2 * .98
        zm = (z0 + z1) / 2
        a, b = x0 + rec, x1 - rec
        if a > b:
            a = b = (x0 + x1) / 2
        A, B, C, D = (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)
        E, F = (a, y1, zm), (b, y1, zm)
        ex = self.p["eye"][0]
        self.poli(tag, [D, C, F, E], cor, .6)
        self.poli(tag, [B, C, F], cor, .6)
        self.poli(tag, [A, D, E], cor, .74)
        self.poli(tag, [A, B, F, E], cor, 1)

        def lerp(p, q, t):
            return tuple(u + (v - u) * t for u, v in zip(p, q))
        seg = [[lerp(A, E, t / fiadas), lerp(B, F, t / fiadas)] for t in range(1, fiadas)]
        self.linhas(tag, seg, cor, .05, z0, .74)
        if ex < x0 + rec:
            self.linhas(tag, [[lerp(A, E, t / fiadas), lerp(D, E, t / fiadas)] for t in range(1, fiadas)],
                        cor, .045, z0, .58)
        # canais das telhas, de cima a baixo
        q = int((x1 - x0) / .42)
        canais = []
        for i in range(1, q):
            x = x0 + (x1 - x0) * i / q
            t = min(1, (x - x0) / rec, (x1 - x) / rec) if rec else 1
            canais.append([(x, y0, z0), (x, y0 + (y1 - y0) * t, z0 + (zm - z0) * t)])
        self.linhas(tag, canais, cor, .035, z0, .84)
        self.linhas(tag, [[A, E, F, B]], cor, .13, z0, 1.16)
        self.frente(tag, x0, x1, y0 - .14, y0, z0, "#efe3cb", .8)
        if ex < x0:
            self.lado(tag, x0, y0 - .14, y0, z0, z1, "#efe3cb", .6)

    def janela(self, tag, x0, x1, y0, y1, z, veneziana=True):
        self.frente(tag, x0 - .09, x1 + .09, y0 - .09, y1 + .09, z, "#f7efdc", 1.05)
        self.frente(tag, x0, x1, y0, y1, z, "#5b7480", .7, brilho=True)
        xm = (x0 + x1) / 2
        # cortina de um lado, para a janela não ser um retângulo chapado
        self.frente(tag, x0, x0 + (x1 - x0) * .22, y0, y1, z, "#8c9aa0", .55, brilho=True)
        self.linhas(tag, [[(xm, y0, z), (xm, y1, z)], [(x0, (y0 + y1) / 2 + .2, z), (x1, (y0 + y1) / 2 + .2, z)]],
                    "#f7efdc", .06, z)
        self.poli(tag, [(x0 - .16, y0 - .1, z), (x1 + .16, y0 - .1, z), (x1 + .16, y0 - .2, z), (x0 - .16, y0 - .2, z)], "#d9c7a2", .8)
        if veneziana:
            for a, b in ((x0 - .62, x0 - .1), (x1 + .1, x1 + .62)):
                self.frente(tag, a, b, y0 - .04, y1 + .04, z, "#4f7d78", .95)
                q = 9
                self.linhas(tag, [[(a + .06, y0 + (y1 - y0) * i / q, z), (b - .06, y0 + (y1 - y0) * i / q, z)]
                                  for i in range(1, q)], "#4f7d78", .035, z, .68)

    def camera(self, tag, x, y, z, vira):
        self.forma(tag, x, y, z, [("M", 0, .05), ("L", vira * -.02, .3)], "#cfd6d6", .8, traco=.07)
        self.forma(tag, x, y, z, [("M", -.24, .12), ("L", .2, .02), ("L", .24, -.14), ("L", -.2, -.06), "Z"], "#f4f6f5", 1, vira=vira)
        self.forma(tag, x, y, z, [("M", .17, .03), ("L", .25, .01), ("L", .28, -.15), ("L", .2, -.13), "Z"], "#26323a", 1, vira=vira)


def vizinhanca(c):
    p, r = c.p, c.rng
    c.chao("fundo", -400, 400, 0, 400, "#5d6d68", .7)
    # casario ao longe, do mais distante ao mais próximo
    for z, qtd, passo in ((120, 34, 7.2), (80, 26, 6.6), (52, 20, 6.2), (34, 14, 6.4)):
        x = p["centro"] - qtd * passo / 2
        for _ in range(qtd):
            larg, alt = r.uniform(4, 6.4), r.uniform(2.8, 6.2)
            cor = r.choice(["#8c9a9a", "#a59a86", "#97877a", "#7f8f94"])
            esc = .5 + 8 / z
            c.frente("fundo", x, x + larg, 0, alt, z, cor, esc)
            if r.random() < .62:
                c.poli("fundo", [(x - .3, alt, z), (x + larg + .3, alt, z), (x + larg * .5, alt + 1.5, z)], "#a8644c", esc)
            elif r.random() < .6:
                c.frente("fundo", x + 1, x + 2.3, alt, alt + 1.1, z, "#6f93a5", esc)
            if r.random() < .34:
                wx = x + r.uniform(.6, larg - 1.2)
                c.frente("janelinha", wx, wx + .7, alt * .5, alt * .5 + .8, z, "#ffd98f", 1)
            x += passo * r.uniform(.8, 1.15)
        for _ in range(qtd // 3):
            tx = p["centro"] + r.uniform(-1, 1) * qtd * passo / 2
            c.copa("fundo", tx, 3.4, z - 1, 2.4, "#53705a", 8)
    # vizinhos de lado
    for x0, x1, cor in ((p["esq"] - 10.5, p["esq"] - 1.2, "#a8a08c"), (p["dir"] + 1.0, p["dir"] + 10.5, "#93a0a3")):
        c.caixa("fundo", x0, x1, 0, 3.1, 8, 15, cor)
        c.telhado("fundo", x0 - .4, x1 + .4, 7.6, 15.4, 3.1, 4.9, "#9d6650", 7)
        c.janela("fundo", x0 + 3.6, x0 + 5.2, 1.1, 2.2, 8, False)
        c.itens = [i for i in c.itens if not (i["tag"] == "fundo" and i["brilho"])]


def rua(c):
    c.chao("rua", -60, 60, -15, -2.6, "#59656b", .78)
    c.chao("rua", -60, 60, -2.6, -2.35, "#aeb3ae", .8)
    c.chao("calcada", -60, 60, -2.35, 0, "#b7b1a2", .86)
    c.linhas("calcada", [[(x * 1.2, 0, -2.35), (x * 1.2, 0, 0)] for x in range(-24, 25)] +
             [[(-60, 0, -1.18), (60, 0, -1.18)]], "#b7b1a2", .03, -1, .68)


def quintal(c):
    p = c.p
    e, d = p["esq"], p["casa"]
    larg = d - e
    c.chao("lote", e, p["dir"], 0, 15, "#b9a98b", .84)
    c.chao("lote", e, d + .1, 0, 15, "#7d9a58", .84)
    # muro do fundo e laterais
    c.frente("murofundo", e, p["dir"], 0, 2.2, 15, "#b9b3a2", .75)
    c.lado("murofundo", p["dir"], 0, 2.0, 0, 15, "#c2bcab", .62)
    if p["eye"][0] > e:
        c.lado("murofundo", e, 0, 2.0, 0, 15, "#c2bcab", .7)
    c.poli("lote", [(d - .7, .01, 7.6), (d, .01, 7), (d, .01, 14), (d - .7, .01, 14)], "#6b8a4b", .8)
    # tufos de grama
    seg = []
    for _ in range(70):
        x, z = c.rng.uniform(e + .3, d - .3), c.rng.uniform(4.5, 14)
        seg.append([(x - .07, .13, z), (x, 0, z), (x + .07, .14, z)])
    c.linhas("lote", seg, "#7d9a58", .035, 8, 1.12)
    # pisantes
    for i in range(6):
        c.disco("lote", d - .95 + .12 * math.sin(i * 2), 3.6 + i * 1.6, .42, .4, "#c9bfa9", .95, y=.02)
    # jabuticabeira ao fundo
    tx = e + larg * .3
    c.disco("quintal", tx, 12.8, 1.7, .9, "#4f6a3a", .6)
    c.forma("quintal", tx, 0, 12.8, [("M", -.2, 0), ("Q", -.1, 1, -.55, 2.4), ("L", -.3, 2.5), ("Q", 0, 1.7, .1, 1.5),
                                    ("Q", .2, 2, .6, 2.6), ("L", .8, 2.5), ("Q", .3, 1.4, .24, 0), "Z"], "#8a6a4c", .9)
    c.copa("quintal", tx, 3.9, 12.8, 1.9 if larg > 5 else 1.55, qtd=34)
    # churrasqueira de tijolo
    bx = e + larg * .66
    c.caixa("quintal", bx, bx + 1.3, 0, 1.0, 13.4, 14.4, "#b5654a")
    c.frente("quintal", bx + .2, bx + 1.1, .95, 1.55, 13.4, "#3b2a24", .9)
    c.poli("quintal", [(bx - .04, 1.5, 13.4), (bx + 1.34, 1.5, 13.4), (bx + .9, 2.2, 13.4), (bx + .4, 2.2, 13.4)], "#c9775a", .95)
    c.frente("quintal", bx + .42, bx + .88, 2.2, 3.1, 13.4, "#b5654a", .85)
    c.linhas("quintal", [[(bx, y / 10, 13.4), (bx + 1.3, y / 10, 13.4)] for y in (2, 4, 6, 8)], "#b5654a", .03, 13.4, .7)
    # varal com roupas
    z, a, b = 10.2, e + .7, d - .75
    for x in (a, b):
        c.linhas("quintal", [[(x, 0, z), (x, 2.15, z)]], "#d8d2c2", .08, z, .9)
    m = (a + b) / 2
    c.forma("quintal", 0, 0, z, [("M", a, 2.1), ("Q", m, 1.86, b, 2.1)], "#e9e4d6", 1, traco=.03)
    passo = (b - a) / 4.4
    camisa = [("M", -.2, 0), ("L", .2, 0), ("L", .42, -.2), ("L", .3, -.36), ("L", .22, -.28), ("L", .22, -.8),
              ("L", -.22, -.8), ("L", -.22, -.28), ("L", -.3, -.36), ("L", -.42, -.2), "Z"]
    lencol = [("M", -.45, 0), ("L", .45, 0), ("Q", .4, -.5, .46, -1.05), ("Q", 0, -.95, -.44, -1.08), ("Q", -.4, -.5, -.45, 0), "Z"]
    calca = [("M", -.2, 0), ("L", .2, 0), ("L", .25, -.95), ("L", .05, -.95), ("L", 0, -.3), ("L", -.06, -.95), ("L", -.26, -.95), "Z"]
    for i, (f, cor) in enumerate(((camisa, "#e9b44c"), (lencol, "#f3f1e6"), (camisa, "#6fa3b5"), (calca, "#4b6284"))):
        c.forma("quintal", a + passo * (i + .72), 1.98, z, f, cor, 1, esc=min(1, passo / .95))
    # casinha e cachorro
    hx, hz = e + larg * .2, 7.4
    c.disco("quintal", hx + .55, hz + .2, 1.1, .5, "#4f6a3a", .7)
    c.caixa("quintal", hx, hx + 1.1, 0, .8, hz, hz + 1, "#c98f58")
    c.poli("quintal", [(hx - .12, .76, hz - .1), (hx + 1.22, .76, hz - .1), (hx + .55, 1.32, hz - .1)], "#a9573c", 1)
    c.forma("quintal", hx + .55, 0, hz - .02, [("M", -.27, 0), ("L", -.27, .38), ("Q", 0, .72, .27, .38), ("L", .27, 0), "Z"], "#33231b", .9)
    cachorro(c, hx + 2.05, 6.7)


def cachorro(c, x, z):
    c.disco("quintal", x, z, .5, .16, "#4f6a3a", .6)
    t, cor = "quintal", "#d29a5b"
    c.forma(t, x, 0, z, [("M", -.3, .1), ("Q", -.52, .3, -.46, .52)], cor, .9, traco=.07)          # rabo
    c.forma(t, x, 0, z, [("M", -.32, 0), ("Q", -.42, .34, -.12, .52), ("Q", .02, .66, .1, .74), ("L", .3, .62),
                         ("Q", .28, .3, .22, 0), ("L", .1, 0), ("L", .08, .22), ("Q", .02, .1, .04, 0), "Z"], cor)
    c.forma(t, x, 0, z, [("M", .1, .5), ("Q", .28, .42, .24, .2), ("Q", .14, .3, .1, .5), "Z"], "#f6e7cd")
    c.elipse(t, x + .2, .82, z, .19, .17, cor, 1.04)
    c.forma(t, x, 0, z, [("M", .26, .88), ("L", .5, .8), ("Q", .5, .7, .36, .7), ("L", .22, .7), "Z"], "#f6e7cd")
    c.elipse(t, x + .48, .79, z, .035, .035, "#20262a")
    c.elipse(t, x + .27, .86, z, .025, .028, "#20262a")
    c.forma(t, x, 0, z, [("M", .14, .96), ("Q", -.06, .92, .02, .66), ("Q", .14, .7, .18, .9), "Z"], "#8f5f34")
    c.forma(t, x, 0, z, [("M", .06, .66), ("L", .29, .62)], "#4f7d9c", 1, traco=.06)                # coleira


def casa(c):
    p = c.p
    a, b = p["casa"], p["gar"]
    larg = b - a
    par, z = "#f1ddb4", 7
    sob = a + larg * .72                       # largura do andar de cima
    # caixa-d'água atrás do telhado
    c.frente("casa", sob - .3, sob + 1.1, 3.6, 5.5, 12.4, par, .8)
    c.frente("casa", sob - .15, sob + .95, 5.5, 6.45, 12.4, "#5d8fa8", .95)
    c.chao("casa", sob - .22, sob + 1.02, 12.3, 13.2, "#6fa3bb", 1, y=6.45)
    # térreo
    c.lado("casa", a, 0, 3, z, 14, par, .7)
    c.chao("casa", a, b, z, 14, "#c9b48c", .9, y=3)
    c.frente("casa", a, b, 0, 3, z, par)
    c.frente("casa", a, b, 0, .5, z, "#a9785a", .9)
    c.lado("casa", a, 0, .5, z, 14, "#a9785a", .62)
    c.lado("casa", a - .01, 1.15, 2.2, 9.6, 11, "#f7efdc", .72)
    c.lado("casa", a - .02, 1.23, 2.12, 9.7, 10.9, "#5b7480", .6, brilho=True)
    # telhadinho do trecho térreo
    c.poli("casa", [(sob, 3.05, z - .4), (b + .1, 3.05, z - .4), (b + .1, 3.75, z + 3), (sob, 3.75, z + 3)], "#c8694a")
    q = max(4, int((b - sob) / .4))
    c.linhas("casa", [[(sob + (b - sob) * i / q, 3.05, z - .4), (sob + (b - sob) * i / q, 3.75, z + 3)] for i in range(q + 1)],
             "#c8694a", .04, z, .8)
    c.linhas("casa", [[(sob, 3.05 + .7 * i / 6, z - .4 + 3.4 * i / 6), (b + .1, 3.05 + .7 * i / 6, z - .4 + 3.4 * i / 6)]
                      for i in range(1, 6)], "#c8694a", .05, z, .72)
    c.frente("casa", sob, b + .1, 2.9, 3.05, z - .4, "#efe3cb", .85)
    # andar de cima
    c.lado("casa", a, 3, 5.9, z, 14, par, .7)
    c.frente("casa", a, sob, 3, 5.9, z, par, 1.02)
    c.frente("casa", a, sob, 2.98, 3.14, z, "#e0c795", .92)
    c.lado("casa", a, 2.98, 3.14, z, 14, "#e0c795", .62)
    c.frente("casa", a, sob, 5.45, 5.9, z, par, .74)       # sombra do beiral
    c.lado("casa", a - .01, 4.0, 5.1, 9.6, 11, "#f7efdc", .72)
    c.lado("casa", a - .02, 4.08, 5.02, 9.7, 10.9, "#5b7480", .6, brilho=True)
    u = sob - a
    if u > 4:
        for m in (a + u * .27, a + u * .74):
            c.janela("casa", m - .5, m + .5, 3.95, 5.15, z)
    else:
        c.janela("casa", a + u / 2 - .55, a + u / 2 + .55, 3.95, 5.15, z)
    c.telhado("casa", a - .55, sob + .5, z - .55, 14.4, 5.95, 7.75)
    # antena
    ax = a + u * .5
    c.linhas("casa", [[(ax, 7.6, 10.6), (ax, 9.0, 10.6)]] +
             [[(ax - .5 + i * .05, 8.4 + i * .2, 10.6), (ax + .5 - i * .05, 8.5 + i * .2, 10.6)] for i in range(3)],
             "#c5ccca", .04, 10.6, .8)
    # porta de entrada
    dx = porta_x(c)
    c.frente("casa", dx - .68, dx + .68, 0, 2.42, z, "#f7efdc", 1.05)
    c.frente("casa", dx - .52, dx + .52, 0, 2.28, z, "#9a5a36", 1)
    for y0, y1 in ((.25, .95), (1.1, 2.05)):
        c.frente("casa", dx - .36, dx + .1, y0, y1, z, "#9a5a36", .8)
    c.frente("casa", dx + .2, dx + .38, .25, 2.05, z, "#5b7480", .7, brilho=True)
    c.elipse("casa", dx - .42, 1.08, z, .045, .045, "#f0d48a")
    # janela do térreo
    wx = a + (dx - .7 - a) / 2
    if larg > 6:
        c.janela("casa", wx - .6, wx + .5, 1.05, 2.25, z)
        c.janela("casa", b - 1.6, b - .6, 1.05, 2.2, z, False)
    else:
        c.janela("casa", wx - .42, wx + .42, 1.05, 2.2, z, False)
    # degrau, tapete e marquise
    c.caixa("casa", dx - 1.1, dx + 1.1, 0, .16, 5.7, z, "#cdbfa4", 1.02)
    c.chao("casa", dx - .5, dx + .5, 5.95, 6.6, "#a8543c", .95, y=.17)
    c.linhas("casa", [[(dx - .4, .18, 6.05), (dx + .4, .18, 6.05)], [(dx - .4, .18, 6.5), (dx + .4, .18, 6.5)]], "#f0d9a8", .05, 6)
    c.poli("casa", [(dx - 1.05, 2.78, 6.1), (dx + 1.05, 2.78, 6.1), (dx + 1.05, 3.1, z), (dx - 1.05, 3.1, z)], "#c8694a")
    c.linhas("casa", [[(dx - 1.05 + i * .3, 2.78, 6.1), (dx - 1.05 + i * .3, 3.1, z)] for i in range(8)], "#c8694a", .04, 6.1, .78)
    c.frente("casa", dx - 1.05, dx + 1.05, 2.66, 2.78, 6.1, "#efe3cb", .85)
    # jardim da frente
    c.chao("lote", dx - .75, dx + .75, .3, 5.7, "#d5c8ad", .92, y=.01)
    c.linhas("lote", [[(dx - .75, .02, 1 + i * .8), (dx + .75, .02, 1 + i * .8)] for i in range(6)], "#d5c8ad", .04, 3, .72)
    c.chao("lote", a, dx - .95, 5.6, 6.95, "#5f7f45", .8, y=.02)
    for i in range(5 if larg > 6 else 3):
        x = a + .4 + i * (dx - 1.5 - a) / (4 if larg > 6 else 2)
        c.touceira("jardim", x, 6.5, .62, 8, cor="#7fa85c")
        if i % 2 == 0:
            for k in range(4):
                c.elipse("jardim", x - .2 + k * .14, .46 + .12 * (k % 2), 6.4, .06, .06, "#f3b0a0")
    c.vaso("jardim", dx - .92, 5.9)
    c.vaso("jardim", dx + .95, 5.9, .4, .8)
    gato(c, dx + .22, 6.05)


def porta_x(c):
    a, b = c.p["casa"], c.p["gar"]
    return a + (b - a) * (.56 if b - a > 6 else .62)


def gato(c, x, z):
    t, cor, y = "jardim", "#59626a", .17
    c.forma(t, x, y, z, [("M", .14, .04), ("Q", .42, .0, .38, .26)], cor, .9, traco=.06)
    c.forma(t, x, y, z, [("M", -.16, 0), ("Q", -.17, .3, -.07, .4), ("L", .08, .4), ("Q", .22, .2, .19, 0), "Z"], cor)
    c.forma(t, x, y, z, [("M", -.08, .05), ("Q", -.1, .28, -.02, .36), ("Q", .08, .24, .04, .05), "Z"], "#e9e6dc")
    c.elipse(t, x, y + .47, z, .135, .115, cor, 1.08)
    for s in (-1, 1):
        c.forma(t, x, y + .47, z, [("M", s * .12, .03), ("L", s * .115, .2), ("L", s * .02, .1), "Z"], cor, 1.08)
        c.elipse(t, x + s * .05, y + .49, z, .022, .026, "#f6d36b")


def garagem(c):
    p = c.p
    a, b = p["gar"], p["dir"] - .35
    z0, z1 = 6.2, 12
    t = "garagem"
    c.chao(t, a, b, z0 - .2, z1, "#c4bca9", .9, y=.02)
    c.frente(t, a, b, 0, 2.8, z1, "#dccaa2", .82)
    c.lado(t, b, 0, 2.8, z0, z1, "#dccaa2", .7)
    # prateleira com caixas e ferramentas
    c.frente(t, a + .5, a + 2, 1.65, 1.73, z1 - .3, "#8d6b4a")
    for i, cor in enumerate(("#d9a066", "#7fa3a8", "#c0805a")):
        c.frente(t, a + .6 + i * .45, a + .95 + i * .45, 1.73, 2.0, z1 - .3, cor)
    bicicleta(c, b - .75, 10.9)
    carro(c, a + (b - a) * (.62 if b - a > 3.5 else .42), 6.9)
    # laje e pilar
    c.chao(t, a, b + .25, z0 - .2, z1, "#b9b6aa", .88, y=3.08)
    c.frente(t, a, b + .25, 2.72, 3.08, z0 - .2, "#efe3cb", .92)
    c.frente(t, b - .06, b + .22, 0, 2.72, z0 - .1, "#efe3cb", .95)
    c.lado(t, b - .06, 0, 2.72, z0 - .1, z0 + .2, "#efe3cb", .66)


def bicicleta(c, x, z):
    t, cor = "garagem", "#d9803f"
    for dx in (-.5, .5):
        c.elipse(t, x + dx, .34, z, .33, .33, "#2b3439", 1, traco=.06 * c.k(z))
    q = [("M", -.5, .34), ("L", -.18, .82), ("L", .32, .84), ("L", -.02, .34), ("L", -.5, .34), ("M", -.24, .94), ("L", -.02, .34),
         ("M", .5, .34), ("L", .28, 1.02), ("L", .46, 1.06)]
    c.forma(t, x, 0, z, q, cor, 1, traco=.06)
    c.forma(t, x, 0, z, [("M", -.36, .96), ("L", -.1, .96)], "#2b3439", 1, traco=.09)


def carro(c, x, z):
    """Hatch compacto, de frente para o portão."""
    t, cor, v, e = "garagem", "#8fb0b8", "#33434b", .86
    P = lambda dx, y, dz: (x + dx * e, y, z + dz)
    c.disco(t, x, z + 1.9, 1.15, 2.2, "#6f6a5e", .55, y=.025)
    # lateral esquerda (a que se vê)
    c.poli(t, [P(-1, .3, .1), P(-1, .3, 3.8), P(-1, .95, 3.8), P(-1, .95, 1.2), P(-1, .8, .15)], cor, .66)
    c.poli(t, [P(-1, .95, 1.15), P(-.78, 1.48, 1.95), P(-.78, 1.48, 3.4), P(-1, .95, 3.8)], cor, .7)
    c.poli(t, [P(-.96, 1.0, 1.45), P(-.81, 1.4, 2.0), P(-.81, 1.4, 3.2), P(-.96, 1.0, 3.5)], v, 1)
    # teto, para-brisa e capô
    c.poli(t, [P(-.78, 1.48, 1.95), P(.78, 1.48, 1.95), P(.76, 1.48, 3.4), P(-.76, 1.48, 3.4)], cor, 1.06)
    c.poli(t, [P(-.95, .95, 1.15), P(.95, .95, 1.15), P(.78, 1.48, 1.95), P(-.78, 1.48, 1.95)], cor, .85)
    c.poli(t, [P(-.84, .99, 1.2), P(.84, .99, 1.2), P(.7, 1.44, 1.9), P(-.7, 1.44, 1.9)], v, 1.1)
    c.poli(t, [P(-.6, .99, 1.2), P(-.2, .99, 1.2), P(.1, 1.44, 1.9), P(-.25, 1.44, 1.9)], "#6d8790", 1)
    c.poli(t, [P(-1, .8, .12), P(1, .8, .12), P(.97, .96, 1.18), P(-.97, .96, 1.18)], cor, 1.08)
    c.poli(t, [P(-.98, .24, 0), P(.98, .24, 0), P(1, .8, .12), P(-1, .8, .12)], cor, .94)
    c.poli(t, [P(-.98, .2, -.02), P(.98, .2, -.02), P(.98, .4, -.02), P(-.98, .4, -.02)], "#39474e", 1)
    c.poli(t, [P(-.42, .52, 0), P(.42, .52, 0), P(.45, .66, .05), P(-.45, .66, .05)], v, .9)
    for s in (-1, 1):
        c.poli(t, [P(s * .9, .52, 0), P(s * .56, .52, 0), P(s * .6, .7, .05), P(s * .95, .72, .05)], "#fff4cf", 1)
        c.frente(t, x + e * s * .9 - .13, x + e * s * .9 + .13, 0, .22, z, "#20282c")
        c.poli(t, [P(s * .98, .98, 1.3), P(s * 1.2, .98, 1.3), P(s * 1.2, 1.12, 1.3), P(s * .98, 1.1, 1.3)], cor, .84)
    c.frente(t, x - .24, x + .24, .25, .37, z - .04, "#f4f6f5")


def portao_x(c):
    """Centro e meia-largura do portão de pedestres."""
    return porta_x(c), (.75 if c.nome == "larga" else .62)


def frente_lote(c):
    p = c.p
    gx, m = portao_x(c)
    va, vb = p["gar"] + .1, p["dir"] - .35
    h, cor = 1.5, "#9fb0b2"

    def muro(x0, x1):
        c.chao("muro", x0, x1, 0, .22, "#d5dad6", 1, y=h)
        c.frente("muro", x0, x1, 0, h, 0, cor, .95)
        c.frente("muro", x0, x1, h - .12, h, 0, "#d5dad6", .96)
        c.frente("muro", x0, x1, 0, .28, 0, cor, .74)
    muro(p["esq"] - .1, gx - m)
    muro(gx + m, va)
    muro(vb, p["dir"] + .25)
    # vizinhos continuam a linha da calçada
    for x0, x1, k in ((p["esq"] - 30, p["esq"] - .1, "#8c8676"), (p["dir"] + .25, p["dir"] + 30, "#7f8b8f")):
        c.frente("vizinho", x0, x1, 0, 1.7, 0, k, .8)
        c.chao("vizinho", x0, x1, 0, .2, k, .95, y=1.7)
    # trepadeira caindo por cima do muro
    x = p["esq"] + .2
    while x < p["esq"] + (p["casa"] - p["esq"]) * .8:
        r = c.rng.uniform(.16, .32)
        c.elipse("muro", x, h - c.rng.uniform(-.1, .4), -.03, r, r * .8, "#5f8748", c.rng.uniform(.65, 1.05))
        x += .2

    def grade(x0, x1, passo, alt):
        seg, x = [], x0 + passo / 2
        while x < x1:
            seg.append([(x, .12, 0), (x, alt, 0)])
            x += passo
        c.linhas("grade", seg, "#dfe5e2", .055, 0, .9)
        c.linhas("grade", [[(x0, .14, 0), (x1, .14, 0)], [(x0, alt * .62, 0), (x1, alt * .62, 0)], [(x0, alt, 0), (x1, alt, 0)]],
                 "#dfe5e2", .09, 0, 1)
    grade(va, vb, .24, 1.55)
    grade(gx - m, gx + m, .2, 1.75)
    # pilares do portão
    alt = 2.25
    for x0 in (gx - m - .34, gx + m):
        c.caixa("pilar", x0, x0 + .34, 0, alt, -.08, .3, "#c9b591")
        c.caixa("pilar", x0 - .05, x0 + .39, alt, alt + .1, -.14, .36, "#efe3cb")
    # interfone e caixa de correio
    c.frente("pilar", gx + m + .08, gx + m + .26, 1.15, 1.5, -.1, "#f4f6f5")
    c.elipse("pilar", gx + m + .17, 1.24, -.1, .035, .035, "#e8a24a")
    c.frente("muro", gx - m - .95, gx - m - .5, .85, 1.12, -.05, "#a8543c", 1)
    c.frente("muro", gx - m - .89, gx - m - .56, 1.0, 1.04, -.06, "#33231b", 1)
    # encomenda na calçada
    ex = gx - .28
    c.disco("calcada", ex + .05, -.4, .62, .3, "#77715f", .7)
    c.caixa("encomenda", ex - .38, ex + .3, 0, .46, -.75, -.25, "#d3a069", 1.12)
    c.frente("encomenda", ex - .1, ex + .03, 0, .46, -.75, "#f0dcae", 1)
    c.chao("encomenda", ex - .1, ex + .03, -.75, -.25, "#f0dcae", 1.1, y=.46)
    c.caixa("encomenda", ex - .22, ex + .14, .46, .68, -.66, -.32, "#c18b55", 1.12)
    # poste e fios
    if c.nome == "larga":
        px = p["esq"] - .9
        c.caixa("poste", px, px + .26, 0, 9.5, -1.9, -1.65, "#a7aaa3")
        c.frente("poste", px - .9, px + 1.15, 8.3, 8.45, -1.8, "#a7aaa3", .8)
        fio = [[("M", -60, y), ("Q", (px - 60) / 2, y - 1.6, px, y), ("Q", px + 9, y - .8, 60, y + .6)] for y in (8.45, 8.0, 7.2)]
        for f in fio:
            c.forma("poste", 0, 0, -1.8, f, "#7b8588", .8, traco=.03)


def luzes(c):
    """Câmera (ápice) -> alvo no chão, raio do círculo de luz e o que fica fora da luz."""
    p = c.p
    gx, m = portao_x(c)
    dx = porta_x(c)
    larga = c.nome == "larga"
    frente = {"muro", "grade", "pilar", "encomenda", "calcada", "rua", "vizinho", "poste"}
    sempre = {"fundo", "vizinho", "poste", "janelinha"}
    return {
        "portao": dict(ap=(gx + m + .17, 2.75, -.1), alvo=(gx - .15, 0, -.75), r=(1.75, 1.15), vira=-1,
                       escuro=sempre | {"casa", "garagem", "quintal", "murofundo"}),
        "garagem": dict(ap=(p["dir"] - .62, 2.42, 5.9), alvo=(p["gar"] + (p["dir"] - p["gar"]) * .5, 0, 7.6),
                        r=((p["dir"] - p["gar"]) * .5, 2.1), vira=-1, escuro=sempre | frente | {"quintal", "murofundo"}),
        "quintal": dict(ap=(p["casa"] - .25, 4.1 if larga else 3.9, 8.3),
                        alvo=(p["esq"] + (p["casa"] - p["esq"]) * .47, 0, 8.4),
                        r=((p["casa"] - p["esq"]) * .5, 3.4), vira=-1, escuro=sempre | frente | {"casa", "garagem", "jardim"}),
        "porta": dict(ap=(dx + .95, 2.5, 6.85), alvo=(dx + .02, 0, 5.8), r=(1.4, 1.15), vira=-1,
                      escuro=sempre | frente | {"garagem", "quintal", "murofundo"}),
    }


def envoltoria(pts):
    pts = sorted(set(pts))

    def meia(ps):
        r = []
        for q in ps:
            while len(r) > 1 and (r[-1][0] - r[-2][0]) * (q[1] - r[-2][1]) - (r[-1][1] - r[-2][1]) * (q[0] - r[-2][0]) <= 0:
                r.pop()
            r.append(q)
        return r[:-1]
    return meia(pts) + meia(pts[::-1])


def feixe(c, l, esc):
    ax, ay, az = l["alvo"]
    pts = [c.pr(ax + l["r"][0] * esc * math.cos(t * math.pi / 20), 0, az + l["r"][1] * esc * math.sin(t * math.pi / 20))
           for t in range(40)]
    return envoltoria(pts + [c.pr(*l["ap"])]), pts


def dpath(q):
    return "M" + "L".join(n(a) + " " + n(b) for a, b in q) + "Z"


def desenhar(c, modo, escuro=(), bb=None):
    out = []
    for i in c.itens:
        if bb and (i["bb"][2] < bb[0] or i["bb"][0] > bb[2] or i["bb"][3] < bb[1] or i["bb"][1] > bb[3]):
            continue
        if i["bb"][2] < -5 or i["bb"][0] > c.p["w"] + 5 or i["bb"][1] > c.p["h"] + 5:
            continue
        m = "noite" if i["tag"] in escuro else modo
        if i["tag"] == "janelinha":
            # nada aceso atrás dos títulos
            if (i["bb"][0] < 860) if c.nome == "larga" else (i["bb"][1] < 325):
                continue
            cor = "#8f7c52" if modo == "noite" else "#e2c27c"
        elif i["tag"] in ("fundo", "vizinho", "poste") and modo == "meia":
            cor = hexa(mix(rgb(cor_no_modo(i["cor"], i["s"], "noite", False)),
                           rgb(cor_no_modo(i["cor"], i["s"], "meia", False)), .22))
        else:
            cor = cor_no_modo(i["cor"], i["s"], m, i["brilho"])
        op = ' opacity="%s"' % i["op"] if i["op"] else ""
        if i["traco"]:
            out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (i["d"], cor, n(i["traco"]) if i["traco"] > .5 else ".5", op))
        else:
            out.append('<path d="%s" fill="%s"%s/>' % (i["d"], cor, op))
    return "".join(out)


def salvar(nome, w, h, corpo):
    with open(os.path.join(SAIDA, nome + ".svg"), "w", encoding="utf-8") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>\n' % (w, h, w, h, corpo))


def ceu(c):
    p, r = c.p, random.Random(21)
    w, h = p["w"], p["h"]
    o = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1113"/>'
         '<stop offset=".2" stop-color="#1b272d"/><stop offset=".34" stop-color="#354750"/></linearGradient>'
         '<radialGradient id="l"><stop offset="0" stop-color="#ffe8b0" stop-opacity=".2"/><stop offset="1" stop-color="#ffe8b0" stop-opacity="0"/></radialGradient></defs>'
         '<path fill="url(#g)" d="M0 0h%dv%dH0z"/>' % (w, h))
    for _ in range(int(w / 11)):
        o += '<circle cx="%s" cy="%s" r="%s" fill="#f4f6f5" opacity="%.2f"/>' % (
            n(r.uniform(0, w)), n(r.random() ** 1.5 * p["hor"] * .95), n(r.uniform(.5, 1.5)), r.uniform(.25, .85))
    lx, ly, lr = (1530, 88, 26) if c.nome == "larga" else (622, 40, 15)
    o += '<circle cx="%d" cy="%d" r="%d" fill="url(#l)"/>' % (lx, ly, lr * 5)
    o += '<path fill="#ffeecb" d="M%d %da%d %d 0 1 0 %d %da%d %d 0 0 1 -%d -%dz"/>' % (
        lx, ly - lr, lr, lr, lr, lr + lr // 3, int(lr * .95), int(lr * .95), lr, lr + lr // 3)
    # serra no horizonte
    for dy, cor, sem in ((30, "#2c3c44", 1), (12, "#24323a", 2)):
        rr = random.Random(sem)
        q, x = "M0 %d" % h, 0
        q += "L0 %s" % n(p["hor"] - dy)
        while x < w:
            x += w / 9
            q += "Q%s %s %s %s" % (n(x - w / 18), n(p["hor"] - dy - rr.uniform(6, 34)), n(x), n(p["hor"] - dy + rr.uniform(-8, 10)))
        o += '<path fill="%s" d="%sL%d %dZ"/>' % (cor, q, w, h)
    salvar("ceu-" + c.nome, w, h, o)


def plantas(c):
    """Primeiro plano: folhas em silhueta, fora do eixo da casa."""
    w, h = c.p["w"], c.p["h"]
    r = random.Random(5)
    o = ""

    def moita(cx, cy, comp, a0, a1, qtd, cores):
        s = ""
        for i in range(qtd):
            ang = math.radians(a0 + (a1 - a0) * i / (qtd - 1) + r.uniform(-5, 5))
            L, lg = comp * r.uniform(.7, 1.08), comp * r.uniform(.1, .15)
            x1, y1 = cx + math.cos(ang) * L, cy - math.sin(ang) * L + L * .12
            mx, my = cx + math.cos(ang) * L * .5, cy - math.sin(ang) * L * .5 - L * .1
            px, py = math.sin(ang) * lg, math.cos(ang) * lg
            s += '<path fill="%s" d="M%s %sQ%s %s %s %sQ%s %s %s %sZ"/>' % (
                cores[i % len(cores)], *[n(v) for v in (cx, cy, mx + px, my + py, x1, y1, mx - px, my - py, cx, cy)])
            s += '<path fill="none" stroke="#1d282d" stroke-width="1.2" d="M%s %sQ%s %s %s %s"/>' % tuple(
                n(v) for v in (cx, cy, mx, my, x1, y1))
        return s
    cores = ["#0a0f11", "#0d1316", "#10181b"]
    if c.nome == "larga":
        o += moita(230, 960, 330, 20, 150, 15, cores) + moita(60, 900, 380, 10, 110, 12, cores)
        o += moita(1800, 970, 330, 30, 165, 15, cores) + moita(1960, 900, 380, 75, 170, 12, cores)
    else:
        o += moita(262, 930, 120, 30, 140, 11, cores) + moita(180, 930, 190, 20, 130, 10, cores)
        o += moita(650, 935, 125, 40, 155, 11, cores) + moita(735, 930, 190, 50, 160, 10, cores)
    salvar("plantas-" + c.nome, w, h, o)


def main():
    os.makedirs(SAIDA, exist_ok=True)
    for nome, p in CENAS.items():
        c = Cena(nome, p)
        w, h = p["w"], p["h"]
        vizinhanca(c)
        rua(c)
        quintal(c)
        garagem(c)
        casa(c)
        L = luzes(c)
        frente_lote(c)
        # suporte e corpo de cada câmera
        gx, m = portao_x(c)
        c.linhas("pilar", [[(gx + m + .17, 2.3, -.02), (gx + m + .17, 2.8, -.02)]], "#cfd6d6", .08, 0, .8)
        for k in CAMERAS:
            x, y, z = L[k]["ap"]
            tag = {"portao": "pilar", "garagem": "garagem", "quintal": "casa", "porta": "casa"}[k]
            c.camera("cam" + tag, x, y, z, L[k]["vira"])
        ceu(c)
        plantas(c)
        salvar("noite-" + nome, w, h, desenhar(c, "noite"))
        salvar("acesa-" + nome, w, h, desenhar(c, "meia"))
        for k in CAMERAS:
            l = L[k]
            hull, piso = feixe(c, l, 1)
            fora, _ = feixe(c, l, 1.13)
            xs, ys = [q[0] for q in fora], [q[1] for q in fora]
            bb = (min(xs), min(ys), max(xs), max(ys))
            ax, ay = c.pr(*l["ap"])
            R = max(math.hypot(q[0] - ax, q[1] - ay) for q in hull)
            grad = 'gradientUnits="userSpaceOnUse" cx="%s" cy="%s" r="%s"' % (n(ax), n(ay), n(R))
            o = ('<defs><clipPath id="c"><path d="%s"/></clipPath><clipPath id="f"><path d="%s"/></clipPath>'
                 '<radialGradient id="b" %s><stop offset="0" stop-color="#fff6dc" stop-opacity=".85"/><stop offset=".12" stop-color="#ffe8b0" stop-opacity=".46"/>'
                 '<stop offset=".6" stop-color="#ffe8b0" stop-opacity=".15"/><stop offset="1" stop-color="#ffe8b0" stop-opacity=".04"/></radialGradient>'
                 '<radialGradient id="h"><stop offset="0" stop-color="#fff6dc" stop-opacity=".95"/><stop offset=".25" stop-color="#ffe8b0" stop-opacity=".5"/>'
                 '<stop offset="1" stop-color="#ffe8b0" stop-opacity="0"/></radialGradient>'
                 '<g id="s">%s</g></defs>' % (dpath(hull), dpath(fora), grad, desenhar(c, "luz", l["escuro"], bb)))
            o += '<g opacity=".34" clip-path="url(#f)"><use href="#s"/></g><g clip-path="url(#c)"><use href="#s"/></g>'
            o += '<path fill="url(#b)" d="%s"/>' % dpath(hull)
            o += '<circle cx="%s" cy="%s" r="%s" fill="url(#h)"/>' % (n(ax), n(ay), n(R * .16))
            salvar(k + "-" + nome, w, h, o)
            print("%s %-8s --x:%.2f%%; --y:%.2f%%" % (nome, k, ax / w * 100, ay / h * 100))


main()
