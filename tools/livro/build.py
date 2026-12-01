#!/usr/bin/env python3
"""Monta o livro tecnico do Computador 8 Bits (PDF para impressao).

    python3 tools/livro/figs.py     # figuras, graficos e simulacoes (uma vez)
    python3 tools/livro/build.py    # gera docs/pdf/livro-computador-8-bits.pdf

Os capitulos ficam em tools/livro/capitulos/*.md (Markdown + HTML). Atalhos aceitos no texto:
    [[fig ARQUIVO | legenda | largura]]   figura numerada (ARQUIVO = docs/... ou nome em _build/img)
    [[esquema PASTA | titulo]]            pagina deitada com o esquema eletrico da placa
    {{NOME:ARG}}                          tabela gerada a partir dos dados do projeto (ver GERADORES)
    $$ ... $$                             equacao em destaque (\\frac{a}{b} vira fracao)
Primeira linha opcional:  %parte I | Titulo | texto   ·   %frente   ·   %apendices
Projeto: Marcos Silva dos Santos (MarcosObel) - GPL-3.0
"""
import os
import re
import sys
import json
import glob
import html
import subprocess

import markdown

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
BUILD = os.path.join(AQUI, '_build')
IMG = os.path.join(BUILD, 'img')
for p in ('tools', 'tools/gerador-kicad', 'firmware/ferramentas', 'firmware/microcodigo'):
    sys.path.insert(0, os.path.join(RAIZ, p))

import designs          # noqa: E402
import symlib           # noqa: E402
import gerar_docs       # noqa: E402
import montador         # noqa: E402
import microcodigo as mc  # noqa: E402
from emulador import Computador  # noqa: E402

SAIDA = os.path.join(RAIZ, 'docs', 'pdf', 'livro-computador-8-bits.pdf')

NOMES = {'CLOCK': 'Clock', 'RESET': 'Reset', 'PC': 'Contador de Programa', 'RAM': 'RAM e MAR',
         'IR': 'Registrador de Instrução', 'CD': 'Decodificador de Controle', 'FETCH': 'Contador de Passos',
         'ACC': 'Registrador A', 'B': 'Registrador B', 'ALU': 'ULA', 'OUT': 'Registrador de Saída',
         'DISPLAY': 'Display Decimal', 'BACKPLANE': 'Backplane', 'CW': 'Palavra de Controle (opcional)'}
gerar_docs.NOMES.update(NOMES)
BOARDS = {b.key: b for b in designs.all_boards()}
LIB = symlib.build_library()
txt = lambda n: (n or 'NC').replace('~{', '/').replace('}', '')
nat = lambda s: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]
esc = html.escape


def tabela(cab, linhas, cls='', cols=None):
    o = [f'<table class="{cls}">']
    if cols:
        o.append('<colgroup>' + ''.join(f'<col style="width:{c}">' for c in cols) + '</colgroup>')
    o.append('<thead><tr>' + ''.join(f'<th>{c}</th>' for c in cab) + '</tr></thead><tbody>')
    for l in linhas:
        o.append('<tr>' + ''.join(f'<td>{c}</td>' for c in l) + '</tr>')
    o.append('</tbody></table>')
    return '\n'.join(o)


# ---------------------------------------------------------------- geradores de tabelas
def g_conectores(key):
    b = BOARDS[key]
    destino = {}
    for placa, j, dest in designs.CABOS:
        if placa == key:
            destino[j] = (f'{NOMES[dest[0]]} {dest[1]}' if isinstance(dest, tuple)
                          else f'Backplane {BOARDS["BACKPLANE"].header_map[dest]} ({dest})')
        elif isinstance(dest, tuple) and dest[0] == key:
            destino[dest[1]] = f'{NOMES[placa]} {j}'
    linhas = []
    for c in sorted((c for c in b.comps.values() if c.group == 'J'), key=lambda c: nat(c.ref)):
        linhas.append([f'<b>{c.ref}</b>', esc(c.value)] + [f'<code>{esc(x)}</code>' for x in c.pinlabels] +
                      [destino.get(c.ref, '—')])
    return tabela(['Ref.', 'Nome', 'Pino 1', 'Pino 2', 'Pino 3', 'Pino 4', 'Cabo liga em'], linhas, 'compacta conn')


