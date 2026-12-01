#!/usr/bin/env python3
"""Figuras, graficos de calculo e simulacoes do livro do Computador 8 Bits.

Gera tudo em tools/livro/_build/img/. Todas as curvas sao calculadas aqui (formulas mostradas no livro)
ou vem do emulador, que usa os binarios reais das EEPROMs.
Projeto: Marcos Silva dos Santos (MarcosObel) - GPL-3.0
"""
import os
import sys
import math
import json

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
IMG = os.path.join(AQUI, '_build', 'img')
os.makedirs(IMG, exist_ok=True)
sys.path.insert(0, os.path.join(RAIZ, 'firmware', 'ferramentas'))
sys.path.insert(0, os.path.join(RAIZ, 'firmware', 'microcodigo'))
sys.path.insert(0, os.path.join(RAIZ, 'tools', 'gerador-kicad'))

for f in font_manager.findSystemFonts():
    if 'FiraSans' in f or 'DejaVuSansMono' in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({
    'font.family': 'Fira Sans', 'font.size': 10, 'axes.titlesize': 11, 'axes.titleweight': 'semibold',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#55606e', 'axes.labelcolor': '#26303c',
    'xtick.color': '#55606e', 'ytick.color': '#55606e', 'axes.grid': True, 'grid.color': '#e3e6e8',
    'grid.linewidth': 0.7, 'figure.dpi': 110, 'savefig.dpi': 220, 'savefig.bbox': 'tight',
})
INK, VERDE, COBRE, AZUL, ROXO, LARANJA, VERM, CINZA, AMAR = (
    '#1b2430', '#1d6b3a', '#b06a2c', '#2b6cb0', '#6b46c1', '#c05621', '#c53030', '#8a94a0', '#b7791f')
MONO = 'DejaVu Sans Mono'


def salvar(fig, nome):
    fig.savefig(os.path.join(IMG, nome + '.png'), facecolor='white')
    plt.close(fig)


# ---------------------------------------------------------------- 1. niveis logicos TTL
def niveis_ttl():
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.3); ax.grid(False)
    ax.set_ylabel('tensão (V)'); ax.set_xticks([])
    # saida
    ax.add_patch(Rectangle((0.6, 2.7), 2.6, 2.3, fc=VERDE + '30', ec=VERDE))
    ax.add_patch(Rectangle((0.6, 0), 2.6, 0.5, fc=AZUL + '30', ec=AZUL))
    ax.text(1.9, 3.85, 'SAÍDA em 1\nV$_{OH}$ ≥ 2,7 V\n(típico 3,4 V)', ha='center', va='center', fontsize=9, color=VERDE)
    ax.text(1.9, 0.25, 'SAÍDA em 0: V$_{OL}$ ≤ 0,5 V', ha='center', va='center', fontsize=8.5, color=AZUL)
    ax.text(1.9, 5.15, 'o que uma saída 74LS garante', ha='center', fontsize=9, weight='semibold')
    # entrada
    ax.add_patch(Rectangle((6.6, 2.0), 2.6, 3.0, fc=VERDE + '30', ec=VERDE))
    ax.add_patch(Rectangle((6.6, 0), 2.6, 0.8, fc=AZUL + '30', ec=AZUL))
    ax.add_patch(Rectangle((6.6, 0.8), 2.6, 1.2, fc='#fde8e8', ec=VERM, ls='--'))
    ax.text(7.9, 3.5, 'lida como 1\nV$_{IH}$ ≥ 2,0 V', ha='center', va='center', fontsize=9, color=VERDE)
    ax.text(7.9, 1.4, 'zona proibida\n(indefinido)', ha='center', va='center', fontsize=8.5, color=VERM)
    ax.text(7.9, 0.4, 'lida como 0\nV$_{IL}$ ≤ 0,8 V', ha='center', va='center', fontsize=8.5, color=AZUL)
    ax.text(7.9, 5.15, 'o que uma entrada 74LS exige', ha='center', fontsize=9, weight='semibold')
    # margens
    for y0, y1, t, c in ((2.0, 2.7, 'margem em 1\n0,7 V', VERDE), (0.5, 0.8, 'margem em 0\n0,3 V', AZUL)):
        ax.annotate('', xy=(5.0, y0), xytext=(5.0, y1), arrowprops=dict(arrowstyle='<->', color=c, lw=1.6))
        ax.plot([3.2, 6.6], [y1 if c == VERDE else y0, y1 if c == VERDE else y0], color=c, lw=0.8, ls=':')
        ax.plot([3.2, 6.6], [y0 if c == VERDE else y1, y0 if c == VERDE else y1], color=c, lw=0.8, ls=':')
        ax.text(5.15, (y0 + y1) / 2, t, va='center', fontsize=8.5, color=c)
    salvar(fig, 'niveis-ttl')


