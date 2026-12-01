# Memória RAM e MAR {#ram}

<p class="resumo">Neste capítulo: a RAM 74S189 de saídas invertidas, o registrador de endereço (MAR), os
multiplexadores 74LS157 que alternam entre o computador (RUN) e as chaves (PROG), a chave PROG/RUN sem repique feita
com um 555 usado como flip-flop, e o circuito diferenciador que transforma a subida do clock num pulso de escrita de
≈0,9 µs — com o cálculo completo.</p>

## Função

A placa de RAM é a mais complexa do computador: 12 circuitos integrados. Ela guarda os 16 bytes do programa e dos
dados e tem dois modos de operação, escolhidos pela chave PROG/RUN:

- **RUN** (LED verde): o endereço vem do MAR, os dados de escrita vêm do barramento, e a escrita é comandada pelo
  sinal RMI sincronizado com o clock;
- **PROG** (LED vermelho): o endereço vem das 4 chaves END, os dados vêm das 8 chaves DADO, e a escrita é feita pelo
  botão GRAVAR.

[[fig docs/imagens/placas-funcionamento/ram-mar-memoria.png | Diagrama de funcionamento da RAM. Três multiplexadores 74LS157 escolhem entre o computador e as chaves; o quarto escolhe de onde vem o pulso de escrita. | 96%]]

## O MAR

O registrador de endereço de memória (MAR, *memory address register*) é um único 74LS173 (U6) de 4 bits. Ele copia
D3…D0 do barramento na borda de subida do CLK quando `/MAI` = 0, e é zerado por RST. As suas saídas M3…M0 vão para
os multiplexadores de endereço.

O 74LS173 tem duas entradas de habilitação de carga (/G1 e /G2, pinos 9 e 10), ambas ativas em 0. Elas estão
ligadas juntas ao sinal /MAI. As saídas do 173 também são três estados (pinos 1 e 2, /M e /N), mas aqui estão sempre
habilitadas (pinos 1 e 2 no GND).

## A RAM 74S189

O 74S189 é uma memória estática bipolar de **16 palavras × 4 bits**, da série Schottky (S), rápida (tempo de acesso
≈35 ns) e com consumo alto (≈75 mA). Duas delas, lado a lado, formam 16 × 8 bits: U1 guarda os bits 7…4 e U2 os bits
3…0, ambas com o mesmo endereço.

Duas particularidades:

1. **As saídas são invertidas.** O 74S189 devolve o complemento do que foi gravado. Por isso cada saída passa por um
   inversor 74LS04 (U3 e U4) antes de chegar ao 74LS245 que a coloca no barramento e aos LEDs verdes. Os dados são
   gravados sem inversão; só a leitura é invertida — e desinvertida.
2. **A escrita é por nível.** Enquanto /WE (pino 3) está em 0, a posição endereçada recebe os dados das entradas; o
   que importa é que endereço e dados estejam estáveis durante todo o pulso (o 74S189 exige pulso de escrita de pelo
   menos 25–35 ns, conforme o fabricante).

## Os multiplexadores PROG/RUN

O 74LS157 tem quatro chaves de 2 posições comandadas por uma entrada S (pino 1): com S = 0 a saída Y recebe a entrada
A; com S = 1, a entrada B. Os quatro 157 da placa têm S ligado ao sinal **RUN**:

| CI | Entradas A (PROG, RUN = 0) | Entradas B (RUN = 1) | Saídas → |
|---|---|---|---|
| U7 | chaves END (SWA3…SWA0) | MAR (M3…M0) | endereço da RAM (RA3…RA0) e LEDs amarelos |
| U8 | chaves DADO (SWD7…SWD4) | barramento (D7…D4) | dados de escrita de U1 |
| U9 | chaves DADO (SWD3…SWD0) | barramento (D3…D0) | dados de escrita de U2 |
| U10 | botão GRAVAR (/WE_MAN) | pulso sincronizado (/WE_RUN) | /WE das duas RAMs |