def g_bom(key):
    d = {}
    for c in BOARDS[key].comps.values():
        d.setdefault(gerar_docs.tipo(c, LIB), []).append(c.ref)
    linhas = [[str(len(r)), esc(t), ' '.join(sorted(r, key=nat))]
              for t, r in sorted(d.items(), key=lambda x: nat(sorted(x[1], key=nat)[0]))]
    return tabela(['Qtd', 'Componente', 'Referências'], linhas, 'compacta bom', ['7%', '53%', '40%'])


def g_bom_total(_=None):
    tot, _pp, sockets, ics = gerar_docs.bom_total()
    linhas = [[str(v), esc(k)] for k, v in sorted(tot.items(), key=lambda x: (not x[0].startswith('CI'), x[0]))]
    linhas += [[str(v), esc(k)] for k, v in sorted(sockets.items())]
    return tabela(['Qtd', 'Componente (todas as 14 placas)'], linhas, 'compacta bom', ['10%', '90%']) + \
        f'<p class="nota-tab">Total: <b>{ics}</b> circuitos integrados + 1 display de 4 dígitos.</p>'


def bins():
    return {e: open(os.path.join(RAIZ, 'firmware', 'microcodigo', f'EEPROM{e}.bin'), 'rb').read() for e in (0, 1, 2)}


def g_microcodigo(_=None):
    rom = bins()
    linhas = []
    for op, (nome, opnd, passos, desc) in mc.INSTRUCOES.items():
        cel = []
        for t in range(5):
            addr = (op << 3) | t
            s = []
            for sig, n in mc.NOMES.items():
                e, m = sig
                nivel = 1 if rom[e][addr] & m else 0
                if (nivel == 0) if (mc.ATIVO_BAIXO[e] & m) else nivel:
                    s.append(n)
            ordem = list(mc.NOMES.values())
            s.sort(key=ordem.index)
            cel.append(f'<span class="sig">{" ".join(s) or "—"}</span><br><code class="hx">{rom[2][addr]:02X} {rom[1][addr]:02X} '
                       f'{rom[0][addr]:02X}</code>')
        linhas.append([f'<b>{op:X}</b>', f'<b>{nome}</b>'] + cel)
    return tabela(['Op', 'Instr.', 'T0', 'T1', 'T2', 'T3', 'T4'], linhas, 'compacta micro',
                  ['5%', '8%', '17.4%', '17.4%', '17.4%', '17.4%', '17.4%'])


def g_hexdump(arg):
    arq, ini, n = arg.split(',')
    ini, n = int(ini, 0), int(n, 0)
    data = open(os.path.join(RAIZ, arq), 'rb').read()
    o = []
    for a in range(ini, ini + n, 16):
        o.append(f'{a:03X}:  ' + ' '.join(f'{b:02X}' for b in data[a:a + 8]) + '  ' +
                 ' '.join(f'{b:02X}' for b in data[a + 8:a + 16]))
    return '<pre class="hexdump">' + '\n'.join(o) + '</pre>'


def g_traco(arg):
    nome, *r = arg.split(',')
    n = int(r[0]) if r else 99
    reg = json.load(open(os.path.join(IMG, f'traco-{nome}.json')))[:n]
    nomes = {0: 'NOP', 1: 'LDA', 2: 'LDI', 3: 'STA', 4: 'ADD', 5: 'SUB', 6: 'AND', 7: 'OR', 8: 'XOR', 9: 'NOT', 10: 'JMP',
             11: 'JC', 12: 'JZ', 14: 'OUT', 15: 'HLT'}
    linhas = []
    for i, x in enumerate(reg):
        ins = f'{nomes.get(x["ir"] >> 4, "?")} {x["ir"] & 15}' if i >= 2 or x['T'] >= 2 else '(busca)'
        bus = '—' if x['bus'] is None else f'{x["bus"]} <span class="bin">{x["bus"]:08b}</span>'
        linhas.append([str(i + 1), f'T{x["T"]}', ' '.join(x['s']) or '—', bus, str(x['pc']), str(x['mar']),
                       f'{x["ir"]:02X}', ins if x['T'] >= 2 else '', str(x['a']), str(x['b']), str(x['out'])])
    return tabela(['Ciclo', 'Passo', 'Sinais ativos', 'Barramento', 'PC', 'MAR', 'IR', 'Executando', 'A', 'B', 'OUT'],
                  linhas, 'compacta traco', ['6%', '6%', '18%', '17%', '5%', '6%', '6%', '11%', '6%', '6%', '6%'])


