#!/usr/bin/env python3
"""Diagramas de portas logicas e mapas de Karnaugh do livro do Computador 8 Bits.

Gera em tools/livro/_build/img/: portas-basicas, demorgan, km-somador, somador-completo, km-overflow, km-clock,
km-7seg, mux-4x1, clock-portas, reset-portas, escrita-portas, ula-bit.
Projeto: Marcos Silva dos Santos (MarcosObel) - GPL-3.0
"""
import os
import math

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Circle, Rectangle, FancyBboxPatch
from matplotlib import font_manager

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, '_build', 'img')
os.makedirs(IMG, exist_ok=True)
for f in font_manager.findSystemFonts():
    if 'FiraSans' in f or 'DejaVuSansMono' in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({'mathtext.fontset': 'dejavusans', 'font.family': ['Fira Sans', 'DejaVu Sans'], 'font.size': 10, 'savefig.dpi': 220, 'savefig.bbox': 'tight'})

INK, VERDE, COBRE, AZUL, VERM, CINZA, ROXO = '#1b2430', '#1d6b3a', '#b06a2c', '#2b6cb0', '#c53030', '#8a94a0', '#6b46c1'
FUNDO = '#eef5f0'
MONO = 'DejaVu Sans Mono'
LW = 1.4


def nova(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    return fig, ax


def salvar(fig, nome):
    fig.savefig(os.path.join(IMG, nome + '.png'), facecolor='white')
    plt.close(fig)


# ---------------------------------------------------------------- primitivas
def fio(ax, *pts, cor=INK, lw=1.1, ls='-'):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=cor, lw=lw, ls=ls, solid_capstyle='round', zorder=2)


def no(ax, p, cor=INK):
    ax.add_patch(Circle(p, 0.055, color=cor, zorder=4))


def rot(ax, p, t, ha='right', va='center', cor=INK, size=9, mono=True, **kw):
    ax.text(p[0], p[1], t, ha=ha, va=va, color=cor, fontsize=size, family=MONO if mono else ['Fira Sans', 'DejaVu Sans'], zorder=5, **kw)


class Porta:
    """Porta logica com simbolo ANSI. (x, y) = meio da parte de tras do corpo."""

    def __init__(self, ax, tipo, x, y, n=2, nome=None, cor=INK, schmitt=False, fundo='white', H=None):
        self.ax, self.tipo = ax, tipo
        base = tipo.replace('n', '', 1) if tipo in ('nand', 'nor') else tipo
        inv = tipo in ('nand', 'nor', 'xnor', 'not')
        H = H or max(0.8, 0.34 * n)
        D = H / 2
        verts, codes = [], []
        if base in ('and',):
            W = 0.5 + D
            p = Path.arc(-90, 90)
            arc = [(x + 0.5 + D * vx, y + D * vy) for vx, vy in p.vertices]
            verts = [(x, y + D), (x, y - D), (x + 0.5, y - D)] + arc[1:] + [(x, y + D)]
            codes = [Path.MOVETO, Path.LINETO, Path.LINETO] + list(p.codes[1:]) + [Path.CLOSEPOLY]
            costas = lambda yy: x
        elif base in ('or', 'xor', 'xnor', 'nor'):
            W = 1.05
            verts = [(x, y - D), (x + 0.6, y - D), (x + W, y), (x + 0.6, y + D), (x, y + D), (x + 0.26, y), (x, y - D),
                     (x, y - D)]
            codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3, Path.CURVE3,
                     Path.CLOSEPOLY]
            costas = lambda yy: x + 2 * ((yy - (y - D)) / (2 * D)) * (1 - (yy - (y - D)) / (2 * D)) * 0.26
        elif base in ('not', 'buf'):
            W = 0.62; D = 0.3
            verts = [(x, y - D), (x, y + D), (x + W, y), (x, y - D)]
            codes = [Path.MOVETO, Path.LINETO, Path.LINETO, Path.CLOSEPOLY]
            costas = lambda yy: x
            n = 1
        ax.add_patch(PathPatch(Path(verts, codes), facecolor=fundo, edgecolor=cor, lw=LW, zorder=3))
        if base in ('xor', 'xnor'):
            vv = [(x - 0.13, y - D), (x + 0.13, y), (x - 0.13, y + D)]
            ax.add_patch(PathPatch(Path(vv, [Path.MOVETO, Path.CURVE3, Path.CURVE3]), facecolor='none', edgecolor=cor,
                                   lw=LW, zorder=3))
        xo = x + W
        if inv:
            ax.add_patch(Circle((xo + 0.07, y), 0.07, facecolor='white', edgecolor=cor, lw=LW, zorder=3))
            xo += 0.14
        if schmitt:
            cx = x + 0.32 if base == 'and' else x + 0.42
            hs = [(cx - 0.12, y - 0.08), (cx + 0.06, y - 0.08), (cx + 0.06, y + 0.08), (cx + 0.12, y + 0.08)]
            hs2 = [(cx - 0.06, y - 0.08), (cx - 0.06, y + 0.08), (cx + 0.12, y + 0.08)]
            fio(ax, *hs, cor=cor, lw=0.8); fio(ax, (cx - 0.12, y - 0.08), (cx - 0.06, y - 0.08), cor=cor, lw=0.8)
            fio(ax, *hs2, cor=cor, lw=0.8)
        self.out = (xo + 0.18, y)
        fio(ax, (xo, y), self.out, cor=cor)
        self.inp = []
        if n == 1:
            ys = [y]
        else:
            m = 0.22 * H if n == 2 else 0.12 * H
            ys = [y + D - m - k * (2 * D - 2 * m) / (n - 1) for k in range(n)]
        for yy in ys:
            p0 = (x - 0.22 - (0.13 if base in ('xor', 'xnor') else 0), yy)
            fio(ax, p0, (costas(yy), yy), cor=cor)
            self.inp.append(p0)
        if nome:
            ax.text(x + W / 2, y - D - 0.12, nome, ha='center', va='top', fontsize=7.2, color=CINZA, family=MONO)