As outras três chaves do U10 não são usadas e têm as entradas aterradas.

Repare que, em PROG, os **LEDs amarelos mostram as chaves END** e os **LEDs verdes mostram o conteúdo da RAM** naquele
endereço. Isso dá um modo de leitura gratuito: em PROG, sem apertar GRAVAR, girar as chaves END percorre a memória e
os LEDs verdes mostram cada byte.

### As chaves e os pull-downs

Cada chave DIP liga a sua linha ao +5 V; com a chave aberta, um resistor de 1 kΩ da rede RN1 (dados) ou RN2
(endereço) leva a linha ao GND. O [[cap ttl]] mostrou por que 1 kΩ: com um pull-down maior, a corrente de entrada do
74LS157 levantaria a linha acima de 0,8 V. Resultado prático: **chave LIGADA = 1**, chave 1 = bit 0.

## A chave PROG/RUN: um 555 como flip-flop

A chave PROG/RUN é deslizante e tem repique. Se ela comandasse os multiplexadores diretamente, cada mudança de
posição geraria vários pulsos em RUN — e um pulso em /WE no momento errado gravaria lixo na memória. A solução é usar
um **555 (U12) como flip-flop RS**:

- o terminal comum da chave vai ao GND; as duas posições levam ao GND, respectivamente, o nó /SW_RUN (ligado ao TRIG
  do 555, pino 2) ou o nó /SW_PROG (ligado ao RESET do 555, pino 4). Cada nó tem um pull-up de 1 kΩ;
- TRIG em 0 **liga** a saída (RUN = 1); RESET em 0 **desliga** a saída (RUN = 0);
- o pino THR (6) está no GND, de modo que o comparador de limiar nunca desliga a saída por conta própria.

Quando a lâmina da chave repica, ela abre e fecha o **mesmo** contato várias vezes, mas nunca toca o outro. O 555
recebe vários "liga" seguidos (ou vários "desliga"), e a saída muda **uma única vez**. É o circuito clássico de
eliminação de repique para chaves de duas posições (*SPDT debounce*).

<div class="nota" markdown="1">
Nota — uma correção da v3.0

No projeto anterior, o pino THR desse 555 estava desligado. Uma entrada de comparador flutuando pode ser levada acima
de ⅔ V<sub>CC</sub> por ruído e desligar a saída sozinha — a chave mudaria de RUN para PROG sem ninguém tocar nela.
Na v3.0, THR vai ao GND e o pino CV recebe 10 nF (C14).
</div>

Os LEDs de modo estão ligados do +5 V, por 470 Ω, até os nós /SW_PROG (vermelho) e /SW_RUN (verde): acende o LED
da posição em que a chave está, com ≈6 mA.

## O pulso de escrita sincronizado

No modo RUN, a escrita só pode acontecer num instante preciso: na borda de subida do clock, durante o passo em que
RMI está ativo (T3 da instrução STA). Mas o 74S189 escreve **enquanto** /WE está em 0, e o CLK fica em 1 por até
700 ms em velocidade baixa. Se /WE simplesmente seguisse "CLK E RMI", a escrita duraria todo esse tempo — inclusive
depois da borda de descida, quando o contador de passos avança, o microcódigo muda e o endereço ou o dado podem
mudar. Seria uma escrita com dado errado.

A solução é um **diferenciador RC**, que transforma a borda de subida num pulso curto:

1. Duas portas NAND de U11 em série atrasam o CLK um pouco e regeneram o nível: CLK → NAND (9,10 → 8) → NAND
   (12,13 → 11) = **CLKD**.
2. CLKD alimenta C13 (1 nF), cujo outro lado (**WPULSE**) vai ao GND por R18 (1 kΩ). Quando CLKD sobe de ≈0,2 V para
   ≈3,4 V, WPULSE sobe junto (o capacitor não muda de tensão instantaneamente) e depois decai exponencialmente para 0.