# ---------------------------------------------------------------- 2. 555 astavel
def c555_astavel():
    R1, C = 1e3, 10e-6
    fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True, gridspec_kw={'height_ratios': [2.2, 1]})
    Rb = 10 + 22e3                     # RV1 em 22 k (exemplo)
    th, tl = math.log(2) * (R1 + Rb) * C, math.log(2) * Rb * C
    t, v, q = [], [], []
    Vcc = 5.0
    tt = 0.0
    vc = 0.0
    # carga inicial de 0 ate 2/3 Vcc
    tau_c = (R1 + Rb) * C
    t0 = -tau_c * math.log(1 - (2 / 3))
    for x in np.linspace(0, t0, 120):
        t.append(x); v.append(Vcc * (1 - math.exp(-x / tau_c))); q.append(1)
    tt = t0
    for ciclo in range(4):
        for x in np.linspace(0, tl, 80):        # descarga 2/3 -> 1/3 por Rb
            t.append(tt + x); v.append(Vcc * 2 / 3 * math.exp(-x / (Rb * C))); q.append(0)
        tt += tl
        for x in np.linspace(0, th, 80):        # carga 1/3 -> 2/3 por R1+Rb
            t.append(tt + x); v.append(Vcc - (Vcc * 2 / 3) * math.exp(-x / tau_c)); q.append(1)
        tt += th
    t = np.array(t) * 1000
    ax = axs[0]
    ax.plot(t, v, color=COBRE, lw=2, label='tensão no capacitor C1')
    for y, s in ((Vcc * 2 / 3, '⅔·Vcc = 3,33 V (limiar THR)'), (Vcc / 3, '⅓·Vcc = 1,67 V (limiar TRIG)')):
        ax.axhline(y, color=CINZA, ls='--', lw=1); ax.text(t[-1] * 1.005, y, s, va='center', fontsize=8, color=INK)
    ax.set_ylabel('V$_{C1}$ (V)'); ax.set_ylim(0, 5.2)
    ax.set_title(f'555 astável com R1 = 1 kΩ, RV1 = 22 kΩ, C1 = 10 µF  →  f = {1 / (th + tl):.2f} Hz'.replace('.', ','))
    axs[1].step(t, np.array(q) * 3.4, where='post', color=VERDE, lw=2)
    axs[1].set_ylim(-0.4, 4.2); axs[1].set_ylabel('saída (V)'); axs[1].set_xlabel('tempo (ms)')
    axs[1].annotate('', xy=(t0 * 1000 + tl * 1000, 3.9), xytext=(t0 * 1000 + tl * 1000 + th * 1000, 3.9),
                    arrowprops=dict(arrowstyle='<->', color=INK))
    axs[1].text(t0 * 1000 + tl * 1000 + th * 500, 4.0, f't$_H$ = {th * 1000:.0f} ms', ha='center', fontsize=8.5)
    salvar(fig, '555-astavel')
    # frequencia x RV1
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    rv = np.linspace(0, 100e3, 400)
    f = 1.44 / ((R1 + 2 * (rv + 10)) * C)
    ax.semilogy(rv / 1000, f, color=VERDE, lw=2.2)
    for r in (0, 10e3, 47e3, 100e3):
        fr = 1.44 / ((R1 + 2 * (r + 10)) * C)
        ax.plot(r / 1000, fr, 'o', color=COBRE)
        ax.annotate((f'{fr:.1f} Hz' if fr < 10 else f'{fr:.0f} Hz').replace('.', ','), (r / 1000, fr), textcoords='offset points', xytext=(6, 6), fontsize=8.5)
    ax.set_xlabel('posição do potenciômetro RV1 (kΩ)'); ax.set_ylabel('frequência do clock (Hz)')
    ax.set_title('Faixa do clock automático: f = 1,44 / ((R1 + 2·(R2 + RV1))·C1)')
    salvar(fig, '555-frequencia')


def c555_mono():
    R, C = 330e3, 330e-9
    T = 1.1 * R * C
    fig, axs = plt.subplots(3, 1, figsize=(7.2, 4.4), sharex=True, gridspec_kw={'height_ratios': [1, 1.6, 1]})
    t = np.linspace(-0.05, 0.3, 1400)
    trig = np.where((t > 0) & (t < 0.02), 0, 5.0)
    vc = np.where((t > 0) & (t < T), 5 * (1 - np.exp(-np.clip(t, 0, None) / (R * C))), 0)
    out = np.where((t > 0) & (t < T), 3.4, 0)
    # repique do botao
    for b in (0.0035, 0.007, 0.011):
        trig = np.where((t > b) & (t < b + 0.0015), 5, trig)
    axs[0].plot(t * 1000, trig, color=AZUL, lw=1.6); axs[0].set_ylabel('TRIG')
    axs[0].text(25, 2.3, 'o botão "repica" várias vezes', fontsize=8.5, color=AZUL)
    axs[1].plot(t * 1000, vc, color=COBRE, lw=2); axs[1].axhline(5 * 2 / 3, color=CINZA, ls='--', lw=1)
    axs[1].text(250, 3.5, '⅔·Vcc', fontsize=8.5); axs[1].set_ylabel('V$_{C4}$ (V)')
    axs[2].plot(t * 1000, out, color=VERDE, lw=2); axs[2].set_ylabel('saída')
    axs[2].set_xlabel('tempo (ms)')
    axs[2].annotate('', xy=(0, 3.9), xytext=(T * 1000, 3.9), arrowprops=dict(arrowstyle='<->', color=INK))
    axs[2].text(T * 500, 4.1, f'T = 1,1·R·C = {T * 1000:.0f} ms — um único pulso', ha='center', fontsize=8.5)
    for a in axs:
        a.set_ylim(-0.4, 5.6)
    salvar(fig, '555-monoestavel')