def caixa(ax, x, y, w, h, titulo, cor=INK, fundo='#f4f6f8', size=9, sub=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.06', facecolor=fundo,
                                edgecolor=cor, lw=LW, zorder=3))
    ax.text(x + w / 2, y + h / 2 + (0.12 if sub else 0), titulo, ha='center', va='center', fontsize=size,
            weight='semibold', zorder=5, color=cor)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.2, sub, ha='center', va='center', fontsize=7.5, color=CINZA, zorder=5,
                family=MONO)


def resistor(ax, a, b, nome='', lado='right'):
    (x1, y1), (x2, y2) = a, b
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    m1 = (x1 + ux * (L / 2 - 0.25), y1 + uy * (L / 2 - 0.25)); m2 = (x1 + ux * (L / 2 + 0.25), y1 + uy * (L / 2 + 0.25))
    fio(ax, a, m1); fio(ax, m2, b)
    cx, cy = (m1[0] + m2[0]) / 2, (m1[1] + m2[1]) / 2
    w, h = (0.5, 0.18) if abs(ux) > 0.5 else (0.18, 0.5)
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor='white', edgecolor=INK, lw=LW, zorder=3))
    if nome:
        off = (0.18, 0) if lado == 'right' else ((-0.18, 0) if lado == 'left' else (0, 0.2))
        rot(ax, (cx + off[0], cy + off[1]), nome, ha='left' if lado == 'right' else ('right' if lado == 'left' else 'center'),
            size=8, mono=False)


def capacitor(ax, a, b, nome='', lado='right', polar=False):
    (x1, y1), (x2, y2) = a, b
    vert = abs(x2 - x1) < 1e-6
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    g = 0.06
    if vert:
        s = 1 if y2 > y1 else -1
        fio(ax, a, (cx, cy - s * g)); fio(ax, (cx, cy + s * g), b)
        fio(ax, (cx - 0.2, cy - s * g), (cx + 0.2, cy - s * g), lw=1.8); fio(ax, (cx - 0.2, cy + s * g), (cx + 0.2, cy + s * g), lw=1.8)
    else:
        s = 1 if x2 > x1 else -1
        fio(ax, a, (cx - s * g, cy)); fio(ax, (cx + s * g, cy), b)
        fio(ax, (cx - s * g, cy - 0.2), (cx - s * g, cy + 0.2), lw=1.8); fio(ax, (cx + s * g, cy - 0.2), (cx + s * g, cy + 0.2), lw=1.8)
    if nome:
        if vert:
            if lado == 'left':
                rot(ax, (cx - 0.3, cy), nome, ha='right', size=8, mono=False)
            else:
                rot(ax, (cx + 0.3, cy), nome, ha='left', size=8, mono=False)
        else:
            rot(ax, (cx, cy + 0.32), nome, ha='center', size=8, mono=False)


def terra(ax, p):
    x, y = p
    fio(ax, p, (x, y - 0.12))
    for k, w in enumerate((0.22, 0.14, 0.06)):
        fio(ax, (x - w, y - 0.12 - k * 0.07), (x + w, y - 0.12 - k * 0.07), lw=1.1)


def vcc(ax, p, t='+5 V'):
    x, y = p
    fio(ax, p, (x, y + 0.12)); fio(ax, (x - 0.15, y + 0.12), (x + 0.15, y + 0.12), lw=1.4)
    rot(ax, (x, y + 0.28), t, ha='center', size=8, mono=False)


def botao(ax, a, b, nome=''):
    (x1, y1), (x2, y2) = a, b   # vertical
    cy = (y1 + y2) / 2
    fio(ax, a, (x1, cy + 0.15)); fio(ax, (x1, cy - 0.15), b)
    no(ax, (x1, cy + 0.15)); no(ax, (x1, cy - 0.15))
    fio(ax, (x1 - 0.22, cy + 0.22), (x1 - 0.22, cy - 0.22), lw=1.3)
    fio(ax, (x1 - 0.22, cy), (x1 - 0.4, cy), lw=1.3)
    if nome:
        rot(ax, (x1 - 0.48, cy), nome, ha='right', size=8, mono=False)


# ---------------------------------------------------------------- mapas de Karnaugh
GRAY2 = ['00', '01', '11', '10']


def kmapa(ax, x0, y0, linhas, colunas, valores, grupos, nome_lin, nome_col, titulo='', cel=0.9):
    """valores[r][c] em {'1','0','X'}; grupos = [(cor, [(r0, c0, nr, nc, abertos)])]"""
    nr, nc = len(linhas), len(colunas)
    for r in range(nr):
        for c in range(nc):
            x, y = x0 + c * cel, y0 - (r + 1) * cel
            ax.add_patch(Rectangle((x, y), cel, cel, facecolor='white', edgecolor=INK, lw=1.0, zorder=2))
            v = valores[r][c]
            ax.text(x + cel / 2, y + cel / 2, v, ha='center', va='center', fontsize=12 if v == '1' else 11,
                    color=INK if v == '1' else ('#9aa4ae' if v == '0' else COBRE), weight='semibold' if v == '1' else 'normal',
                    family=MONO, zorder=6)
    for c, t in enumerate(colunas):
        ax.text(x0 + c * cel + cel / 2, y0 + 0.16, t, ha='center', va='bottom', fontsize=9, family=MONO, color=AZUL)
    for r, t in enumerate(linhas):
        ax.text(x0 - 0.14, y0 - r * cel - cel / 2, t, ha='right', va='center', fontsize=9, family=MONO, color=AZUL)
    ax.plot([x0 - 0.75, x0], [y0 + 0.75, y0], color=INK, lw=0.9)
    ax.text(x0 - 0.15, y0 + 0.62, nome_col, ha='left', va='center', fontsize=9, family=MONO, color=AZUL)
    ax.text(x0 - 0.62, y0 + 0.14, nome_lin, ha='center', va='center', fontsize=9, family=MONO, color=AZUL)
    if titulo:
        ax.text(x0 + nc * cel / 2, y0 + 0.95, titulo, ha='center', va='bottom', fontsize=10.5, weight='semibold')
    for k, (cor, rets) in enumerate(grupos):
        ins = 0.07 + 0.05 * (k % 3)
        for (r0, c0, rr, cc, *ab) in rets:
            x = x0 + c0 * cel + ins; y = y0 - (r0 + rr) * cel + ins
            w = cc * cel - 2 * ins; h = rr * cel - 2 * ins
            abertos = ab[0] if ab else ''
            if 'e' in abertos:
                x -= ins + 0.12; w += ins + 0.12
            if 'd' in abertos:
                w += ins + 0.12
            if 'c' in abertos:
                h += ins + 0.12
            if 'b' in abertos:
                y -= ins + 0.12; h += ins + 0.12
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.18', facecolor=cor,
                                        alpha=0.13, edgecolor=cor, lw=1.8, zorder=4, clip_on=False))
    return x0 + nc * cel, y0 - nr * cel


