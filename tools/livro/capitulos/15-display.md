# Saída: o display decimal {#display}

<p class="resumo">Neste capítulo: como uma EEPROM converte o byte do registrador de saída em quatro dígitos decimais
com ou sem sinal, a varredura (multiplexação) dos dígitos com 555, 74LS161 e 74LS139, os tempos e a frequência de
atualização, o "fantasma" entre dígitos, e as correntes nos segmentos — incluindo a limitação de brilho do
circuito atual e como melhorá-la.</p>

## O problema

O registrador OUT entrega 8 bits. Mostrá-los em LEDs binários é fácil (a própria placa OUT já faz isso); mostrá-los
em **decimal** exige separar centenas, dezenas e unidades, decidir o sinal e acender os segmentos certos em cada um
dos 4 dígitos. Com portas lógicas, isso seria uma placa inteira de divisores por 10. Com uma EEPROM, é uma tabela.

[[fig docs/imagens/placas-funcionamento/display-decimal.png | O Display Decimal: um 555 gera a varredura, um 74LS161 conta os dígitos, a EEPROM traduz (valor, dígito, modo) em segmentos e o 74LS139 acende um dígito por vez. | 94%]]

## A tabela na EEPROM

A AT28C16 do display (U1) é endereçada assim:

| Bits de endereço | Origem | Significado |
|---|---|---|
| A7…A0 | O7…O0 (registrador OUT) | o valor a mostrar |
| A9 A8 | DG1 DG0 (contador de dígitos) | qual dígito: 0 = unidades (DIG4, à direita) … 3 = DIG1 (à esquerda) |
| A10 | chave SEM SINAL / COM SINAL | 0 = 0…255 · 1 = −128…127 |

E cada byte gravado é o desenho de um dígito: IO6 = a, IO5 = b, IO4 = c, IO3 = d, IO2 = e, IO1 = f, IO0 = g,
IO7 = ponto decimal. O gerador (`firmware/display/display.py`) percorre os 2048 endereços: para cada valor e modo,
calcula o número (subtraindo 256 dos valores acima de 127 no modo com sinal), separa os algarismos e grava o desenho
de cada um na posição do dígito; zeros à esquerda ficam apagados, e o sinal de menos (só o segmento g) vai no dígito
da esquerda.

<div class="calc" markdown="1">
Cálculo — o valor 42 nos dois modos

{{display:42}}

O dígito das unidades (DIG4) recebe 6Dh = 110 1101b = segmentos a, b, d, e, g: o "2". O das dezenas recebe
33h = segmentos b, c, f, g: o "4". Os outros dois ficam apagados. Como 42 < 128, os dois modos são iguais.
</div>

<div class="calc" markdown="1">
Cálculo — o valor 252 (resultado de 5 − 9)

{{display:252}}

No modo sem sinal, o display mostra **252**; no modo com sinal, **−  4**, com o menos (01h, só o segmento g) no
dígito da esquerda.
</div>

Quem preferir ver sempre três algarismos ("042", "−004") pode gravar `DISPLAY-com-zeros.bin` no lugar de
`DISPLAY.bin`. O hardware é o mesmo.

## A varredura

Os quatro dígitos do display compartilham os mesmos 8 fios de segmento; cada dígito tem o seu próprio cátodo comum.
Se apenas um cátodo estiver em 0 por vez, apenas aquele dígito acende — com o desenho que estiver nos segmentos
naquele instante. Trocando de dígito rápido o bastante, e trocando o desenho junto, o olho vê os quatro acesos ao
mesmo tempo (persistência da visão).

1. O **555** (U2) em modo astável gera o clock da varredura, MUXCLK.
2. O **74LS161** (U3) conta as bordas de MUXCLK. As saídas Q<sub>A</sub> e Q<sub>B</sub> (DG0, DG1) contam 0, 1, 2, 3,
   0… e vão ao endereço da EEPROM e às entradas do decodificador.
3. O **74LS139** (U4, metade 2) decodifica DG1 DG0 e coloca em 0 o cátodo do dígito correspondente: 00 → /DIG4,
   01 → /DIG3, 10 → /DIG2, 11 → /DIG1.

<div class="calc" markdown="1">
Cálculo — frequência de varredura (R1 = 1 kΩ, R10 = 100 kΩ, C5 = 15 nF)