# ---------------------------------------------------------------- 3. reset RC
def reset_rc():
    R, C = 10e3, 10e-6
    tau = R * C
    t = np.linspace(0, 0.25, 600)
    v = 5 * (1 - np.exp(-t / tau))
    vt = 1.6
    tx = -tau * math.log(1 - vt / 5)
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(t * 1000, v, color=COBRE, lw=2.2, label='/BTN (tensão em C1)')
    ax.axhline(vt, color=VERM, ls='--', lw=1); ax.text(205, vt + 0.1, 'V$_{T+}$ ≈ 1,6 V (74LS132)', fontsize=8.5, color=VERM)
    ax.axhline(0.8, color=AZUL, ls=':', lw=1); ax.text(205, 0.9, 'V$_{T-}$ ≈ 0,8 V', fontsize=8.5, color=AZUL)
    ax.axvspan(0, tx * 1000, color=VERM, alpha=0.08)
    ax.text(tx * 500, 4.3, f'RESET ativo\n{tx * 1000:.0f} ms', ha='center', fontsize=9, color=VERM)
    ax.axvline(tau * 1000, color=CINZA, lw=0.8); ax.text(tau * 1000 + 3, 0.3, 'τ = R·C = 100 ms', fontsize=8.5)
    ax.set_xlabel('tempo depois de ligar (ms)'); ax.set_ylabel('tensão (V)'); ax.set_ylim(0, 5.3)
    ax.set_title('Reset automático ao ligar: carga de C1 (10 µF) por R1 (10 kΩ)')
    salvar(fig, 'reset-rc')
    return tx


# ---------------------------------------------------------------- 4. pulso de escrita da RAM
def pulso_escrita():
    R, C = 1e3, 1e-9
    tau = R * C
    t = np.linspace(-0.5e-6, 4e-6, 900)
    clk = np.where(t >= 0, 3.4, 0.0)
    v = np.where(t >= 0, 3.4 * np.exp(-np.clip(t, 0, None) / tau), 0.0)
    vth = 1.4
    tw = tau * math.log(3.4 / vth)
    fig, axs = plt.subplots(2, 1, figsize=(7.2, 3.8), sharex=True)
    axs[0].plot(t * 1e6, clk, color=VERDE, lw=2); axs[0].set_ylabel('CLK (V)'); axs[0].set_ylim(-0.3, 4)
    axs[1].plot(t * 1e6, v, color=COBRE, lw=2, label='WPULSE')
    axs[1].axhline(vth, color=VERM, ls='--', lw=1)
    axs[1].text(3.0, vth + 0.12, 'limiar da porta ≈ 1,4 V', fontsize=8.5, color=VERM)
    axs[1].axvspan(0, tw * 1e6, color=AZUL, alpha=0.1)
    axs[1].text(tw * 1e6 / 2, 3.6, f'/WE em 0 por ≈ {tw * 1e9:.0f} ns', ha='center', fontsize=9, color=AZUL)
    axs[1].set_ylabel('WPULSE (V)'); axs[1].set_xlabel('tempo (µs)'); axs[1].set_ylim(-0.3, 4.2)
    axs[0].set_title('Diferenciador C13 (1 nF) + R18 (1 kΩ): a subida do clock vira um pulso curto')
    salvar(fig, 'pulso-escrita')
    return tw


# ---------------------------------------------------------------- 5. LED em saida 74LS (reta de carga)
def led_saida_ls():
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    i = np.linspace(0, 8, 200)
    voh = np.clip(3.6 - 0.13 * i - 0.02 * i ** 2, 0, None)   # modelo simplificado da saida 74LS em nivel alto
    ax.plot(i, voh, color=AZUL, lw=2.2, label='saída 74LS em nível 1 (modelo simplificado)')
    for vf, r, c, nome in ((2.0, 470, VERDE, 'LED verde + 470 Ω'), (1.9, 1000, VERM, 'LED vermelho + 1 kΩ')):
        ax.plot(i, vf + i / 1000 * r, color=c, lw=1.6, ls='--', label=f'{nome}: V = V$_F$ + I·R')
        k = np.argmin(abs(voh - (vf + i / 1000 * r)))
        ax.plot(i[k], voh[k], 'o', color=c)
        ax.annotate(f'{i[k]:.1f} mA, saída em {voh[k]:.2f} V', (i[k], voh[k]), textcoords='offset points', xytext=(8, 8), fontsize=8.5)
    ax.axhline(2.0, color=VERM, lw=0.8, ls=':'); ax.text(6.2, 2.06, 'V$_{IH}$ mínimo = 2,0 V', fontsize=8.5, color=VERM)
    ax.set_xlabel('corrente da saída (mA)'); ax.set_ylabel('tensão (V)'); ax.set_ylim(0, 4.6); ax.set_xlim(0, 8)
    ax.legend(fontsize=8, loc='upper right', frameon=False)
    ax.set_title('Ponto de operação de um LED ligado numa saída 74LS (reta de carga)')
    salvar(fig, 'led-saida-ls')