# ---------------------------------------------------------------- figuras
def portas_basicas():
    fig, ax = nova(8.0, 7.2, (-0.4, 12.2), (-0.1, 11.6))
    tipos = [('not', 'NOT', r'$Y = \overline{A}$', '74LS04', ['0→1', '1→0']),
             ('and', 'AND', r'$Y = A \cdot B$', '74LS08', None), ('or', 'OR', r'$Y = A + B$', '74LS32', None),
             ('nand', 'NAND', r'$Y = \overline{A \cdot B}$', '74LS00 / 74LS132', None),
             ('nor', 'NOR', r'$Y = \overline{A + B}$', '74LS02', None), ('xor', 'XOR', r'$Y = A \oplus B$', '74LS86', None),
             ('xnor', 'XNOR', r'$Y = \overline{A \oplus B}$', '74LS266', None), ('buf', 'BUFFER 3 estados', r'$Y = A$ se /OE = 0', '74LS245 / 74HCT541', None)]
    fun = {'and': lambda a, b: a & b, 'or': lambda a, b: a | b, 'nand': lambda a, b: 1 - (a & b),
           'nor': lambda a, b: 1 - (a | b), 'xor': lambda a, b: a ^ b, 'xnor': lambda a, b: 1 - (a ^ b)}
    for k, (t, nome, expr, ci, _) in enumerate(tipos):
        col, lin = k % 2, k // 2
        x, y = 0.6 + col * 6.1, 10.0 - lin * 2.85
        g = Porta(ax, t, x, y, n=1 if t in ('not', 'buf') else 2)
        if t == 'buf':
            fio(ax, (x + 0.31, y + 0.15), (x + 0.31, y + 0.5)); rot(ax, (x + 0.31, y + 0.62), '/OE', ha='center', size=7.5)
            ax.add_patch(Circle((x + 0.31, y + 0.22), 0.06, facecolor='white', edgecolor=INK, lw=1.2, zorder=4))
        ax.text(x + 0.5, y + (1.05 if t == 'buf' else 0.75), nome, ha='center', va='bottom', fontsize=10, weight='semibold', color=VERDE)
        ax.text(x + 0.5, y - 0.75, expr, ha='center', va='top', fontsize=9.5, family='DejaVu Sans')
        ax.text(x + 0.5, y - 1.15, ci, ha='center', va='top', fontsize=7.5, color=CINZA, family=MONO)
        # tabela-verdade
        tx = x + 2.0
        if t in ('not', 'buf'):
            linhas = [('A', 'Y')] + ([('0', '1'), ('1', '0')] if t == 'not' else [('0', '0'), ('1', '1')])
        else:
            linhas = [('A B', 'Y')] + [(f'{a} {b}', str(fun[t](a, b))) for a in (0, 1) for b in (0, 1)]
        for j, (e, s_) in enumerate(linhas):
            yy = y + 0.75 - j * 0.38
            peso = 'bold' if j == 0 else 'normal'
            ax.text(tx, yy, e, fontsize=8.5, family=MONO, va='center', weight=peso)
            ax.text(tx + 1.0, yy, s_, fontsize=8.5, family=MONO, va='center', weight=peso,
                    color=VERM if (s_ == '1' and j) else INK)
        fio(ax, (tx - 0.1, y + 0.56), (tx + 1.35, y + 0.56), lw=0.6, cor=CINZA)
        fio(ax, (tx + 0.82, y + 0.92), (tx + 0.82, y + 0.75 - (len(linhas) - 1) * 0.38 - 0.18), lw=0.6, cor=CINZA)
    salvar(fig, 'portas-basicas')


def demorgan():
    fig, ax = nova(7.6, 3.4, (-0.6, 11.6), (-1.6, 3.4))
    def par(y, t1, t2, e1, e2, inv_in_and):
        g1 = Porta(ax, t1, 0.5, y); g2 = Porta(ax, t2, 6.6, y)
        for p in g2.inp:
            ax.add_patch(Circle((p[0] + 0.16, p[1]), 0.07, facecolor='white', edgecolor=INK, lw=LW, zorder=4))
        for g, x in ((g1, 0.5), (g2, 6.6)):
            rot(ax, (g.inp[0][0] - 0.06, g.inp[0][1]), 'A'); rot(ax, (g.inp[1][0] - 0.06, g.inp[1][1]), 'B')
            rot(ax, (g.out[0] + 0.06, g.out[1]), 'Y', ha='left')
        ax.text(4.25, y, '≡', fontsize=22, ha='center', va='center')
        ax.text(1.0, y - 0.75, e1, ha='center', va='top', fontsize=10, family='DejaVu Sans')
        ax.text(7.1, y - 0.75, e2, ha='center', va='top', fontsize=10, family='DejaVu Sans')
    par(2.3, 'nand', 'or', r'$\overline{A \cdot B}$', r'$\overline{A} + \overline{B}$', True)
    par(-0.3, 'nor', 'and', r'$\overline{A + B}$', r'$\overline{A} \cdot \overline{B}$', False)
    salvar(fig, 'demorgan')