$$ f_{MUX} = \frac{1,44}{(R_1 + 2·R_{10})·C_5} = \frac{1,44}{(1\ kΩ + 200\ kΩ) × 15\ nF} ≈ 478\ Hz $$

Cada dígito fica aceso por um período de MUXCLK, e o ciclo completo tem 4 períodos:

$$ t_{dígito} = \frac{1}{478\ Hz} ≈ 2,09\ ms \qquad f_{atualização} = \frac{478}{4} ≈ 119\ Hz $$

Acima de cerca de 60–80 Hz o olho deixa de perceber a cintilação; 119 Hz está confortavelmente acima. Cada dígito
fica aceso 25 % do tempo (ciclo de trabalho ¼).
</div>

[[fig display-mux | Varredura dos quatro dígitos. A cada borda do 555 o contador avança e um novo cátodo vai a 0. | 92%]]

### O "fantasma" na troca de dígito

No instante em que o contador muda, o cátodo novo acende em ≈25 ns (74LS161 + 74LS139), mas a EEPROM leva até 150 ns
para entregar o desenho do novo dígito. Durante esse intervalo, o dígito novo mostra o desenho do anterior — o
"fantasma" (*ghosting*), defeito clássico de displays multiplexados.

$$ \frac{150\ ns}{2,09\ ms} ≈ 0,007\ % $$

Uma fração de 0,007 % do tempo de cada dígito é invisível. O fantasma só aparece se a varredura for muito mais
rápida; por isso, se você alterar R10 ou C5, mantenha f<sub>MUX</sub> abaixo de algumas dezenas de quilohertz.

## Correntes nos segmentos

Cada segmento é alimentado por uma saída da EEPROM através de um resistor de 100 Ω (R2…R9) e tem o cátodo no dígito
selecionado, que vai a 0 pela saída do 74LS139.

A EEPROM é um CI CMOS com saídas compatíveis com TTL: ela garante V<sub>OH</sub> ≥ 2,4 V fornecendo 0,4 mA, e na
prática fornece alguns miliampères com a tensão caindo. Com um LED vermelho (V<sub>F</sub> ≈ 1,8 V) e 100 Ω, cada
segmento conduz tipicamente de 2 a 5 mA enquanto o seu dígito está ativo.

<div class="calc" markdown="1">
Cálculo — o cátodo comum

O cátodo de um dígito recebe a soma das correntes de todos os segmentos acesos. Para o "8" com ponto, são 8
segmentos:

$$ I_{cátodo} ≈ 8 × 3\ mA = 24\ mA \ \ \gg\ \ I_{OL}(74LS139) = 8\ mA $$

A saída do 74LS139 não consegue absorver tudo isso com V<sub>OL</sub> baixo: a tensão do cátodo sobe (para perto de
1 V), o que reduz a corrente de todos os segmentos daquele dígito. O circuito se autolimita — nada queima — mas
**dígitos com muitos segmentos (8, 0, 6, 9) ficam um pouco mais fracos que o 1 ou o 7**, e o brilho médio, com
ciclo de trabalho de ¼, é modesto. Em ambientes muito claros, o display pode parecer apagado.
</div>

<div class="pratica" markdown="1">
Na prática — como deixar o display mais brilhante

1. **Use um display de alto brilho** (eficiência alta, em mcd/mA). É a solução mais simples e não muda a placa.
2. **Acione os cátodos com transistores.** Um 74LS04 inverte as saídas /DIG do 74LS139 e um ULN2003 (ou quatro NPN
   BC337 com 1 kΩ na base) absorve a corrente dos cátodos. Alternativa de um só CI: um **74LS145**, decodificador
   com saídas de coletor aberto para correntes de dezenas de miliampères, no lugar do 74LS139 (pinagem diferente —
   exige uma placa adaptadora ou uma revisão da placa).
3. Com os cátodos bem acionados, os resistores de segmento podem ir a 68 Ω, mantendo a corrente dentro do que a EEPROM
   aguenta; para correntes maiores, acrescente um buffer (74HCT541) entre a EEPROM e os resistores.

Nenhuma dessas mudanças afeta o resto do computador; a placa do display é independente.
</div>

<div class="atencao" markdown="1">
Atenção — cátodo comum

O display tem de ser de **cátodo comum** (o 74LS139 seleciona o dígito levando o cátodo a 0). Um display de ânodo
comum não acende nada. Confira o código da peça antes de soldar.
</div>

{{conectores:DISPLAY}}

{{bom:DISPLAY}}