# ---------------------------------------------------------------- 6. multiplexacao do display
def display_mux():
    R1, R2, C = 1e3, 100e3, 15e-9
    f = 1.44 / ((R1 + 2 * R2) * C)
    T = 1 / f
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    n = 12
    t = np.arange(0, n + 1) * T * 1000
    rows = [('clock 555', None)] + [(f'/DIG{k + 1}', k) for k in range(4)]
    for r, (nome, k) in enumerate(rows):
        y = (len(rows) - r) * 1.3
        if k is None:
            xs, ys = [], []
            for j in range(n):
                xs += [t[j], t[j] + T * 500, t[j] + T * 500, t[j + 1]]
                ys += [y + 0.8, y + 0.8, y, y]
            ax.plot(xs, ys, color=VERDE, lw=1.6)
        else:
            xs, ys = [0], [y + 0.8]
            for j in range(n):
                ativo = (j % 4) == k
                yy = y if ativo else y + 0.8
                xs += [t[j], t[j], t[j + 1]]; ys += [ys[-1], yy, yy]
            ax.plot(xs, ys, color=COBRE, lw=1.6)
        ax.text(-0.25, y + 0.4, nome, ha='right', va='center', fontsize=9, family=MONO)
    ax.set_yticks([]); ax.set_xlabel('tempo (ms)'); ax.grid(axis='y', visible=False)
    ax.set_xlim(-2.6, t[-1])
    ax.set_title(f'Varredura: 555 a {f:.0f} Hz → cada dígito aceso {T * 1000:.2f} ms, {f / 4:.0f} vezes por segundo'.replace('.', ','))
    salvar(fig, 'display-mux')
    return f


# ---------------------------------------------------------------- 7. consumo estimado
ICC = {  # mA tipicos aproximados (folhas de dados TI/Microchip/Atmel), media entre saidas em 0 e em 1
    '74LS00': 1.6, '74LS04': 2.4, '74LS08': 3.4, '74LS32': 4.0, '74LS86': 6.1, '74LS132': 7.0, '74LS138': 6.3,
    '74LS139': 6.8, '74LS153': 6.2, '74LS157': 9.7, '74LS161': 18, '74LS173': 19, '74LS245': 58, '74LS283': 22,
    '74S189': 75, 'AT28C16': 15, 'NE555': 3, 'NE556': 6, '74HCT541': 0.5}
VF = {'vermelho': 1.9, 'verde': 2.1, 'amarelo': 2.0, 'azul': 3.0}


def consumo():
    import designs
    from collections import OrderedDict
    nomes = OrderedDict([('BACKPLANE', 'Backplane'), ('CLOCK', 'Clock'), ('RESET', 'Reset'), ('PC', 'PC'), ('RAM', 'RAM/MAR'),
                         ('IR', 'IR'), ('CD', 'Decodif.'), ('CW', 'Palavra ctrl'), ('FETCH', 'Passos'), ('ACC', 'Reg. A'),
                         ('B', 'Reg. B'), ('ALU', 'ULA'), ('OUT', 'Saída'), ('DISPLAY', 'Display')])
    bs = {b.key: b for b in designs.all_boards()}
    tab = []
    for k, nm in nomes.items():
        b = bs[k]
        ci = 0.0
        for c in b.comps.values():
            if c.group == 'IC':
                tipo = c.value.split()[0]
                ci += ICC.get(tipo, 0)
        led = 0.0
        nled = 0
        for c in b.comps.values():
            if c.group == 'LED':
                nled += 1
                cor = next((x for x in VF if x in c.value), 'vermelho')
                # resistor em serie: procura o R ligado ao mesmo no L*
                rv = None
                for r in b.comps.values():
                    if r.group == 'R' and set(r.pins.values()) & ({c.pins.get('1'), c.pins.get('2')} - {'+5V', 'GND'}):
                        rv = r.value
                ohm = float(str(rv).replace('k', 'e3')) if rv else 470
                led += max(0.0, (3.4 - VF[cor]) / ohm * 1000) if cor != 'azul' else max(0.0, (4.9 - VF[cor]) / ohm * 1000)
        if k == 'DISPLAY':
            led += 20     # 1 digito aceso por vez, ~8 segmentos (limitado pelo 74LS139)
        tab.append((nm, ci, led * 0.5 if k not in ('DISPLAY',) else led, nled))   # LEDs: metade acesos em media
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    x = np.arange(len(tab))
    ci = np.array([t[1] for t in tab]); le = np.array([t[2] for t in tab])
    ax.bar(x, ci, color=AZUL, label='circuitos integrados')
    ax.bar(x, le, bottom=ci, color=AMAR, label='LEDs e display (metade acesos)')
    for i, (a, b) in enumerate(zip(ci, le)):
        ax.text(i, a + b + 3, f'{a + b:.0f}', ha='center', fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels([t[0] for t in tab], rotation=40, ha='right', fontsize=8.5)
    ax.set_ylabel('corrente estimada (mA)')
    tot = ci.sum() + le.sum()
    ax.set_title(f'Consumo estimado por placa — total ≈ {tot:.0f} mA ({tot * 5 / 1000:.1f} W em 5 V)'.replace('.', ','))
    ax.legend(frameon=False, fontsize=8.5); ax.grid(axis='x', visible=False)
    salvar(fig, 'consumo')
    return tab, tot


# ---------------------------------------------------------------- 8. caminho critico
def caminho_critico():
    etapas = [('74LS173 clock→Q (reg. A)', 28, 43), ('74LS86 (XOR do SUB)', 12, 23), ('74LS283 bits 0–3 + carry', 16, 24),
              ('74LS283 bits 4–7', 16, 24), ('74LS153 seletor', 14, 23), ('74LS245 para o barramento', 8, 12),
              ('setup do 74LS173 (reg. A)', 17, 20)]
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    for j, (col, lab) in enumerate(((1, 'típico'), (2, 'máximo'))):
        x0 = 0
        for i, e in enumerate(etapas):
            w = e[col]
            ax.barh(j, w, left=x0, color=[AZUL, COBRE, VERDE, VERDE, ROXO, LARANJA, CINZA][i], edgecolor='white')
            if w > 12:
                ax.text(x0 + w / 2, j, f'{w}', ha='center', va='center', color='white', fontsize=8)
            x0 += w
        ax.text(x0 + 3, j, f'{x0} ns', va='center', fontsize=9, weight='semibold')
    ax.set_yticks([0, 1]); ax.set_yticklabels(['típico', 'máximo'])
    ax.set_xlabel('tempo depois da borda do clock (ns)'); ax.set_xlim(0, 210)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=e[0]) for c, e in zip([AZUL, COBRE, VERDE, VERDE, ROXO, LARANJA, CINZA], etapas) if e[0] != '74LS283 bits 4–7'],
              fontsize=7.5, frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.32))
    ax.set_title('Caminho mais lento: do registrador A, pela ULA, até voltar ao registrador A')
    ax.grid(axis='y', visible=False)
    salvar(fig, 'caminho-critico')