def chaves_html(v, n):
    return '<span class="dip">' + ''.join('<i class="on"></i>' if (v >> (n - 1 - i)) & 1 else '<i></i>'
                                          for i in range(n)) + '</span>'


def g_programa(nome):
    caminho = glob.glob(os.path.join(RAIZ, 'firmware', 'programas', '**', nome + '.asm'), recursive=True)[0]
    src = open(caminho, encoding='utf-8').read()
    mem, lista, rot = montador.montar(src)
    coment = {}
    end = 0
    for l in src.splitlines():
        cod, _, com = l.partition(';')
        cod = cod.strip()
        if cod.lower().startswith('.org'):
            end = montador.num(cod.split(None, 1)[1], rot)
            continue
        m = re.match(r'^(\w+):\s*(.*)$', cod)
        if m and not m.group(2).strip():
            continue
        if cod:
            coment[end] = com.strip()
            end += 1
    linhas = []
    for a, v, l in lista:
        linhas.append([str(a), chaves_html(a, 4), chaves_html(v, 8), f'<code>{v:02X}</code>', f'<code>{v:08b}</code>',
                       f'<code>{esc(l)}</code>', esc(coment.get(a, ''))])
    return tabela(['End.', 'Chaves END', 'Chaves DADO', 'Hex', 'Binário', 'Instrução', 'Comentário'], linhas,
                  'compacta prog', ['6%', '12%', '19%', '6%', '11%', '17%', '29%'])


def g_saida(arg):
    nome, *r = arg.split(',')
    mx = int(r[0]) if r else 2000
    caminho = glob.glob(os.path.join(RAIZ, 'firmware', 'programas', '**', nome + '.asm'), recursive=True)[0]
    c = Computador(montador.montar(open(caminho, encoding='utf-8').read())[0])
    s = c.rodar(mx)
    fim = 'parou em HLT' if c.parado else 'laço infinito: a simulação foi interrompida aqui'
    lst = ', '.join(str(x) for x in s[:24]) + (' …' if len(s) > 24 else '')
    return (f'<p class="saida"><b>Display (emulador):</b> {lst} &nbsp;·&nbsp; {c.ciclos} ciclos de clock, {fim}.</p>')


SEG = ['dp', 'a', 'b', 'c', 'd', 'e', 'f', 'g']


def g_display(arg):
    v = int(arg)
    rom = open(os.path.join(RAIZ, 'firmware', 'display', 'DISPLAY.bin'), 'rb').read()
    linhas = []
    for modo in (0, 1):
        for pos in (3, 2, 1, 0):
            addr = (modo << 10) | (pos << 8) | v
            b = rom[addr]
            segs = ''.join(s for i, s in enumerate(SEG) if b & (0x80 >> i)) or '(apagado)'
            linhas.append(['sem sinal' if modo == 0 else 'com sinal', f'DIG{4 - pos}', f'{modo}', f'{pos:02b}',
                           f'<code>{v:08b}</code>', f'<code>{addr:03X}</code>', f'<code>{b:02X}</code>', segs])
    return tabela(['Modo', 'Dígito', 'A10', 'A9 A8', 'A7…A0', 'Endereço', 'Dado', 'Segmentos'], linhas, 'compacta')


ORIGEM = {'CLK': 'Clock U3 pino 8', '~{CLK}': 'Clock U2 pino 8', 'HLT': 'Decodif. U1 IO7', 'RST': 'Reset U1 pino 11',
          '~{RST}': 'Reset U1 pino 8', '~{Y5}': 'Passos U2 pino 10', '~{STEPCLR}': 'Reset U1 pino 6'}