def km_somador():
    fig, ax = nova(7.6, 3.0, (-1.4, 10.4), (-2.6, 1.5))
    v_s = [['0', '1', '0', '1'], ['1', '0', '1', '0']]
    v_c = [['0', '0', '1', '0'], ['0', '1', '1', '1']]
    kmapa(ax, 0, 0.3, ['0', '1'], GRAY2, v_s, [], 'A', r'B $C_{in}$', 'Soma S')
    kmapa(ax, 5.6, 0.3, ['0', '1'], GRAY2, v_c,
          [(AZUL, [(0, 2, 2, 1)]), (VERDE, [(1, 1, 1, 2)]), (VERM, [(1, 2, 1, 2)])], 'A', r'B $C_{in}$', r'Carry de saída $C_{out}$')
    ax.text(1.8, -2.0, r'$S = A \oplus B \oplus C_{in}$  (xadrez: nada a agrupar)', ha='center', fontsize=9.5, family='DejaVu Sans')
    ax.text(7.4, -2.0, r'$C_{out} = B \cdot C_{in} + A \cdot C_{in} + A \cdot B$', ha='center', fontsize=9.5, family='DejaVu Sans')
    ax.text(7.4, -2.42, r'azul: $B \cdot C_{in}$   verde: $A \cdot C_{in}$   vermelho: $A \cdot B$', ha='center', fontsize=8, color=CINZA)
    salvar(fig, 'km-somador')


def somador_completo():
    fig, ax = nova(7.4, 3.6, (-0.8, 10.2), (-2.6, 2.6))
    x1 = Porta(ax, 'xor', 1.6, 1.4, nome='74LS86')
    x2 = Porta(ax, 'xor', 4.6, 1.0, nome='74LS86')
    a1 = Porta(ax, 'and', 4.6, -0.6, nome='74LS08')
    a2 = Porta(ax, 'and', 4.6, -1.8, nome='74LS08')
    o1 = Porta(ax, 'or', 7.0, -1.2, nome='74LS32')
    A, B, C = (0, 1.56), (0, 1.24), (0, 0.55)
    rot(ax, (-0.1, A[1]), 'A'); rot(ax, (-0.1, B[1]), 'B'); rot(ax, (-0.1, C[1]), r'$C_{in}$', mono=False)
    fio(ax, A, x1.inp[0]); fio(ax, B, x1.inp[1])
    # P = A xor B
    P = x1.out
    fio(ax, P, (3.6, P[1]), (3.6, x2.inp[0][1]), x2.inp[0]); no(ax, (3.6, P[1]))
    fio(ax, (3.6, P[1]), (3.6, a1.inp[0][1]), a1.inp[0])
    rot(ax, (3.0, P[1] + 0.18), 'P', ha='center', cor=AZUL)
    fio(ax, C, (3.3, C[1]), (3.3, x2.inp[1][1]), x2.inp[1]); no(ax, (3.3, C[1]))
    fio(ax, (3.3, C[1]), (3.3, a1.inp[1][1]), a1.inp[1])
    fio(ax, (0.6, A[1]), (0.6, a2.inp[0][1]), a2.inp[0]); no(ax, (0.6, A[1]))
    fio(ax, (0.9, B[1]), (0.9, a2.inp[1][1]), a2.inp[1]); no(ax, (0.9, B[1]))
    fio(ax, a1.out, (6.4, a1.out[1]), (6.4, o1.inp[0][1]), o1.inp[0])
    fio(ax, a2.out, (6.4, a2.out[1]), (6.4, o1.inp[1][1]), o1.inp[1])
    fio(ax, x2.out, (8.9, x2.out[1])); rot(ax, (9.0, x2.out[1]), r'$S = A \oplus B \oplus C_{in}$', ha='left', mono=False)
    fio(ax, o1.out, (8.9, o1.out[1])); rot(ax, (9.0, o1.out[1]), r'$C_{out} = A \cdot B + P \cdot C_{in}$', ha='left', mono=False)
    salvar(fig, 'somador-completo')


def km_overflow():
    fig, ax = nova(4.6, 2.6, (-1.4, 4.6), (-2.4, 1.5))
    v = [['0', '1', '0', '0'], ['0', '0', '0', '1']]
    kmapa(ax, 0, 0.3, ['0', '1'], GRAY2, v, [(VERM, [(0, 1, 1, 1)]), (AZUL, [(1, 3, 1, 1)])], r'$a_7$', r'$b_7\ s_7$',
          'Estouro com sinal V')
    ax.text(1.8, -2.05, r'$V = \overline{a_7} \cdot \overline{b_7} \cdot s_7 + a_7 \cdot b_7 \cdot \overline{s_7}$', ha='center', fontsize=10, family='DejaVu Sans')
    salvar(fig, 'km-overflow')