# ---------------------------------------------------------------- 9. temporizacao (emulador)
def traco(prog_bytes, ciclos):
    from emulador import Computador
    c = Computador(prog_bytes)
    reg = []
    for _ in range(ciclos):
        if c.parado:
            break
        s = c.sinais()
        fontes = {'PCO': c.pc, 'RMO': c.ram[c.mar], 'IRO': c.ir & 15, 'ACO': c.a, 'ALU': c.ula(s)}
        bus = next((v for k, v in fontes.items() if k in s), None)
        reg.append(dict(T=c.passo, s=sorted(s), bus=bus, pc=c.pc, mar=c.mar, ir=c.ir, a=c.a, b=c.b, out=c.out))
        c.ciclo()
    return reg, c


def forma_de_onda(reg, nome, titulo, sinais=None):
    sinais = sinais or ['PCO', 'MAI', 'RMO', 'IRI', 'PCI', 'IRO', 'BRI', 'ALU', 'ACI', 'ACO', 'ORI', 'RMI', 'JMP', 'HLT']
    usados = [s for s in sinais if any(s in r['s'] for r in reg)]
    n = len(reg)
    linhas = ['CLK', 'passo'] + usados + ['barramento', 'A', 'B', 'PC']
    fig, ax = plt.subplots(figsize=(7.4, 0.36 * len(linhas) + 1.0))
    H = 0.62
    for li, nm in enumerate(linhas):
        y = (len(linhas) - li) * 1.0
        ax.text(-0.15, y + H / 2, nm if nm not in usados or nm in ('ALU',) else nm, ha='right', va='center', fontsize=8.5, family=MONO,
                color=ROXO if nm in usados else INK)
        if nm == 'CLK':
            xs, ys = [], []
            for k in range(n):
                xs += [k, k, k + 0.5, k + 0.5, k + 1]; ys += [y, y + H, y + H, y, y]
            ax.plot(xs, ys, color=VERDE, lw=1.4)
        elif nm in usados:
            xs, ys = [0], [y]
            for k, r in enumerate(reg):
                v = y + H if nm in r['s'] else y
                xs += [k, k, k + 1]; ys += [ys[-1], v, v]
            ax.plot(xs, ys, color=ROXO, lw=1.4)
            for k, r in enumerate(reg):
                if nm in r['s']:
                    ax.add_patch(Rectangle((k, y), 1, H, color=ROXO, alpha=0.12, lw=0))
        else:
            for k, r in enumerate(reg):
                v = {'passo': f"T{r['T']}", 'barramento': '' if r['bus'] is None else str(r['bus']), 'A': str(r['a']),
                     'B': str(r['b']), 'PC': str(r['pc'])}[nm]
                cor = LARANJA if nm == 'barramento' else INK
                if nm == 'barramento' and r['bus'] is None:
                    ax.plot([k, k + 1], [y + H / 2, y + H / 2], color=CINZA, lw=1, ls=':')
                    continue
                ax.add_patch(Polygon([(k + 0.08, y + H / 2), (k + 0.18, y), (k + 0.92, y), (k + 1.0, y + H / 2), (k + 0.92, y + H),
                                      (k + 0.18, y + H)], closed=True, fc=(cor + '18'), ec=cor, lw=0.9))
                ax.text(k + 0.54, y + H / 2, v, ha='center', va='center', fontsize=7.4, family=MONO, color=cor)
    for k in range(0, n + 1):
        ax.axvline(k, color='#e8eaed', lw=0.6, zorder=0)
    for k, r in enumerate(reg):
        if r['T'] == 0:
            ax.axvline(k, color=COBRE, lw=1.0, ls='--', zorder=0)
    ax.set_xlim(-2.4, n + 0.1); ax.set_ylim(0.6, len(linhas) + 1.0)
    ax.set_xticks([k + 0.5 for k in range(n)]); ax.set_xticklabels([str(k + 1) for k in range(n)], fontsize=7)
    ax.set_xlabel('ciclo de clock'); ax.set_yticks([]); ax.grid(False)
    for s in ('left',):
        ax.spines[s].set_visible(False)
    ax.set_title(titulo)
    salvar(fig, nome)