for _e, _chip in ((2, 'U1'), (1, 'U2'), (0, 'U3')):
    _io = {0x80: 7, 0x40: 6, 0x20: 5, 0x10: 4, 0x08: 3, 0x04: 2, 0x02: 1, 0x01: 0}
    for (_ee, _m), _n in mc.NOMES.items():
        if _ee == _e:
            _net = ('~{%s}' % ('ALUO' if _n == 'ALU' else _n)) if mc.ATIVO_BAIXO[_e] & _m else _n
            ORIGEM[_net] = f'Decodif. {_chip} IO{_io[_m]}'


def g_sinais(_=None):
    desc = {'CLK': 'clock do sistema', '~{CLK}': 'clock invertido', 'HLT': 'para o clock', 'RST': 'reset (ativo em 1)',
            '~{RST}': 'reset do PC (ativo em 0)', '~{Y5}': 'chegou ao passo 5', '~{STEPCLR}': 'zera o contador de passos',
            'PCI': 'incrementa o PC', '~{JMP}': 'carrega o PC (salto)', '~{PCO}': 'PC → barramento',
            '~{MAI}': 'barramento → MAR', 'RMI': 'barramento → RAM', '~{RMO}': 'RAM → barramento',
            '~{IRI}': 'barramento → IR', '~{IRO}': 'operando do IR → barramento', '~{ACI}': 'barramento → A',
            '~{ACO}': 'A → barramento', 'SUB': 'subtração', 'AL0': 'seleção da ULA (bit 0)',
            'AL1': 'seleção da ULA (bit 1)', '~{ALUO}': 'ULA → barramento', 'NOT': 'inverte A',
            '~{BRI}': 'barramento → B', '~{ORI}': 'barramento → OUT'}
    linhas = []
    for s, d in desc.items():
        cargas = {}
        n = 0
        for b in BOARDS.values():
            if b.key == 'CW':
                continue
            for c in b.comps.values():
                if c.group != 'IC':
                    continue
                for pin, net in c.pins.items():
                    if net == s:
                        pp = next((p for p in LIB[c.sym].pins if p.num == pin), None)
                        if pp is None or pp.etype not in ('input',):
                            continue
                        cargas[b.key] = cargas.get(b.key, 0) + 1
                        n += 1
        dest = ', '.join(f'{NOMES[k].split(" (")[0]}' + (f' ×{v}' if v > 1 else '') for k, v in cargas.items())
        linhas.append([f'<code>{txt(s)}</code>', 'baixo' if s.startswith('~') else 'alto', d, ORIGEM.get(s, ''), str(n), dest])
    return tabela(['Sinal', 'Ativo', 'Função', 'Origem', 'Cargas', 'Destinos'], linhas, 'compacta',
                  ['10%', '7%', '20%', '17%', '7%', '39%'])


def g_cabos(_=None):
    return markdown.markdown(gerar_docs.md_cabos(), extensions=['tables']).replace('<table>', '<table class="compacta cabos">')


def g_consumo(_=None):
    d = json.load(open(os.path.join(IMG, 'consumo.json')))
    linhas = [[n, f'{ci:.0f}', f'{le:.0f}', str(nl), f'<b>{ci + le:.0f}</b>'] for n, ci, le, nl in d['consumo']]
    linhas.append(['<b>Total</b>', f'{sum(x[1] for x in d["consumo"]):.0f}', f'{sum(x[2] for x in d["consumo"]):.0f}',
                   str(sum(x[3] for x in d['consumo'])), f'<b>{d["total"]:.0f} mA</b>'])
    return tabela(['Placa', 'CIs (mA)', 'LEDs (mA)', 'Nº de LEDs', 'Total (mA)'], linhas, 'compacta num')


def g_pinagens(_=None):
    ims = sorted(glob.glob(os.path.join(IMG, 'pin-*.png')))
    o = ['<div class="pinagens">']
    for f in ims:
        o.append(f'<img src="{f}">')
    o.append('</div>')
    return '\n'.join(o)