3. A primeira porta NAND (1,2 → 3) combina WPULSE com RMI: **/WE_RUN = NOT(WPULSE · RMI)**. /WE_RUN fica em 0
   enquanto WPULSE estiver acima do limiar da porta (≈1,4 V) **e** RMI = 1.

[[fig escrita-portas | O caminho do pulso de escrita: duas NANDs atrasam e regeneram o CLK, o diferenciador C13/R18 gera WPULSE, e a terceira NAND só o deixa passar quando RMI = 1. | 96%]]

[[fig pulso-escrita | A borda de subida do CLK, derivada por C13 e R18, vira um pulso que fica acima do limiar da porta por ≈0,89 µs. É esse o tempo em que /WE fica em 0. | 88%]]

<div class="calc" markdown="1">
Cálculo — a largura do pulso de escrita

Degrau de CLKD: ΔV ≈ 3,4 V (típico de uma saída 74LS). Constante de tempo:

$$ τ = R_{18}·C_{13} = 1\ kΩ × 1\ nF = 1\ µs $$

WPULSE decai como ΔV·e<sup>−t/τ</sup>. O pulso dura até cruzar o limiar de 1,4 V:

$$ t_W = τ·\ln\frac{ΔV}{V_{limiar}} = 1\ µs × \ln\frac{3,4}{1,4} ≈ 0,89\ µs $$

Requisito do 74S189: pulso de escrita ≥ 35 ns (pior caso). **Folga: 25 vezes.** E o pulso termina 0,89 µs depois da
subida do clock, muito antes da borda de descida (≥ 69 µs depois), que é quando o endereço e o dado poderiam mudar.

Na borda de descida do CLK o capacitor gera um pulso **negativo** em WPULSE. A entrada da porta tem um diodo de
proteção ao GND, que limita esse pulso a ≈−0,6 V; como ele está abaixo do limiar, /WE_RUN não é afetado.
</div>

<div class="calc" markdown="1">
Cálculo — o resistor de 1 kΩ e a corrente da entrada

Em repouso, WPULSE deve ser lido como 0. A entrada da porta NAND empurra até 0,4 mA para fora, que passam por R18:

$$ V_{WPULSE} = 0,4\ mA × 1\ kΩ = 0,4\ V \ \lt\ V_{IL} = 0,8\ V $$

Com 10 kΩ, seriam 4 V: a porta veria 1 permanentemente e a RAM seria gravada a cada passo com RMI ativo, sem esperar
o clock. Esse é mais um caso da regra "pull-down de 74LS ≤ 2 kΩ".
</div>

O atraso das duas portas que geram CLKD (≈20 ns) não é crítico: em T3 de STA nenhum outro registrador copia
nada, de modo que o endereço (MAR) e o dado (registrador A, pelo barramento) ficam parados durante todo o pulso. Uma
terceira porta (4,5 → 6) gera /CLK localmente, disponível no conector J3 como ponto de teste.

## Modo PROG: o botão GRAVAR

Em PROG, /WE vem do botão GRAVAR (SW4), com pull-up de 10 kΩ. O botão não tem eliminação de repique — e não precisa:
enquanto ele repica, a RAM é gravada várias vezes **com o mesmo endereço e o mesmo dado**, porque ambos vêm das
chaves, que estão paradas. Gravar o mesmo valor três vezes é o mesmo que gravá-lo uma.

<div class="atencao" markdown="1">
Atenção

A RAM 74S189 é **volátil**: o programa se perde quando o computador é desligado. E não mude a chave PROG/RUN com o
computador rodando em AUTO: na transição, o endereço muda das chaves para o MAR (ou vice-versa) e um pulso de escrita
em curso gravaria o dado no endereço errado. Pare o clock (MANUAL) antes de mudar de modo.
</div>

{{conectores:RAM}}

{{bom:RAM}}