# ---------------------------------------------------------------- 10. chaves DIP
def chaves_dip(linhas, nome, titulo):
    """linhas: [(endereco, byte, comentario)]"""
    n = len(linhas)
    fig, ax = plt.subplots(figsize=(7.4, 0.62 * n + 1.1))
    ax.set_xlim(0, 21); ax.set_ylim(-0.6, n + 0.9); ax.axis('off')
    ax.text(1.9, n + 0.45, 'ENDEREÇO (SW1)', ha='center', fontsize=8.5, weight='semibold', color=AZUL)
    ax.text(7.7, n + 0.45, 'DADO (SW3)  D7 … D0', ha='center', fontsize=8.5, weight='semibold', color=COBRE)
    ax.text(15.4, n + 0.45, 'significado', ha='left', fontsize=8.5, weight='semibold', color=INK)

    def chave(x, y, on):
        ax.add_patch(FancyBboxPatch((x, y), 0.62, 0.86, boxstyle='round,pad=0.01,rounding_size=0.06', fc='#2a3a6e', ec='#1a2448'))
        ax.add_patch(Rectangle((x + 0.12, y + (0.48 if on else 0.08)), 0.38, 0.3, fc='white', ec='#cfd4dc'))

    for i, (end, val, com) in enumerate(linhas):
        y = n - 1 - i
        for b in range(4):
            chave(0.4 + b * 0.75, y, (end >> (3 - b)) & 1)
        for b in range(8):
            chave(4.6 + b * 0.75 + (0.25 if b >= 4 else 0), y, (val >> (7 - b)) & 1)
        ax.text(3.6, y + 0.43, f'{end:2d}', fontsize=8, family=MONO, va='center', color=AZUL)
        ax.text(15.4, y + 0.43, com, fontsize=8.5, family=MONO, va='center')
        ax.text(10.95, y + 0.43, f'{val:3d}', fontsize=8, family=MONO, va='center', color=COBRE)
    ax.text(0.4, -0.5, 'alavanca em CIMA = LIGADA = 1      alavanca em BAIXO = 0', fontsize=8, color=CINZA)
    ax.set_title(titulo, loc='left')
    salvar(fig, nome)


# ---------------------------------------------------------------- 11. 7 segmentos e circulo do complemento de 2
def sete_segmentos():
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); ax.axis('off'); ax.set_xlim(0, 12); ax.set_ylim(0, 6)
    segs = {'a': [(1.2, 5.2), (3.2, 5.2)], 'b': [(3.4, 5.0), (3.4, 3.2)], 'c': [(3.4, 2.8), (3.4, 1.0)],
            'd': [(1.2, 0.8), (3.2, 0.8)], 'e': [(1.0, 2.8), (1.0, 1.0)], 'f': [(1.0, 5.0), (1.0, 3.2)], 'g': [(1.2, 3.0), (3.2, 3.0)]}
    for k, ((x1, y1), (x2, y2)) in segs.items():
        ax.plot([x1, x2], [y1, y2], color=VERM, lw=9, solid_capstyle='round')
        ax.text((x1 + x2) / 2 + (0.35 if x1 == x2 else 0), (y1 + y2) / 2 + (0 if x1 == x2 else 0.35), k, fontsize=11, weight='bold',
                ha='center', va='center', color=INK)
    ax.add_patch(Circle((3.85, 0.75), 0.18, color=VERM)); ax.text(4.2, 0.75, 'dp', fontsize=10, va='center')
    bits = ['D7 = dp', 'D6 = a', 'D5 = b', 'D4 = c', 'D3 = d', 'D2 = e', 'D1 = f', 'D0 = g']
    for i, b in enumerate(bits):
        ax.text(6.0, 5.3 - i * 0.62, b, fontsize=10, family=MONO)
    ax.text(9.2, 5.3, 'exemplos', fontsize=10, weight='semibold')
    for i, (dig, code) in enumerate([('0', 0x7E), ('1', 0x30), ('2', 0x6D), ('7', 0x70), ('8', 0x7F), ('–', 0x01)]):
        ax.text(9.2, 4.6 - i * 0.62, f'"{dig}" = {code:08b}', fontsize=9.5, family=MONO)
    salvar(fig, 'sete-segmentos')