def g_testes(_=None):
    d = json.load(open(os.path.join(RAIZ, 'firmware', 'programas', 'testes', 'esperado.json')))
    corr = {'le de volta': 'lê de volta', 'numero': 'número', 'instrucao': 'instrução', 'operacao': 'operação',
            'nao': 'não', 'subtracao': 'subtração', 'tambem': 'também', 'logica': 'lógica', 'laco': 'laço',
            'apos': 'após', 'saida': 'saída', 'sequencia': 'sequência', 'volta': 'volta'}
    linhas = []
    for t in d:
        ti = t['titulo']
        for a, b in corr.items():
            ti = ti.replace(a, b)
        s = ', '.join(str(x) for x in t['saida'][:6]) + (' …' if len(t['saida']) > 6 else '')
        linhas.append([f'<code>{t["nome"]}.asm</code>', esc(ti), s])
    return tabela(['Programa', 'O que testa', 'Display esperado'], linhas, 'compacta', ['24%', '52%', '24%'])


GERADORES = {'conectores': g_conectores, 'bom': g_bom, 'bom-total': g_bom_total, 'microcodigo': g_microcodigo,
             'hexdump': g_hexdump, 'traco': g_traco, 'programa': g_programa, 'saida': g_saida, 'display': g_display,
             'sinais': g_sinais, 'cabos': g_cabos, 'consumo': g_consumo, 'pinagens': g_pinagens, 'testes': g_testes}


# ---------------------------------------------------------------- esquemas (PDF -> PNG)
def esquema_png(pasta):
    os.makedirs(os.path.join(BUILD, 'esq'), exist_ok=True)
    png = os.path.join(BUILD, 'esq', pasta + '.png')
    pdf = os.path.join(RAIZ, 'hardware', 'fabricacao', pasta, '0-esquematico.pdf')
    if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(pdf):
        subprocess.run(['pdftoppm', '-r', '200', '-png', '-singlefile', pdf, png[:-4]], check=True)
    return png


# ---------------------------------------------------------------- pre-processamento
def img_path(a):
    a = a.strip()
    if a.startswith('docs/') or a.startswith('hardware/'):
        return os.path.join(RAIZ, a)
    return os.path.join(IMG, a if '.' in os.path.basename(a) else a + '.png')


def equacao(m):
    s = m.group(1).strip()
    for a, b in (('\\qquad', '&emsp;&emsp;'), ('\\quad', '&emsp;'), ('\\cdot', '·'), ('\\approx', '≈'),
                 ('\\times', '×'), ('\\leq', '≤'), ('\\geq', '≥'), ('\\Omega', 'Ω'), ('\\mu', 'µ'),
                 ('\\tau', 'τ'), ('\\Delta', 'Δ'), ('\\ln', '<span class="rm">ln</span>'),
                 ('\\left', ''), ('\\right', ''), ('\\Rightarrow', '⇒'), ('\\gg', '≫'), ('\\ll', '≪'),
                 ('\\lt', '&lt;'), ('\\gt', '&gt;'), ('\\ ', '&#8201;'), ('\\,', '&#8201;')):
        s = s.replace(a.replace('\\\\', '\\'), b)
    s = re.sub(r'\\overline\{([^{}]*)\}', r'<span class="ov">\1</span>', s)
    s = re.sub(r'\\text\{([^{}]*)\}', r'<span class="rm">\1</span>', s)
    s = re.sub(r'_\{([^{}]*)\}', r'<sub>\1</sub>', s)
    s = re.sub(r'_([A-Za-z0-9]+)', r'<sub>\1</sub>', s)
    s = re.sub(r'\^\{([^{}]*)\}', r'<sup>\1</sup>', s)
    s = re.sub(r'\^([A-Za-z0-9−]+)', r'<sup>\1</sup>', s)
    for _ in range(3):
        s = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}',
                   r'<span class="frac"><span class="num">\1</span><span class="den">\2</span></span>', s)
    return f'\n<div class="eq">{s}</div>\n'


REFS = {}