def km_clock():
    fig, ax = nova(7.6, 3.1, (-1.6, 10.6), (-2.8, 1.6))
    v = [['0', '1', '1', '0'], ['1', '1', '0', '0']]
    kmapa(ax, 0, 0.3, ['0', '1'], GRAY2, v, [(VERDE, [(0, 1, 1, 2)]), (AZUL, [(1, 0, 1, 2)])], 'MODE', 'AST MONO',
          'CLKSEL (como está na placa)')
    kmapa(ax, 5.8, 0.3, ['0', '1'], GRAY2, v, [(VERDE, [(0, 1, 1, 2)]), (AZUL, [(1, 0, 1, 2)]), (VERM, [(0, 1, 2, 1)])],
          'MODE', 'AST MONO', 'com o termo de consenso')
    ax.text(1.8, -2.05, r'$CLKSEL = MODE \cdot \overline{AST} + \overline{MODE} \cdot MONO$', ha='center', fontsize=9.5, family='DejaVu Sans')
    ax.text(7.6, -2.05, r'$+\ \overline{AST} \cdot MONO$  (vermelho)', ha='center', fontsize=9.5, family='DejaVu Sans', color=VERM)
    ax.text(7.6, -2.5, 'elimina o pulso falso ao trocar de modo', ha='center', fontsize=8, color=CINZA)
    salvar(fig, 'km-clock')


def km_7seg():
    fig, ax = nova(8.0, 4.0, (-1.6, 11.4), (-4.9, 1.7))
    lin = ['00', '01', '11', '10']
    def mapa(on):
        v = []
        for r in lin:
            row = []
            for c in GRAY2:
                m = int(r + c, 2)
                row.append('X' if m > 9 else ('1' if m in on else '0'))
            v.append(row)
        return v
    va = mapa({0, 2, 3, 5, 6, 7, 8, 9})
    vg = mapa({2, 3, 4, 5, 6, 8, 9})
    kmapa(ax, 0, 0.3, lin, GRAY2, va,
          [(AZUL, [(2, 0, 2, 4)]), (VERDE, [(0, 2, 4, 2)]), (ROXO, [(1, 1, 2, 2)]),
           (VERM, [(0, 0, 1, 1, 'ec'), (0, 3, 1, 1, 'dc'), (3, 0, 1, 1, 'eb'), (3, 3, 1, 1, 'db')])],
          'A B', 'C D', 'Segmento a')
    kmapa(ax, 6.2, 0.3, lin, GRAY2, vg,
          [(AZUL, [(2, 0, 2, 4)]), (VERDE, [(1, 0, 2, 2)]), (ROXO, [(0, 2, 1, 2, 'c'), (3, 2, 1, 2, 'b')]),
           (VERM, [(0, 3, 4, 1)])],
          'A B', 'C D', 'Segmento g')
    ax.text(1.8, -4.05, r'$a = A + C + B \cdot D + \overline{B} \cdot \overline{D}$', ha='center', fontsize=10, family='DejaVu Sans')
    ax.text(8.0, -4.05, r'$g = A + B \cdot \overline{C} + \overline{B} \cdot C + C \cdot \overline{D}$', ha='center', fontsize=10, family='DejaVu Sans')
    ax.text(4.9, -4.6, 'X = "não importa" (códigos 10 a 15 não existem em BCD)', ha='center', fontsize=8.5, color=COBRE)
    salvar(fig, 'km-7seg')


def mux_4x1():
    fig, ax = nova(7.6, 4.8, (-1.2, 10.4), (-3.8, 3.2))
    ys = [2.2, 0.9, -0.4, -1.7]
    ins = ['C0 = Σ (soma)', 'C1 = AND', 'C2 = OR', 'C3 = XOR/NOT']
    sel = [('nB', 'nA'), ('nB', 'A'), ('B', 'nA'), ('B', 'A')]
    gs = []
    for k, y in enumerate(ys):
        g = Porta(ax, 'and', 4.2, y, n=3)
        gs.append(g)
        fio(ax, (0.4, g.inp[0][1]), g.inp[0]); rot(ax, (0.3, g.inp[0][1]), ins[k], size=8.5, mono=False)
    o = Porta(ax, 'or', 7.0, 0.25, n=4, H=1.6, nome='74LS153 (metade)')
    for g, p in zip(gs, o.inp):
        fio(ax, g.out, (6.4, g.out[1]), (6.4, p[1]), p)
    fio(ax, o.out, (8.6, o.out[1])); rot(ax, (8.7, o.out[1]), 'R', ha='left')
    # linhas de selecao
    xs = {'A': 2.4, 'nA': 2.75, 'B': 3.1, 'nB': 3.45}
    ia = Porta(ax, 'not', 1.3, -2.6, nome=''); ib = Porta(ax, 'not', 1.3, -3.4, nome='')
    fio(ax, (0.6, -2.6), ia.inp[0]); rot(ax, (0.5, -2.6), 'A = AL0', size=8.5)
    fio(ax, (0.6, -3.4), ib.inp[0]); rot(ax, (0.5, -3.4), 'B = AL1', size=8.5)
    top = 2.75
    fio(ax, (0.8, -2.6), (0.8, -2.15), (xs['A'], -2.15), (xs['A'], top)); no(ax, (0.8, -2.6))
    fio(ax, ia.out, (xs['nA'], ia.out[1]), (xs['nA'], top))
    fio(ax, (0.95, -3.4), (0.95, -3.0), (xs['B'], -3.0), (xs['B'], top)); no(ax, (0.95, -3.4))
    fio(ax, ib.out, (xs['nB'], ib.out[1]), (xs['nB'], top))
    for nm, tx in (('A', '$A$'), ('nA', r'$\overline{A}$'), ('B', '$B$'), ('nB', r'$\overline{B}$')):
        rot(ax, (xs[nm], top + 0.2), tx, ha='center', size=9, mono=False, cor=AZUL)
    for g, (sb, sa) in zip(gs, sel):
        fio(ax, (xs[sb], g.inp[1][1]), g.inp[1]); no(ax, (xs[sb], g.inp[1][1]))
        fio(ax, (xs[sa], g.inp[2][1]), g.inp[2]); no(ax, (xs[sa], g.inp[2][1]))
    ax.text(5.2, -2.7, r'$R = C_0 \overline{B}\,\overline{A} + C_1 \overline{B} A + C_2 B \overline{A} + C_3 B A$', ha='left', fontsize=9, family='DejaVu Sans')
    salvar(fig, 'mux-4x1')