def circulo_comp2():
    from matplotlib.patches import FancyArrowPatch, Arc
    fig, ax = plt.subplots(figsize=(6.2, 6.0)); ax.axis('off'); ax.set_aspect('equal')
    ang = lambda v: math.pi / 2 - v / 256 * 2 * math.pi
    pos = lambda v, r: (r * math.cos(ang(v)), r * math.sin(ang(v)))
    for v in range(256):
        x0, y0 = pos(v, 0.90); x1, y1 = pos(v, 1.0)
        ax.plot([x0, x1], [y0, y1], color=AZUL if v < 128 else VERM, lw=0.55, alpha=0.9)
    # marcas principais a cada 32
    for v in (32, 64, 96, 160, 192, 224):
        x0, y0 = pos(v, 0.86); x1, y1 = pos(v, 1.04)
        ax.plot([x0, x1], [y0, y1], color=INK, lw=1.0)
        s = v if v < 128 else v - 256
        tx, ty = pos(v, 1.16); ax.text(tx, ty, f'{v}', ha='center', va='center', fontsize=9, family=MONO)
        tx, ty = pos(v, 0.74)
        ax.text(tx, ty, f'{s:+d}'.replace('-', '−'), ha='center', va='center', fontsize=9, family=MONO, color=AZUL if v < 128 else VERM)
    # pontos de virada: 255|0 (topo) e 127|128 (base)
    for v, txt_f, txt_d, cor in ((0, '0\n0000 0000', '0', AZUL), (255, '255\n1111 1111', '−1', VERM),
                                 (127, '127\n0111 1111', '+127', AZUL), (128, '128\n1000 0000', '−128', VERM)):
        x0, y0 = pos(v + 0.5, 0.86); x1, y1 = pos(v + 0.5, 1.04)
        ax.plot([x0, x1], [y0, y1], color=cor, lw=1.6)
        desloc = {0: 9, 255: -9, 127: -9, 128: 9}[v]
        tx, ty = pos(v + 0.5 + desloc, 1.22 if v in (0, 255) else 1.24)
        ax.text(tx, ty, txt_f, ha='center', va='center', fontsize=8.2, family=MONO, linespacing=1.15)
        tx, ty = pos(v + 0.5 + desloc * 1.1, 0.72)
        ax.text(tx, ty, txt_d, ha='center', va='center', fontsize=9, family=MONO, color=cor, weight='bold')
    # fronteiras de estouro
    ax.plot([0, 0], [0.80, 1.10], color=INK, lw=2.2)
    ax.plot([0, 0], [-0.80, -1.10], color=VERM, lw=2.2, ls=(0, (2, 1.2)))
    ax.text(0, 1.49, 'estouro sem sinal: 255 + 1 = 0', ha='center', fontsize=9, color=INK, weight='semibold')
    ax.text(0, -1.50, 'estouro com sinal: 127 + 1 = −128', ha='center', fontsize=9, color=VERM, weight='semibold')
    # seta de sentido (+1)
    from matplotlib.patches import FancyArrowPatch
    ax.add_patch(FancyArrowPatch(pos(14, 0.58), pos(50, 0.58), connectionstyle='arc3,rad=-0.25',
                                 arrowstyle='-|>', mutation_scale=12, color=CINZA, lw=1.3))
    tx, ty = pos(30, 0.44); ax.text(tx, ty, '+1', fontsize=9.5, color=CINZA, ha='center', va='center')
    ax.text(0, 0.10, 'fora: sem sinal (0…255)', ha='center', fontsize=9)
    ax.text(0, -0.10, 'dentro: com sinal (−128…+127)', ha='center', fontsize=9)
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.62, 1.62)
    salvar(fig, 'comp2-circulo')


# ---------------------------------------------------------------- 12. pinagens dos CIs
def pinagens():
    import symlib
    L = symlib.build_library()
    tipos = ['74LS00', '74LS04', '74LS08', '74LS32', '74LS86', '74LS132', '74LS138', '74LS139', '74LS153', '74LS157',
             '74LS161', '74LS173', '74LS245', '74HCT541', '74LS283', '74S189', '28C16', 'NE555', 'NE556']
    for t in tipos:
        s = L[t]
        pins = {int(p.num): p.name.replace('~{', '/').replace('}', '') for p in s.pins}
        n = max(pins)
        meio = n // 2
        fig, ax = plt.subplots(figsize=(3.0, 0.32 * meio + 0.9)); ax.axis('off')
        ax.set_xlim(-2.4, 3.4); ax.set_ylim(-0.6, meio + 0.4)
        ax.add_patch(FancyBboxPatch((0, 0), 1.0, meio, boxstyle='round,pad=0.02,rounding_size=0.08', fc='#2b2f36', ec='#111'))
        ax.add_patch(Circle((0.5, meio), 0.16, fc='white', ec='none'))
        ax.text(0.5, meio / 2, t, rotation=90, ha='center', va='center', color='white', fontsize=9, family=MONO, weight='bold')
        for k in range(1, meio + 1):
            y = meio - k + 0.5
            ax.plot([-0.25, 0], [y, y], color='#888', lw=3, solid_capstyle='butt')
            ax.text(-0.32, y, f'{pins.get(k, "NC")}', ha='right', va='center', fontsize=7.5, family=MONO)
            ax.text(0.12, y, str(k), ha='left', va='center', fontsize=6.5, color='white', family=MONO)
            k2 = n - k + 1
            ax.plot([1.0, 1.25], [y, y], color='#888', lw=3, solid_capstyle='butt')
            ax.text(1.32, y, f'{pins.get(k2, "NC")}', ha='left', va='center', fontsize=7.5, family=MONO)
            ax.text(0.88, y, str(k2), ha='right', va='center', fontsize=6.5, color='white', family=MONO)
        salvar(fig, 'pin-' + t)
    return tipos