class Livro:
    def __init__(self):
        self.cap = 0
        self.apendice = False
        self.toc = []

    def rotulo(self):
        return chr(ord('A') + self.cap - 1) if self.apendice else str(self.cap)

    def preprocessa(self, src):
        nfig = [0]

        def fig(m):
            partes = [p.strip() for p in m.group(1).split('|')]
            arq, leg = partes[0], partes[1] if len(partes) > 1 else ''
            larg = partes[2] if len(partes) > 2 else '100%'
            nfig[0] += 1
            n = f'{self.rotulo()}.{nfig[0]}'
            return (f'\n<figure class="fig" style="width:{larg}"><img src="{img_path(arq)}">'
                    f'<figcaption><b>Figura {n}</b> — {leg}</figcaption></figure>\n')

        def esquema(m):
            pasta, tit = [p.strip() for p in m.group(1).split('|')]
            return (f'\n<div class="esquema-pg"><p class="esq-tit">{tit}</p>'
                    f'<img src="{esquema_png(pasta)}"></div>\n')

        def ger(m):
            nome, _, arg = m.group(1).partition(':')
            return '\n' + GERADORES[nome](arg or None) + '\n'

        src = re.sub(r'\[\[cap ([\w-]+)\]\]', lambda m: REFS.get(m.group(1)) or (print('REF?', m.group(1)) or 'Capítulo ?'), src)
        src = re.sub(r'^\$\$(.+?)\$\$\s*$', equacao, src, flags=re.M)
        src = re.sub(r'\[\[fig (.+?)\]\]', fig, src)
        src = re.sub(r'\[\[esquema (.+?)\]\]', esquema, src)
        src = re.sub(r'\{\{([\w-]+(?::[^}]*)?)\}\}', ger, src)
        return src

    def capitulo(self, arq):
        src = open(arq, encoding='utf-8').read()
        primeira, _, resto = src.partition('\n')
        if primeira.startswith('%parte'):
            num, tit, texto = [p.strip() for p in primeira[6:].split('|')]
            pid = f'parte-{num.lower()}'
            self.toc.append(('parte', pid, f'Parte {num}', tit))
            corpo = markdown.markdown(resto, extensions=['tables', 'md_in_html', 'attr_list'])
            return (f'<section class="parte" id="{pid}"><p class="parte-num">Parte {num}</p>'
                    f'<h1 class="parte-tit">{tit}</h1><p class="parte-txt">{texto}</p>{corpo}</section>')
        frente = False
        if primeira.startswith('%frente'):
            frente, src = True, resto
        elif primeira.startswith('%apendices'):
            self.apendice, self.cap, src = True, 0, resto
        if not frente:
            self.cap += 1
        src = self.preprocessa(src)
        corpo = markdown.markdown(src, extensions=['tables', 'fenced_code', 'md_in_html', 'attr_list', 'sane_lists'])
        rot = self.rotulo()
        nsec = [0, 0]

        def h(m):
            nivel, tit = int(m.group(1)), m.group(3)
            attrs = re.sub(r' id="[^"]*"', '', m.group(2) or '')
            limpo = re.sub('<[^>]+>', '', tit)
            if nivel == 1:
                cid = f'cap-{rot}' if not frente else 'frente-' + re.sub(r'\W+', '-', limpo.lower())
                if frente:
                    self.toc.append(('frente', cid, '', limpo))
                    return f'<h1 class="cap frente" id="{cid}"{attrs}>{tit}</h1>'
                pref = f'Apêndice {rot}' if self.apendice else f'Capítulo {rot}'
                self.toc.append(('cap', cid, pref, limpo))
                return (f'<p class="cap-num">{pref}</p><h1 class="cap" id="{cid}"{attrs} data-rot="{rot}">{tit}</h1>')
            if frente or nivel > 3 or 'class="sem-num"' in attrs:
                return m.group(0)
            if nivel == 2:
                nsec[0] += 1; nsec[1] = 0
                sid = f's-{rot}-{nsec[0]}'
                n = f'{rot}.{nsec[0]}'
                self.toc.append(('sec', sid, n, limpo))
                return f'<h2 id="{sid}"{attrs}><span class="sn">{n}</span> {tit}</h2>'
            nsec[1] += 1
            return f'<h3{attrs}><span class="sn">{rot}.{nsec[0]}.{nsec[1]}</span> {tit}</h3>'

        corpo = re.sub(r'<h([123])((?: [^>]*)?)>(.*?)</h\1>', h, corpo, flags=re.S)
        classe = 'capitulo apendice' if self.apendice else ('capitulo frente' if frente else 'capitulo')
        return f'<section class="{classe}">{corpo}</section>'

    def sumario(self):
        o = ['<section class="sumario"><h1 class="cap frente" id="sumario">Sumário</h1><ul class="toc">']
        for tipo, i, n, t in self.toc:
            if tipo == 'parte':
                o.append(f'<li class="t-parte"><a href="#{i}"><span>{n} — {t}</span></a></li>')
            elif tipo == 'cap':
                o.append(f'<li class="t-cap"><a href="#{i}"><span class="tn">{n.split()[-1]}</span>{t}</a></li>')
            elif tipo == 'frente':
                o.append(f'<li class="t-frente"><a href="#{i}">{t}</a></li>')
            else:
                o.append(f'<li class="t-sec"><a href="#{i}"><span class="tn">{n}</span>{t}</a></li>')
        o.append('</ul></section>')
        return '\n'.join(o)