def clock_portas():
    fig, ax = nova(8.2, 4.6, (-1.4, 12.4), (-3.4, 3.4))
    nast = Porta(ax, 'not', 0.6, 2.6, nome='U3 1→2')
    rot(ax, (nast.inp[0][0] - 0.06, 2.6), 'ASTÁVEL (556 p.5)', size=8)
    fio(ax, (nast.inp[0][0] - 0.0, 2.6), nast.inp[0])
    m1 = Porta(ax, 'not', 0.6, -0.4, nome='U3 13→12'); m2 = Porta(ax, 'not', 2.0, -0.4, nome='U3 11→10')
    rot(ax, (m1.inp[0][0] - 0.06, -0.4), 'MODE_SW (SW2)', size=8)
    fio(ax, m1.out, m2.inp[0])
    mi = Porta(ax, 'not', 3.6, -1.4, nome='U3 3→4')
    MODE = (3.25, -0.4)
    fio(ax, m2.out, MODE); no(ax, MODE)
    fio(ax, MODE, (3.25, -1.4), mi.inp[0])
    rot(ax, (3.25, -0.22), 'MODE', ha='center', size=7.5, cor=AZUL)
    g1 = Porta(ax, 'nand', 5.4, 2.0, nome='U2 1,2→3')
    g2 = Porta(ax, 'nand', 5.4, -0.9, nome='U2 4,5→6')
    fio(ax, nast.out, (4.6, nast.out[1]), (4.6, g1.inp[0][1]), g1.inp[0])
    rot(ax, (3.4, 2.75), '/AST', ha='center', size=7.5, cor=AZUL)
    fio(ax, MODE, (4.3, -0.4), (4.3, g1.inp[1][1]), g1.inp[1])
    fio(ax, mi.out, (4.9, mi.out[1]), (4.9, g2.inp[0][1]), g2.inp[0])
    rot(ax, (4.45, -1.6), '/MODE', ha='center', size=7.5, cor=AZUL)
    rot(ax, (0.3, -2.6), 'MONO (556 p.9)', size=8)
    fio(ax, (0.3, -2.6), (5.05, -2.6), (5.05, g2.inp[1][1]), g2.inp[1])
    g4 = Porta(ax, 'nand', 7.6, 0.55, nome='U2 12,13→11')
    fio(ax, g1.out, (7.1, g1.out[1]), (7.1, g4.inp[0][1]), g4.inp[0]); rot(ax, (6.9, 2.18), 'N1', ha='center', size=7.5, cor=AZUL)
    fio(ax, g2.out, (7.1, g2.out[1]), (7.1, g4.inp[1][1]), g4.inp[1]); rot(ax, (6.9, -0.72), 'N2', ha='center', size=7.5, cor=AZUL)
    hl = Porta(ax, 'not', 7.8, 2.4, nome='U3 5→6')
    rot(ax, (hl.inp[0][0] - 0.06, 2.4), 'HLT', size=8)
    g3 = Porta(ax, 'nand', 9.6, 1.0, nome='U2 9,10→8')
    fio(ax, hl.out, (9.0, hl.out[1]), (9.0, g3.inp[0][1]), g3.inp[0]); rot(ax, (9.0, 2.58), '/HLT', ha='center', size=7.5, cor=AZUL)
    fio(ax, g4.out, (9.0, g4.out[1]), (9.0, g3.inp[1][1]), g3.inp[1]); rot(ax, (9.12, 0.22), 'CLKSEL', ha='left', size=7.5, cor=AZUL)
    ck = Porta(ax, 'not', 11.0, -0.6, nome='U3 9→8')
    NCLK = (10.85, 1.0)
    fio(ax, g3.out, (11.9, 1.0)); rot(ax, (12.0, 1.0), '/CLK', ha='left', size=9, cor=VERDE)
    fio(ax, (10.75, 1.0), (10.75, -0.6), ck.inp[0]); no(ax, (10.75, 1.0))
    fio(ax, ck.out, (11.9, -0.6)); rot(ax, (12.0, -0.6), 'CLK', ha='left', size=9, cor=VERDE)
    salvar(fig, 'clock-portas')


