#!/usr/bin/env python3
"""Figuras dos capitulos de historia e de funcionamento do computador (livro do Computador 8 Bits).

Gera em tools/livro/_build/img/: linha-do-tempo, lei-de-moore, von-neumann, niveis-abstracao, pipeline,
nucleo-moderno, microcontrolador.
Projeto: Marcos Silva dos Santos (MarcosObel) - GPL-3.0
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib import font_manager
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, '_build', 'img')
os.makedirs(IMG, exist_ok=True)
for f in font_manager.findSystemFonts():
    if 'FiraSans' in f or 'DejaVuSansMono' in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': ['Fira Sans', 'DejaVu Sans'], 'font.size': 10, 'savefig.dpi': 220,
                     'savefig.bbox': 'tight', 'mathtext.fontset': 'dejavusans'})
INK, VERDE, COBRE, AZUL, VERM, CINZA, ROXO, AMAR = ('#1b2430', '#1d6b3a', '#b06a2c', '#2b6cb0', '#c53030', '#8a94a0',
                                                   '#6b46c1', '#b7791f')
MONO = 'DejaVu Sans Mono'


def salvar(fig, nome):
    fig.savefig(os.path.join(IMG, nome + '.png'), facecolor='white')
    plt.close(fig)


def bloco(ax, x, y, w, h, t, cor=AZUL, sub=None, size=9.5, alpha=0.12, lw=1.4, wt='semibold'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.12', facecolor=cor, alpha=alpha,
                                edgecolor='none', zorder=2))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.12', facecolor='none',
                                edgecolor=cor, lw=lw, zorder=3))
    ax.text(x + w / 2, y + h / 2 + (0.16 if sub else 0), t, ha='center', va='center', fontsize=size, weight=wt,
            color=INK, zorder=4)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.22, sub, ha='center', va='center', fontsize=7.6, color=CINZA, zorder=4)


def seta(ax, a, b, cor=INK, lw=1.3, dupla=False):
    ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='<|-|>' if dupla else '-|>', color=cor, lw=lw,
                                                    mutation_scale=11), zorder=5)


# ---------------------------------------------------------------- linha do tempo
def linha_do_tempo():
    fig, ax = plt.subplots(figsize=(7.6, 9.4))
    ax.axis('off')
    y0, y1 = 1935, 2025
    eras = [(1935, 1946, 'Relés e\nmecânica', '#d9c7a7'), (1946, 1958, 'Válvulas', '#e8b48a'),
            (1958, 1966, 'Transistores\ndiscretos', '#b9d3a8'), (1966, 1975, 'CIs SSI/MSI\n(série 7400)', '#a8cfc0'),
            (1975, 1990, 'Micropro-\ncessadores\nLSI/VLSI', '#a9c4e6'), (1990, 2005, 'Pipeline, cache,\nsuperescalar', '#c3b6e6'),
            (2005, 2025, 'Multinúcleo,\nSoC, aceleradores', '#e6b6cf')]
    for a, b, t, c in eras:
        ax.add_patch(Rectangle((-0.4, a), 1.6, b - a, facecolor=c, edgecolor='white', lw=1.5))
        ax.text(0.4, (a + b) / 2, t, ha='center', va='center', fontsize=7.3, weight='semibold', color=INK)
    marcos = [(1941, 'Zuse Z3 — primeiro computador programável (relés)'),
              (1944, 'Harvard Mark I — eletromecânico'),
              (1945, 'ENIAC (≈17 500 válvulas) · relatório de von Neumann (EDVAC)'),
              (1947, 'Transistor — Bell Labs'),
              (1948, 'Manchester Baby — primeiro programa armazenado em memória'),
              (1949, 'EDSAC — Cambridge'),
              (1951, 'UNIVAC I · Wilkes propõe a microprogramação'),
              (1956, 'TX-0 (MIT) — computador transistorizado'),
              (1958, 'Circuito integrado — Kilby (TI); 1959: processo planar — Noyce'),
              (1964, 'IBM System/360 — família compatível, microprogramada · série 7400 TTL'),
              (1965, 'PDP-8 · Lei de Moore'),
              (1966, 'Apollo Guidance Computer — construído com CIs'),
              (1971, 'Intel 4004 — o primeiro microprocessador (2 300 transistores)'),
              (1974, 'Intel 8080 · Motorola 6800 · TI TMS1000 (microcontrolador)'),
              (1975, 'MOS 6502 · Altair 8800'),
              (1976, 'Zilog Z80'),
              (1977, 'Apple II, PET, TRS-80 · arquitetura SAP em livro didático'),
              (1978, 'Intel 8086 — origem da família x86'),
              (1980, 'Intel 8051 — microcontrolador clássico'),
              (1982, 'Commodore 64'),
              (1985, 'ARM1 (RISC) · Intel 80386 (32 bits)'),
              (1989, 'Intel 486 — pipeline e cache no chip'),
              (1993, 'Pentium — superescalar'),
              (1995, 'Pentium Pro — execução fora de ordem'),
              (1996, 'Atmel AVR — base do Arduino (2005)'),
              (2004, 'ARM Cortex-M3 — microcontroladores de 32 bits'),
              (2005, 'Processadores de dois núcleos'),
              (2007, 'Smartphones: SoC com CPU, GPU, rádio e memória'),
              (2012, 'Raspberry Pi'),
              (2020, 'SoCs com dezenas de bilhões de transistores')]
    usados = []
    for ano, t in marcos:
        ty = ano
        while any(abs(ty - u) < 2.55 for u in usados):
            ty += 0.6
        usados.append(ty)
        ax.plot([1.2, 1.5, 1.75], [ano, ano, ty], color=CINZA, lw=0.7)
        ax.plot(1.2, ano, 'o', ms=3, color=INK)
        ax.text(1.8, ty, f'{ano}', ha='left', va='center', fontsize=8, weight='bold', color=COBRE)
        ax.text(2.35, ty, t, ha='left', va='center', fontsize=8, color=INK)
    ax.annotate('este livro:\nlógica TTL dos\nanos 1970', xy=(-0.4, 1972.6), xytext=(-1.75, 1972.6), fontsize=8, color=VERDE,
                ha='center', va='center', weight='semibold',
                arrowprops=dict(arrowstyle='-|>', color=VERDE, lw=1.2))
    for a in range(1940, 2030, 10):
        ax.text(-0.48, a, str(a), ha='right', va='center', fontsize=7.5, color=CINZA)
    ax.set_xlim(-2.6, 9.6); ax.set_ylim(y1 + 1, y0 - 1)
    salvar(fig, 'linha-do-tempo')


# ---------------------------------------------------------------- Lei de Moore
def lei_de_moore():
    dados = [(1971, 2300, '4004'), (1974, 6000, '8080'), (1975, 3510, '6502'), (1976, 8500, 'Z80'),
             (1978, 29000, '8086'), (1979, 68000, '68000'), (1982, 134000, '80286'), (1985, 25000, 'ARM1'),
             (1985, 275000, '80386'), (1989, 1.2e6, '486'), (1993, 3.1e6, 'Pentium'), (1995, 5.5e6, 'Pentium Pro'),
             (2000, 42e6, 'Pentium 4'), (2006, 291e6, 'Core 2 Duo'), (2008, 731e6, 'Core i7'),
             (2013, 1e9, 'Apple A7'), (2020, 16e9, 'Apple M1'), (2021, 57e9, 'M1 Max')]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    anos = np.linspace(1970, 2023, 100)
    ax.semilogy(anos, 2300 * 2 ** ((anos - 1971) / 2), color=CINZA, ls='--', lw=1.1,
                label='dobra a cada 2 anos (Lei de Moore)')
    for a, n, t in dados:
        ax.semilogy(a, n, 'o', color=AZUL if t not in ('ARM1', 'Apple A7', 'Apple M1', 'M1 Max') else VERDE, ms=5)
        dx, dy = (4, 4)
        if t in ('6502', 'ARM1', '8080', 'Pentium'):
            dy = -11
        ax.annotate(t, (a, n), textcoords='offset points', xytext=(dx, dy), fontsize=7.6)
    ax.axhspan(2e3, 2e4, xmin=0, xmax=1, color=VERM, alpha=0.07)
    ax.text(2022, 6e3, 'este computador: da ordem de alguns\nmilhares de transistores na lógica (59 CIs)',
            ha='right', va='center', fontsize=8, color=VERM)
    ax.set_xlabel('ano de lançamento'); ax.set_ylabel('transistores por chip (escala logarítmica)')
    ax.set_title('Transistores num processador: de 2 300 a dezenas de bilhões', fontsize=11, weight='semibold')
    ax.grid(True, which='major', color='#e3e6e8', lw=0.7); ax.set_xlim(1969, 2024)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc='upper left')
    salvar(fig, 'lei-de-moore')


# ---------------------------------------------------------------- von Neumann
def von_neumann():
    fig, ax = plt.subplots(figsize=(7.4, 4.6)); ax.axis('off'); ax.set_xlim(0, 12); ax.set_ylim(0, 7.5)
    ax.add_patch(FancyBboxPatch((0.3, 3.0), 4.6, 4.1, boxstyle='round,pad=0,rounding_size=0.2', facecolor='#f3f6f9',
                                edgecolor=INK, lw=1.4))
    ax.text(2.6, 6.75, 'CPU (processador)', ha='center', fontsize=10.5, weight='bold')
    bloco(ax, 0.6, 5.0, 4.0, 1.2, 'Unidade de controle', ROXO, 'PC, IR, passos, microcódigo')
    bloco(ax, 0.6, 3.3, 1.9, 1.3, 'ULA', COBRE, 'soma, lógica')
    bloco(ax, 2.7, 3.3, 1.9, 1.3, 'Registradores', AZUL, 'A, B, OUT, MAR')
    bloco(ax, 6.6, 4.6, 2.4, 2.3, 'Memória', VERDE, 'programa E dados\n(RAM 16 × 8)')
    bloco(ax, 9.6, 4.6, 2.1, 2.3, 'Entrada / Saída', AMAR, 'chaves DIP,\ndisplay')
    for y, t, c in ((2.2, 'barramento de dados (8 bits)', AZUL), (1.4, 'barramento de endereço (4 bits)', VERDE),
                    (0.6, 'sinais de controle (18)', ROXO)):
        ax.plot([0.5, 11.7], [y, y], color=c, lw=3.2, alpha=0.75, solid_capstyle='round')
        ax.text(6.1, y + 0.18, t, ha='center', fontsize=8.2, color=c, weight='semibold')
    for x in (1.5, 3.6, 7.8, 10.6):
        for y in (2.2, 1.4, 0.6):
            ax.plot([x, x], [y, y + 0.02], 'o', color=INK, ms=2.5)
        seta(ax, (x, 2.25), (x, 3.0 if x < 5 else 4.6), dupla=True)
    salvar(fig, 'von-neumann')


# ---------------------------------------------------------------- niveis de abstracao
def niveis():
    niv = [('Aplicação', 'programa: soma 28 + 14', '#e6b6cf'),
           ('Linguagem de montagem', 'LDA 14 · ADD 15 · OUT · HLT', '#c3b6e6'),
           ('Arquitetura do conjunto de instruções (ISA)', '16 opcodes, operando de 4 bits', '#a9c4e6'),
           ('Microarquitetura', 'barramento, registradores, passos T0…T4, microcódigo', '#a8cfc0'),
           ('Circuitos lógicos', 'registradores 74LS173, somador 74LS283, multiplexadores', '#b9d3a8'),
           ('Portas lógicas', 'NAND, NOR, XOR… (Capítulo de álgebra booleana)', '#e3d79b'),
           ('Transistores', 'bipolares (TTL) dentro de cada CI', '#e8b48a'),
           ('Física', 'tensões de 0 e 5 V, correntes, tempos de propagação', '#d9c7a7')]
    fig, ax = plt.subplots(figsize=(7.2, 4.6)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, len(niv) * 0.62 + 0.2)
    for k, (t, ex, c) in enumerate(niv):
        y = (len(niv) - 1 - k) * 0.62 + 0.1
        ind = k * 0.12
        ax.add_patch(FancyBboxPatch((0.2 + ind, y), 9.6 - 2 * ind, 0.52, boxstyle='round,pad=0,rounding_size=0.08',
                                    facecolor=c, edgecolor='white', lw=1.5))
        ax.text(0.45 + ind, y + 0.26, t, va='center', fontsize=9.2, weight='semibold')
        ax.text(9.6 - ind, y + 0.26, ex, va='center', ha='right', fontsize=8, color='#2d3742')
    salvar(fig, 'niveis-abstracao')


# ---------------------------------------------------------------- pipeline
def pipeline():
    fig, axs = plt.subplots(2, 1, figsize=(7.4, 4.6), gridspec_kw=dict(height_ratios=[1, 1.25]))
    est = ['busca', 'decod.', 'exec.', 'memória', 'grava']
    cores = ['#a9c4e6', '#c3b6e6', '#e8b48a', '#b9d3a8', '#e3d79b']
    for ax in axs:
        ax.set_yticks([]); ax.set_xlim(0, 15); ax.grid(False)
        for s in ('top', 'right', 'left'):
            ax.spines[s].set_visible(False)
    ax = axs[0]
    for i in range(3):
        for k in range(5):
            x = i * 5 + k
            ax.add_patch(Rectangle((x + 0.04, 0.1), 0.92, 0.8, facecolor=cores[k], edgecolor='white'))
            ax.text(x + 0.5, 0.5, f'T{k}', ha='center', va='center', fontsize=8)
        ax.text(i * 5 + 2.5, 1.12, f'instrução {i + 1}', ha='center', fontsize=8.5)
    ax.set_ylim(0, 1.4); ax.set_xticks(range(0, 16, 5))
    ax.set_title('Este computador: uma instrução de cada vez — 5 ciclos por instrução', fontsize=10, loc='left')
    ax = axs[1]
    for i in range(6):
        for k in range(5):
            x = i + k
            if x >= 15:
                continue
            ax.add_patch(Rectangle((x + 0.04, 5 - i - 0.9 + 0.1 - 0.0), 0.92, 0.72, facecolor=cores[k], edgecolor='white'))
            ax.text(x + 0.5, 5 - i - 0.44, est[k], ha='center', va='center', fontsize=6.6)
        ax.text(-0.1, 5 - i - 0.44, f'i{i + 1}', ha='right', va='center', fontsize=8)
    ax.set_ylim(-1.1, 5.2); ax.set_xticks(range(0, 16, 5)); ax.set_xlabel('ciclo de clock')
    ax.set_title('Processador com pipeline: 5 instruções em andamento — 1 termina a cada ciclo', fontsize=10, loc='left')
    fig.tight_layout()
    salvar(fig, 'pipeline')


# ---------------------------------------------------------------- nucleo moderno
def nucleo_moderno():
    fig, ax = plt.subplots(figsize=(7.4, 5.0)); ax.axis('off'); ax.set_xlim(0, 12); ax.set_ylim(0, 8.4)
    bloco(ax, 0.3, 7.0, 3.3, 0.9, 'Previsão de desvios', ROXO, size=8.6)
    bloco(ax, 3.9, 7.0, 3.6, 0.9, 'Busca (várias instr./ciclo)', AZUL, size=8.6)
    bloco(ax, 7.8, 7.0, 3.9, 0.9, 'Cache L1 de instruções', VERDE, size=8.6)
    bloco(ax, 3.9, 5.7, 3.6, 0.9, 'Decodificação → micro-ops', AZUL, size=8.6)
    bloco(ax, 7.8, 5.7, 3.9, 0.9, 'Microcódigo e\ncache de micro-ops', ROXO, size=8.6)
    bloco(ax, 3.9, 4.4, 3.6, 0.9, 'Renomeação de registradores', AZUL, size=8.6)
    bloco(ax, 0.3, 3.1, 11.4, 0.9, 'Escalonador — execução fora de ordem', ROXO, size=8.8)
    for k, t in enumerate(['ULA', 'ULA', 'ULA', 'Desvio', 'Mult/Div', 'Ponto\nflutuante', 'Vetorial\n(SIMD)',
                           'Load', 'Store']):
        bloco(ax, 0.3 + k * 1.27, 1.75, 1.17, 0.95, t, COBRE, size=7.2)
    bloco(ax, 0.3, 0.3, 3.6, 0.95, 'Cache L1 de dados', VERDE, size=8.4)
    bloco(ax, 4.2, 0.3, 3.4, 0.95, 'Cache L2', VERDE, size=8.4)
    bloco(ax, 7.9, 0.3, 3.8, 0.95, 'Cache L3 → memória DRAM', VERDE, size=8.4)
    for a, b in (((5.7, 7.0), (5.7, 6.6)), ((5.7, 5.7), (5.7, 5.3)), ((5.7, 4.4), (5.7, 4.0)), ((5.7, 3.1), (5.7, 2.7)),
                 ((7.8, 7.45), (7.5, 7.45)), ((3.6, 7.45), (3.9, 7.45))):
        seta(ax, a, b)
    ax.text(0.3, 5.0, 'Um único núcleo moderno.\nUm chip tem de 4 a\ndezenas de núcleos,\nmais GPU, NPU,\ncontrolador de memória\ne E/S no mesmo silício.',
            fontsize=8, color=CINZA, va='center')
    salvar(fig, 'nucleo-moderno')


# ---------------------------------------------------------------- microcontrolador
def microcontrolador():
    fig, ax = plt.subplots(figsize=(7.4, 3.9)); ax.axis('off'); ax.set_xlim(0, 12); ax.set_ylim(0, 6.4)
    ax.add_patch(FancyBboxPatch((0.2, 0.2), 11.6, 6.0, boxstyle='round,pad=0,rounding_size=0.25', facecolor='#f6f7f9',
                                edgecolor=INK, lw=1.6))
    ax.text(6.0, 5.85, 'um único chip (ex.: ATmega328P do Arduino Uno, STM32, PIC, 8051)', ha='center', fontsize=9,
            weight='semibold')
    bloco(ax, 0.6, 3.6, 2.8, 1.8, 'CPU', ROXO, 'núcleo de 8 ou 32 bits')
    bloco(ax, 3.8, 4.4, 2.4, 1.0, 'Flash', VERDE, 'programa')
    bloco(ax, 3.8, 3.2, 2.4, 1.0, 'SRAM', VERDE, 'variáveis')
    bloco(ax, 6.6, 4.4, 2.4, 1.0, 'EEPROM', VERDE, 'configuração')
    bloco(ax, 6.6, 3.2, 2.4, 1.0, 'Clock / reset', AMAR, 'oscilador, watchdog')
    bloco(ax, 9.3, 3.2, 2.2, 2.2, 'GPIO', COBRE, 'pinos de E/S')
    for k, t in enumerate(['Timers / PWM', 'UART · SPI · I²C', 'ADC', 'Interrupções']):
        bloco(ax, 0.6 + k * 2.75, 0.6, 2.5, 1.0, t, AZUL, size=8.6)
    ax.plot([0.6, 11.5], [2.35, 2.35], color=INK, lw=3, alpha=0.6)
    ax.text(6.0, 2.5, 'barramento interno', ha='center', fontsize=8, color=CINZA)
    salvar(fig, 'microcontrolador')


def main():
    linha_do_tempo(); lei_de_moore(); von_neumann(); niveis(); pipeline(); nucleo_moderno(); microcontrolador()
    print('historia ->', IMG)


if __name__ == '__main__':
    main()