def capa_fundo():
    """Fundo da capa em SVG: verde de placa de circuito, trilhas de cobre e vias, luz atras da foto."""
    import random
    rnd = random.Random(8)
    W, H = 210, 297
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#0b2618"/><stop offset=".55" stop-color="#11351f"/>'
         '<stop offset="1" stop-color="#0a2216"/></linearGradient>'
         '<radialGradient id="luz" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#2f7a4d" stop-opacity=".55"/>'
         '<stop offset="1" stop-color="#2f7a4d" stop-opacity="0"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#g)"/>']
    # trilhas: barramento de 8 linhas que atravessa a capa, mais trilhas soltas
    cobre = '#c8823f'
    for i in range(8):
        y = 140 - i * 2.4
        x = 182 + i * 2.4
        o.append(f'<path d="M -2 {y} H {x - 8} L {x} {y - 8} V -2" fill="none" '
                 f'stroke="{cobre}" stroke-opacity=".26" stroke-width=".75"/>')
    for _ in range(26):
        x, y = rnd.uniform(5, 205), rnd.choice([rnd.uniform(4, 60), rnd.uniform(238, 292)])
        pts = [(x, y)]
        for _ in range(rnd.randint(2, 4)):
            ang = rnd.choice([0, 45, 90, 135, 180, 225, 270, 315])
            import math
            L = rnd.uniform(8, 30)
            x += L * math.cos(math.radians(ang)); y += L * math.sin(math.radians(ang))
            pts.append((x, y))
        d = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts)
        o.append(f'<path d="{d}" fill="none" stroke="{cobre}" stroke-opacity=".16" stroke-width=".7"/>')
        for px, py in (pts[0], pts[-1]):
            o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.3" fill="none" stroke="{cobre}" '
                     f'stroke-opacity=".28" stroke-width=".55"/>')
    o.append(f'<ellipse cx="105" cy="196" rx="112" ry="62" fill="url(#luz)"/>')
    o.append('</svg>')
    f = os.path.join(BUILD, 'capa-fundo.svg')
    open(f, 'w').write('\n'.join(o))
    return f