def reset_portas():
    fig, ax = nova(8.2, 4.0, (-1.8, 12.2), (-2.9, 2.9))
    BTN = (1.6, 0.9)
    vcc(ax, (1.6, 2.4)); resistor(ax, (1.6, 2.4), BTN, 'R1 10 kΩ')
    no(ax, BTN)
    botao(ax, BTN, (1.6, -1.0), 'RESET'); terra(ax, (1.6, -1.0))
    fio(ax, BTN, (-0.4, 0.9)); capacitor(ax, (-0.4, 0.9), (-0.4, -1.0), 'C1\n10 µF', lado='left')
    no(ax, (1.6, 0.9)); terra(ax, (-0.4, -1.0))
    rot(ax, (2.1, 1.1), '/BTN', ha='center', size=8, cor=AZUL)
    g4 = Porta(ax, 'nand', 3.2, 0.9, schmitt=True, nome='12,13→11')
    fio(ax, BTN, (2.7, 0.9)); fio(ax, (2.7, g4.inp[0][1]), (2.7, g4.inp[1][1]))
    fio(ax, (2.7, g4.inp[0][1]), g4.inp[0]); fio(ax, (2.7, g4.inp[1][1]), g4.inp[1])
    RST = (5.0, 0.9)
    fio(ax, g4.out, RST); no(ax, RST)
    fio(ax, RST, (5.0, 2.3), (11.0, 2.3)); rot(ax, (11.1, 2.3), 'RST → registradores', ha='left', size=8.5, cor=VERDE)
    g3 = Porta(ax, 'nand', 5.6, 0.9, schmitt=True, nome='9,10→8')
    fio(ax, RST, (5.2, 0.9)); fio(ax, (5.2, g3.inp[0][1]), (5.2, g3.inp[1][1]))
    fio(ax, (5.2, g3.inp[0][1]), g3.inp[0]); fio(ax, (5.2, g3.inp[1][1]), g3.inp[1])
    NR = (7.4, 0.9)
    fio(ax, g3.out, NR); no(ax, NR)
    fio(ax, NR, (7.4, 1.65), (11.0, 1.65)); rot(ax, (11.1, 1.65), '/RST → PC', ha='left', size=8.5, cor=VERDE)
    g1 = Porta(ax, 'nand', 8.0, -0.4, schmitt=True, nome='1,2→3')
    fio(ax, NR, (7.4, g1.inp[0][1]), g1.inp[0])
    vcc(ax, (6.6, -0.3)); resistor(ax, (6.6, -0.3), (6.6, -1.2), 'R2 10k', lado='left')
    fio(ax, (6.6, -1.2), (6.6, -1.7)); no(ax, (6.6, -1.7))
    fio(ax, (-0.8, -1.7), (7.6, -1.7), (7.6, g1.inp[1][1]), g1.inp[1])
    rot(ax, (-0.9, -1.7), '/Y5 (passo 5)', size=8.5)
    g2 = Porta(ax, 'nand', 10.0, -0.4, schmitt=True, nome='4,5→6')
    fio(ax, g1.out, (9.6, -0.4)); fio(ax, (9.6, g2.inp[0][1]), (9.6, g2.inp[1][1]))
    fio(ax, (9.6, g2.inp[0][1]), g2.inp[0]); fio(ax, (9.6, g2.inp[1][1]), g2.inp[1])
    rot(ax, (9.35, -0.2), 'SC', ha='center', size=7.5, cor=AZUL)
    fio(ax, g2.out, (11.9, -0.4)); rot(ax, (11.1, -0.75), '/STEPCLR', ha='left', size=8.5, cor=VERDE)
    ax.text(5.6, -2.6, r'74LS132: quatro NAND com Schmitt trigger.   $\overline{STEPCLR} = \overline{RST + Y5}$', ha='center',
            fontsize=8.5, color=CINZA)
    salvar(fig, 'reset-portas')


def escrita_portas():
    fig, ax = nova(8.4, 3.4, (-1.0, 13.0), (-2.6, 2.4))
    rot(ax, (-0.1, 1.0), 'CLK', size=9, cor=VERDE)
    a = Porta(ax, 'nand', 0.9, 1.0, nome='U11 9,10→8')
    fio(ax, (0, 1.0), (0.5, 1.0)); fio(ax, (0.5, a.inp[0][1]), (0.5, a.inp[1][1]))
    fio(ax, (0.5, a.inp[0][1]), a.inp[0]); fio(ax, (0.5, a.inp[1][1]), a.inp[1])
    b = Porta(ax, 'nand', 3.0, 1.0, nome='U11 12,13→11')
    fio(ax, a.out, (2.6, 1.0)); fio(ax, (2.6, b.inp[0][1]), (2.6, b.inp[1][1]))
    fio(ax, (2.6, b.inp[0][1]), b.inp[0]); fio(ax, (2.6, b.inp[1][1]), b.inp[1])
    rot(ax, (2.3, 1.2), 'CLKN', ha='center', size=7.5, cor=AZUL)
    rot(ax, (4.75, 0.8), 'CLKD', ha='center', size=7.5, cor=AZUL)
    capacitor(ax, b.out, (6.2, 1.0), 'C13 1 nF')
    WP = (6.2, 1.0); no(ax, WP)
    resistor(ax, WP, (6.2, -0.6), 'R18 1 kΩ', lado='left'); terra(ax, (6.2, -0.6))
    rot(ax, (6.8, 1.2), 'WPULSE', ha='center', size=7.5, cor=AZUL)
    c = Porta(ax, 'nand', 7.6, 0.75, nome='U11 1,2→3')
    fio(ax, WP, (7.2, 1.0), c.inp[0]) if False else fio(ax, WP, c.inp[0])
    rot(ax, (6.9, 0.2), 'RMI', size=9, cor=VERDE)
    fio(ax, (7.0, 0.2), (7.2, 0.2), (7.2, c.inp[1][1]), c.inp[1])
    caixa(ax, 9.6, -0.2, 1.5, 1.7, 'U10', sub='74LS157')
    fio(ax, c.out, (9.6, c.out[1])); rot(ax, (9.1, 0.95), '/WE_RUN', ha='center', size=7.5, cor=AZUL)
    fio(ax, (8.6, 0.05), (9.6, 0.05)); rot(ax, (9.5, -0.12), '/WE_MAN (botão GRAVAR)', ha='right', va='top', size=7.5)
    fio(ax, (10.35, -0.2), (10.35, -0.7)); rot(ax, (10.35, -0.85), 'RUN (seleção)', ha='center', va='top', size=7.5)
    caixa(ax, 11.9, 0.15, 1.0, 1.0, '74S189', size=8)
    fio(ax, (11.1, 0.65), (11.9, 0.65)); rot(ax, (11.5, 0.85), '/WE', ha='center', size=7.5, cor=AZUL)
    ax.text(6.0, -2.3, r'$\overline{WE_{RUN}} = \overline{WPULSE \cdot RMI}$  →  0 por ≈0,89 µs na subida do CLK, só quando RMI = 1',
            ha='center', fontsize=8.5, color=CINZA)
    salvar(fig, 'escrita-portas')