# ---------------------------------------------------------------- 13. queda de tensao nos cabos
def queda_cabos():
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    L = np.linspace(0.1, 0.9, 50)
    r_m = 0.213          # ohm/m, fio 28 AWG (0,08 mm²)
    for I, c in ((0.1, VERDE), (0.3, COBRE), (0.6, VERM)):
        r = 2 * (r_m * L / 2) + 4 * 0.02      # ida e volta, 2 fios em paralelo cada, + 4 contatos de 20 mOhm/2
        ax.plot(L * 100, I * r * 1000, color=c, lw=2, label=f'{I * 1000:.0f} mA')
    ax.axhline(250, color=CINZA, ls='--', lw=1); ax.text(12, 255, 'queda máxima aceitável ≈ 250 mV (5 V − 4,75 V)', fontsize=8.5)
    ax.set_xlabel('comprimento do cabo (cm)'); ax.set_ylabel('queda de tensão (mV)'); ax.set_ylim(0, 300)
    ax.legend(title='corrente da placa', fontsize=8, frameon=False); ax.set_title('Queda no cabo de alimentação (fio 28 AWG, 2 fios por polo)')
    salvar(fig, 'queda-cabos')


def main():
    niveis_ttl(); c555_astavel(); c555_mono(); reset_rc(); pulso_escrita(); led_saida_ls(); display_mux()
    tab, tot = consumo(); caminho_critico(); sete_segmentos(); circulo_comp2(); pinagens(); queda_cabos()
    import montador
    P = os.path.join(RAIZ, 'firmware', 'programas')
    progs = {}
    for f in sorted(os.listdir(P)):
        if f.endswith('.asm'):
            progs[f] = montador.montar(open(os.path.join(P, f)).read())
    soma = progs['01-soma.asm'][0]
    reg, c = traco(soma, 40)
    forma_de_onda(reg, 'onda-soma', 'Programa 01-soma, ciclo a ciclo (simulação com os binários reais das EEPROMs)')
    json.dump(reg, open(os.path.join(IMG, 'traco-soma.json'), 'w'))
    # instrucao ADD isolada: LDA 14 / ADD 15 / OUT / HLT
    from emulador import Computador  # noqa
    prog = [0x1E, 0x4F, 0xE0, 0xF0] + [0] * 10 + [28, 14]
    reg2, _ = traco(prog, 40)
    forma_de_onda(reg2, 'onda-calculadora', 'Calculadora: LDA 14 · ADD 15 · OUT · HLT com 28 e 14 (simulação)')
    json.dump(reg2, open(os.path.join(IMG, 'traco-calculadora.json'), 'w'))
    chaves_dip([(0, 0x1E, 'LDA 14  carrega o 1º número'), (1, 0x4F, 'ADD 15  soma o 2º número'), (2, 0xE0, 'OUT     mostra no display'),
                (3, 0xF0, 'HLT     para'), (14, 28, '1º número = 28'), (15, 14, '2º número = 14')],
               'dip-calculadora', 'Calculadora: as 6 posições gravadas pelas chaves')
    chaves_dip([(0, 0x1E, 'LDA 14'), (1, 0x5F, 'SUB 15  (subtrai em vez de somar)'), (2, 0xE0, 'OUT'), (3, 0xF0, 'HLT'),
                (14, 5, '1º número = 5'), (15, 9, '2º número = 9')], 'dip-subtracao', 'Subtração 5 − 9: só o endereço 1 muda')
    for f, (mem, *_r) in progs.items():
        usados = max((i for i, b in enumerate(mem) if b), default=0) + 1
        nomes = {0: 'NOP', 1: 'LDA', 2: 'LDI', 3: 'STA', 4: 'ADD', 5: 'SUB', 6: 'AND', 7: 'OR', 8: 'XOR', 9: 'NOT', 10: 'JMP',
                 11: 'JC', 12: 'JZ', 14: 'OUT', 15: 'HLT'}
        linhas = [(i, b, f'{nomes.get(b >> 4, "?"):4s}{b & 15:3d}  / dado {b}') for i, b in enumerate(mem[:16])]
        chaves_dip(linhas[:usados] if usados < 16 else linhas, 'dip-' + f[:-4], f'{f}: o programa nas chaves')
    print('figuras ->', IMG, '| consumo total ≈', round(tot), 'mA')
    json.dump({'consumo': tab, 'total': tot}, open(os.path.join(IMG, 'consumo.json'), 'w'))


if __name__ == '__main__':
    main()