def capa():
    img = os.path.join(RAIZ, 'docs', 'imagens', 'montagem', 'montagem-final.png')
    bits = '00101010'
    leds = ''.join(f'<span class="bit"><i class="{"on" if b == "1" else ""}"></i><small>D{7 - k}</small></span>'
                   for k, b in enumerate(bits))
    return f'''
<section class="capa" style="background-image: url('{capa_fundo()}')">
  <div class="capa-topo">
    <p class="capa-serie">Eletrônica digital na prática</p>
    <h1 class="capa-tit">Computador<br>de 8 Bits</h1>
    <p class="capa-tit2">em Lógica TTL</p>
    <p class="capa-sub">Teoria, cálculos, construção e operação —<br>placa a placa, sinal a sinal</p>
  </div>
  <div class="capa-bus">{leds}<span class="bus-val">0010 1010 = 42</span></div>
  <img class="capa-img" src="{img}">
  <div class="capa-pe">
    <p class="capa-autor">Marcos Silva dos Santos</p>
    <p class="capa-ed">Projeto v3.0 · 1ª edição · 2026</p>
  </div>
</section>
<section class="rosto">
  <p class="rosto-autor">Marcos Silva dos Santos</p>
  <h1 class="rosto-tit">Computador de 8 Bits em Lógica TTL</h1>
  <p class="rosto-sub">Teoria, cálculos, construção e operação<br>de um computador feito só com circuitos 74LS,<br>
  EEPROMs e temporizadores 555 — sem microcontrolador</p>
  <img class="rosto-logo" src="{os.path.join(RAIZ, 'docs', 'imagens', 'logo.png')}">
  <p class="rosto-ed">Projeto v3.0 · 1ª edição · 2026</p>
</section>
<section class="ficha">
  <p><b>Computador de 8 Bits em Lógica TTL</b> — Teoria, cálculos, construção e operação.<br>
  Marcos Silva dos Santos (MarcosObel). 1ª edição, 2026.</p>
  <p>Projeto, esquemas, placas, firmware e texto publicados sob a licença <b>GNU GPL-3.0</b>. Você pode copiar,
  estudar, modificar e redistribuir, desde que mantenha a mesma licença e o crédito ao autor.</p>
  <p>Arquivos do projeto (KiCad, Gerbers, binários das EEPROMs, montador, emulador e o código-fonte deste livro):<br>
  <b>github.com/aragonxpd154/8-bits-computer</b></p>
  <p>Todas as figuras de cálculo foram geradas a partir das fórmulas apresentadas no texto, e todas as simulações
  foram feitas pelo emulador do projeto usando os mesmos arquivos binários gravados nas EEPROMs reais. Os valores de
  folha de dados citados são os típicos/garantidos dos fabricantes (Texas Instruments, Microchip/Atmel, ON Semi) para
  a família 74LS a 25 °C e 5 V; peças de outros fabricantes podem variar um pouco.</p>
  <p class="ficha-pe">Gerado automaticamente por <code>tools/livro/build.py</code>.</p>
</section>'''


def main():
    os.makedirs(BUILD, exist_ok=True)
    if not os.path.exists(os.path.join(IMG, 'consumo.json')):
        subprocess.run([sys.executable, os.path.join(AQUI, 'figs.py')], check=True)
    lv = Livro()
    arqs = sorted(glob.glob(os.path.join(AQUI, 'capitulos', '*.md')))
    n, ap = 0, False
    for f in arqs:                      # numeracao dos capitulos para as referencias [[cap chave]]
        src = open(f, encoding='utf-8').read()
        if src.startswith('%parte') or src.startswith('%frente'):
            continue
        if src.startswith('%apendices'):
            ap, n = True, 0
        n += 1
        m = re.search(r'^# .*\{#([\w-]+)', src, re.M)
        if m:
            REFS[m.group(1)] = f'Apêndice {chr(64 + n)}' if ap else f'Capítulo {n}'
    partes = [lv.capitulo(f) for f in arqs]
    doc = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Computador de 8 Bits em Lógica TTL</title>
<meta name="author" content="Marcos Silva dos Santos"><link rel="stylesheet" href="{os.path.join(AQUI, 'estilo.css')}">
</head><body>{capa()}{partes[0]}{lv.sumario()}{''.join(partes[1:])}</body></html>'''
    open(os.path.join(BUILD, 'livro.html'), 'w', encoding='utf-8').write(doc)
    import weasyprint
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    d = weasyprint.HTML(string=doc, base_url=RAIZ).render()
    d.write_pdf(SAIDA)
    print(f'{SAIDA}  ({len(d.pages)} paginas, {os.path.getsize(SAIDA) / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