def ula_bit():
    fig, ax = nova(8.4, 5.4, (-1.6, 12.6), (-4.2, 4.6))
    Ai, Bi = (-0.4, 3.6), (-0.4, 2.9)
    rot(ax, (Ai[0] - 0.1, Ai[1]), 'Aᵢ', cor=VERDE, size=10); rot(ax, (Bi[0] - 0.1, Bi[1]), 'Bᵢ', cor=VERDE, size=10)
    rot(ax, (-0.5, 1.6), 'SUB_B', size=8.5, cor=COBRE); rot(ax, (-0.5, -2.3), 'NOT_B', size=8.5, cor=COBRE)
    xa, xb = 0.3, 0.6
    fio(ax, Ai, (xa, Ai[1])); fio(ax, Bi, (xb, Bi[1]))
    # XOR do SUB
    x1 = Porta(ax, 'xor', 2.2, 2.0, nome='74LS86 (U3/U4)')
    fio(ax, (xb, Bi[1]), (xb, x1.inp[0][1]), x1.inp[0]); no(ax, (xb, x1.inp[0][1]))
    fio(ax, (-0.4, 1.6), (1.6, 1.6), (1.6, x1.inp[1][1]), x1.inp[1])
    # somador (caixa)
    caixa(ax, 4.6, 2.3, 1.5, 1.5, 'Σ', sub='74LS283')
    fio(ax, (xa, Ai[1]), (4.6, Ai[1])); no(ax, (xa, Ai[1]))
    fio(ax, x1.out, (4.0, x1.out[1]), (4.0, 2.7), (4.6, 2.7)); rot(ax, (4.2, 2.88), 'BXᵢ', ha='center', size=7.5, cor=AZUL)
    fio(ax, (5.35, 4.3), (5.35, 3.8)); rot(ax, (5.35, 4.4), 'carry do bit anterior', ha='center', va='bottom', size=7.5, mono=False)
    fio(ax, (5.35, 2.3), (5.35, 1.95)); rot(ax, (5.35, 1.85), 'carry →', ha='center', va='top', size=7.5, mono=False)
    # AND, OR
    an = Porta(ax, 'and', 4.6, 0.6, nome='74LS08')
    orr = Porta(ax, 'or', 4.6, -0.8, nome='74LS32')
    for g in (an, orr):
        fio(ax, (xa, g.inp[0][1]), g.inp[0]); no(ax, (xa, g.inp[0][1]))
        fio(ax, (xb, g.inp[1][1]), g.inp[1]); no(ax, (xb, g.inp[1][1]))
    # NOT: BN = B or NOT_B ; X = A xor BN
    on = Porta(ax, 'or', 2.2, -2.6, nome='74LS32 (U9/U11)')
    fio(ax, (xb, on.inp[0][1]), on.inp[0])
    fio(ax, (-0.4, -2.3), (1.8, -2.3)) if False else None
    fio(ax, (-0.4, -2.3), (1.4, -2.3), (1.4, on.inp[1][1]), on.inp[1]) if False else None
    fio(ax, (-0.4, -2.3), (1.6, -2.3), (1.6, on.inp[1][1]), on.inp[1])
    xo = Porta(ax, 'xor', 4.6, -2.4, nome='74LS86 (U10/U12)')
    fio(ax, (xa, Ai[1]), (xa, xo.inp[0][1]), xo.inp[0])
    fio(ax, on.out, (3.9, on.out[1]), (3.9, xo.inp[1][1]), xo.inp[1]); rot(ax, (3.75, -2.95), 'BNᵢ', ha='center', size=7.5, cor=AZUL)
    fio(ax, (xb, Bi[1]), (xb, on.inp[0][1]))
    # mux
    caixa(ax, 8.0, -2.9, 1.5, 6.4, 'MUX\n4 → 1', sub=None)
    ax.text(8.75, 3.2, '74LS153', ha='center', fontsize=7.5, color=CINZA, family=MONO)
    ent = [(3.05, 'C0'), (0.6, 'C1'), (-0.8, 'C2'), (-2.4, 'C3')]
    fio(ax, (6.1, 3.05), (8.0, 3.05))
    fio(ax, an.out, (8.0, an.out[1])); fio(ax, orr.out, (8.0, orr.out[1])); fio(ax, xo.out, (8.0, xo.out[1]))
    for y, t in ent:
        rot(ax, (8.08, y), t, ha='left', size=7.5, cor=AZUL)
    rot(ax, (6.9, 3.25), 'soma/sub', ha='center', size=7.5, mono=False)
    rot(ax, (6.9, 0.8), 'AND', ha='center', size=7.5, mono=False)
    rot(ax, (6.9, -0.6), 'OR', ha='center', size=7.5, mono=False)
    rot(ax, (6.9, -2.2), 'XOR / NOT', ha='center', size=7.5, mono=False)
    fio(ax, (8.5, -3.6), (8.5, -2.9)); fio(ax, (9.0, -3.6), (9.0, -2.9))
    rot(ax, (8.5, -3.72), 'AL1', ha='center', va='top', size=8, cor=COBRE); rot(ax, (9.0, -3.72), 'AL0', ha='center', va='top', size=8, cor=COBRE)
    fio(ax, (9.5, 0.3), (10.5, 0.3))
    Porta(ax, 'buf', 10.5, 0.3)
    rot(ax, (9.95, 0.5), 'Rᵢ', ha='center', size=8, cor=AZUL)
    fio(ax, (10.81, 0.45), (10.81, 1.1)); rot(ax, (10.81, 1.2), '/ALUO', ha='center', va='bottom', size=7.5, cor=COBRE)
    ax.add_patch(Circle((10.81, 0.52), 0.06, facecolor='white', edgecolor=INK, lw=1.2, zorder=4))
    fio(ax, (11.3, 0.3), (12.2, 0.3)); rot(ax, (12.25, 0.3), 'Dᵢ', ha='left', size=10, cor=VERDE)
    rot(ax, (10.8, -0.25), '74LS245', ha='center', va='top', size=7.2, cor=CINZA)
    salvar(fig, 'ula-bit')


def main():
    portas_basicas(); demorgan(); km_somador(); somador_completo(); km_overflow(); km_clock(); km_7seg(); mux_4x1()
    clock_portas(); reset_portas(); escrita_portas(); ula_bit()
    print('portas ->', IMG)


if __name__ == '__main__':
    main()
