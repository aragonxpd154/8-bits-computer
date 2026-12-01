# Clock: astável, monoestável e HLT {#clock}

<p class="resumo">Neste capítulo: o NE556 em modo astável (o clock automático) e monoestável (o passo manual sem
repique), as fórmulas de tempo e frequência com os valores reais, por que R1 é de 1 kΩ, a lógica de seleção
AUTO/MANUAL e de parada (HLT) feita com portas NAND, e a carga do sinal CLK.</p>

## Função

A placa de Clock gera dois sinais complementares, **CLK** e **/CLK**, que comandam o computador inteiro. Há dois
modos, escolhidos pela chave SW2:

- **AUTO**: o clock oscila sozinho, com a frequência ajustada pelo potenciômetro RV1, de ≈0,72 Hz a ≈141 Hz;
- **MANUAL**: cada toque no botão PASSO (SW1) gera exatamente um pulso.

Em qualquer modo, o sinal **HLT** vindo do microcódigo congela o clock em 0, e o computador para.

[[fig docs/imagens/placas-funcionamento/clock-astavel-monoestavel.png | Diagrama de funcionamento do Clock. As duas metades do NE556 geram os dois modos; portas NAND escolhem entre eles e bloqueiam o clock quando HLT = 1. | 92%]]

O NE556 é simplesmente dois temporizadores 555 no mesmo encapsulamento de 14 pinos. A metade A (pinos 1–6) é o
astável; a metade B (pinos 8–13) é o monoestável.

## Como o 555 funciona por dentro

Cada metade do 556 contém um divisor resistivo de três resistores iguais, que cria duas referências: ⅔ V<sub>CC</sub>
(3,33 V) e ⅓ V<sub>CC</sub> (1,67 V). Dois comparadores observam o pino THR (*threshold*) contra ⅔ V<sub>CC</sub> e o
pino TRIG (*trigger*) contra ⅓ V<sub>CC</sub>, e comandam um flip-flop:

- quando **TRIG cai abaixo de ⅓ V<sub>CC</sub>**, o flip-flop é ligado: a saída vai a 1 e o transistor de descarga
  (pino DIS) é desligado;
- quando **THR passa de ⅔ V<sub>CC</sub>**, o flip-flop é desligado: a saída vai a 0 e o transistor de descarga
  conduz, ligando o pino DIS ao GND.

O pino CV (*control voltage*) dá acesso à referência de ⅔ V<sub>CC</sub>; aqui ele recebe apenas um capacitor de
10 nF ao GND (C2 e C3) para filtrar ruído da alimentação, que de outra forma faria a frequência tremer.

## O modo astável (AUTO)

Na metade A, TRIG e THR estão ligados juntos ao capacitor C1. O resistor R1 vai do +5 V ao pino DIS, e do pino DIS
ao capacitor está a série R2 + RV1.

1. Com o transistor de descarga desligado, C1 carrega pelo caminho R1 + R2 + RV1. Quando atinge ⅔ V<sub>CC</sub>,
   o flip-flop vira.
2. O transistor de descarga liga e C1 descarrega só por R2 + RV1 (R1 fica entre o +5 V e o GND, pelo transistor).
   Quando a tensão cai a ⅓ V<sub>CC</sub>, o flip-flop vira de novo e o ciclo recomeça.

O capacitor oscila entre ⅓ e ⅔ de V<sub>CC</sub>. Como carga e descarga são exponenciais com a mesma razão entre
tensão inicial e final (fator 2), cada fase dura RC·ln 2 = 0,693·RC:

$$ t_H = 0,693·(R_1 + R_2 + RV_1)·C_1 \qquad t_L = 0,693·(R_2 + RV_1)·C_1 $$

$$ f = \frac{1}{t_H + t_L} = \frac{1,44}{(R_1 + 2·(R_2 + RV_1))·C_1} $$

[[fig 555-astavel | Tensão em C1 e saída do 555 astável com RV1 em 22 kΩ. O capacitor oscila entre ⅓ e ⅔ de 5 V; a saída fica em 1 enquanto ele carrega. | 92%]]

<div class="calc" markdown="1">
Cálculo — a faixa do clock automático (R1 = 1 kΩ, R2 = 10 Ω, RV1 = 0…100 kΩ, C1 = 10 µF)

| RV1 | t<sub>H</sub> | t<sub>L</sub> | Frequência | Ciclo de trabalho (t<sub>H</sub>/T) |
|---|---|---|---|---|
| 0 (máx.) | 7,0 ms | 69 µs | **141 Hz** | 99,0 % |
| 22 kΩ | 160 ms | 153 ms | 3,20 Hz | 51,1 % |
| 47 kΩ | 333 ms | 326 ms | 1,52 Hz | 50,5 % |
| 100 kΩ (mín.) | 700 ms | 693 ms | **0,72 Hz** | 50,2 % |

Com RV1 no mínimo: f = 1,44 / ((1000 + 2 × 10) × 10 µF) = 1,44 / 0,0102 ≈ 141 Hz. Com RV1 no máximo:
f = 1,44 / ((1000 + 2 × 100 010) × 10 µF) = 1,44 / 2,0102 ≈ 0,716 Hz.
</div>

[[fig 555-frequencia | Frequência em função da posição de RV1. A curva é hiperbólica: quase toda a faixa de 1 Hz a 10 Hz fica no começo do curso do potenciômetro. Um potenciômetro logarítmico (curva A) espalharia melhor o ajuste. | 84%]]

### Por que R1 = 1 kΩ (e não 150 Ω)

Durante a fase baixa, o transistor de descarga liga o pino DIS ao GND, e R1 fica ligado diretamente entre o +5 V e
o GND através dele. Essa corrente não serve para nada — só aquece o 556:

$$ I_{DIS} = \frac{V_{CC}}{R_1} \qquad R_1 = 150\ Ω \Rightarrow 33\ mA \qquad R_1 = 1\ kΩ \Rightarrow 5\ mA $$

Com 150 Ω, a fase baixa dura quase metade do tempo nas frequências baixas: são ≈17 mA médios desperdiçados e um
transistor de descarga trabalhando perto do limite. Com 1 kΩ, a corrente cai a um sétimo. O preço é que R1 entra no
tempo t<sub>H</sub>; com 1 kΩ a frequência máxima ainda passa de 140 Hz, mais rápido do que o olho acompanha nos LEDs.

### O resistor R2 = 10 Ω

Sem R2, com o potenciômetro no zero, o capacitor seria descarregado diretamente pelo transistor de descarga, sem
nenhuma resistência — e t<sub>L</sub> tenderia a zero. R2 garante uma fase baixa mínima de 69 µs. Mesmo assim, com
RV1 no zero o pico de descarga do capacitor de 10 µF é alto (de 3,33 V através de 10 Ω mais a resistência do
transistor: algumas centenas de miliampères por microssegundos). Essa é a configuração da placa de clock original,
testada em bancada; quem quiser poupar o 556 nesse extremo pode usar **R2 = 100 Ω** (f<sub>máx</sub> ≈ 120 Hz) ou
**220 Ω** (≈100 Hz), sem nenhuma outra mudança.

### C1: tântalo, 10 µF

O capacitor de temporização define a frequência diretamente, e capacitores eletrolíticos comuns têm tolerância de
±20 % e fuga que muda com a temperatura. O tântalo é mais estável e menor. Lembre que, no tântalo, a **marca indica o
terminal positivo** (o oposto do eletrolítico de alumínio).

## O modo monoestável (MANUAL)

Na metade B, o capacitor C4 (330 nF) carrega por R5 (330 kΩ), e THR e DIS estão ligados a ele. O pino TRIG é mantido
em 1 por R4 (10 kΩ) e vai ao GND quando o botão PASSO é pressionado.

1. Em repouso, a saída está em 0 e o transistor de descarga mantém C4 descarregado.
2. O botão leva TRIG abaixo de ⅓ V<sub>CC</sub>: a saída vai a 1 e a descarga é liberada.
3. C4 carrega por R5 de 0 a ⅔ V<sub>CC</sub>. Ao atingir, a saída volta a 0 e C4 é descarregado.

$$ T = R_5·C_4·\ln 3 ≈ 1,1·R_5·C_4 = 1,1 × 330\ kΩ × 330\ nF ≈ 120\ ms $$

O fator ln 3 vem de a carga começar em 0 e terminar em ⅔ do valor final.

[[fig 555-monoestavel | O botão PASSO com repique. Os vários contatos falsos acontecem nos primeiros milissegundos; o 555 dispara no primeiro e ignora os outros, entregando um único pulso de 120 ms. | 90%]]

### Por que o monoestável elimina o repique

Um botão mecânico não fecha de forma limpa: as lâminas batem e se separam várias vezes nos primeiros milissegundos
(*bounce*). Ligado direto a um contador, um único toque viraria três ou quatro pulsos de clock — e o computador
"pularia" passos. O monoestável resolve isso porque, uma vez disparado, **ignora novos disparos até o fim do pulso**.
Como o repique dura tipicamente de 1 a 10 ms e o pulso dura 120 ms, todos os contatos falsos caem dentro do pulso.

<div class="pratica" markdown="1">
Na prática — toques rápidos

Se o botão ficar pressionado por mais de 120 ms, o pulso se estende enquanto ele estiver pressionado (a entrada TRIG
abaixo de ⅓ V<sub>CC</sub> mantém a saída em 1). Continua sendo um único pulso, mas o repique ao **soltar** um botão
mantido pode, ocasionalmente, gerar um pulso extra. Dê toques curtos e firmes.
</div>

## Seleção AUTO/MANUAL e parada (HLT)

A chave SW2 liga o sinal MODE_SW ao +5 V (AUTO) ou ao GND (MANUAL). Dois inversores do 74LS04 em série (U3, pinos
13→12 e 11→10) regeneram o nível e produzem **MODE**; um terceiro (3→4) gera **/MODE**. A saída do astável também
é invertida (1→2, gerando /ASTABLE) e HLT é invertido (5→6, gerando /HLT).

Quatro portas NAND do 74LS00 (U2) formam um **multiplexador de 2 para 1** seguido de um **bloqueio**:

| Porta | Entradas | Saída | Expressão |
|---|---|---|---|
| U2 (1,2 → 3) | /ASTABLE, MODE | N1 | N1 = NOT(/ASTABLE · MODE) |
| U2 (4,5 → 6) | /MODE, MONO | N2 | N2 = NOT(/MODE · MONO) |
| U2 (12,13 → 11) | N1, N2 | CLKSEL | CLKSEL = NOT(N1 · N2) |
| U2 (9,10 → 8) | /HLT, CLKSEL | /CLK | /CLK = NOT(/HLT · CLKSEL) |
| U3 (9 → 8) | /CLK | CLK | CLK = NOT /CLK |

[[fig clock-portas | A lógica de seleção e parada do Clock, porta por porta, com os números dos pinos do 74LS00 (U2) e do 74LS04 (U3). | 96%]]

Pelo teorema de De Morgan ([[cap booleana]]), NOT(N1·N2) = NOT N1 + NOT N2: duas camadas de NAND formam uma soma de
produtos, e a cascata fica:

$$ CLKSEL = (\overline{ASTABLE}·MODE) + (MONO·\overline{MODE}) $$

$$ CLK = \overline{HLT}·CLKSEL $$

<div class="calc" markdown="1">
Cálculo — tabela-verdade do clock

| MODE | HLT | CLK | /CLK |
|---|---|---|---|
| 1 (AUTO) | 0 | NOT ASTABLE | ASTABLE |
| 0 (MANUAL) | 0 | MONO | NOT MONO |
| qualquer | 1 | **0** | **1** |

Duas consequências:

1. **No modo AUTO o CLK é a saída do astável invertida.** O CLK fica em 1 durante t<sub>L</sub> e em 0 durante
   t<sub>H</sub>. Na velocidade máxima, isso dá 69 µs em 1 e 7 ms em 0 — a borda de descida (que avança o contador de
   passos) vem 69 µs depois da de subida, e os sinais de controle têm 7 ms para assentar antes da próxima subida.
2. **HLT força CLK = 0.** Como o passo de HLT começa numa borda de descida (o CLK já está em 0), o clock simplesmente
   não volta a subir: não há pulso cortado ao meio. O computador congela com todos os LEDs mostrando o estado final.
</div>

No modo MANUAL, em repouso, CLK = 0. Um toque no botão gera a **subida** (os registradores copiam o barramento:
o passo mostrado nos LEDs é executado) e, 120 ms depois, a **descida** (o contador de passos avança para o próximo).
Ou seja: os LEDs mostram o passo que **vai ser** executado no próximo toque.

<div class="atencao" markdown="1">
Atenção — trocar de modo com o computador rodando

A chave AUTO/MANUAL é mecânica e também tem repique. Trocar de modo no meio de um programa pode gerar pulsos curtos
espúrios no CLK. Troque de modo com o computador parado e, se estiver no meio de um programa, aperte RESET depois.
</div>

## A carga do CLK

O CLK sai do 74LS04 (U3, pino 8) e vai a 14 entradas: o PC (1), a RAM (5: o MAR e quatro entradas do circuito do
pulso de escrita), o IR (2), o A (2), o B (2) e o OUT (2). Mais o LED do clock.

$$ I_{OL} = 14 × 0,4\ mA = 5,6\ mA \ \ \lt\ \ 8\ mA \qquad I_{OH} = 14 × 20\ µA = 0,28\ mA $$

Em nível 0 o 74LS04 trabalha a 70 % da capacidade — dentro da especificação, mas sem muita folga para acrescentar
placas que usem o CLK diretamente. Uma placa futura (de *flags*, por exemplo) deve receber o CLK pelo conector
EXPANSAO e, se tiver mais de duas cargas, regenerá-lo com uma porta própria.

<div class="nota" markdown="1">
Nota — o LED do clock

O LED1 está ligado entre o CLK e o GND, com 470 Ω. A lista de materiais o especifica como azul, que tem
V<sub>F</sub> ≈ 3 V: numa saída 74LS (≈3,4 V), a corrente fica abaixo de 1 mA e o brilho é fraco. Além disso, no
modo AUTO em alta velocidade o CLK passa 99 % do tempo em 0, e o LED parece apagado. **Monte um LED verde ou
vermelho** (≈2,5 mA, brilho normal); em velocidade alta, use o LED como indicador de "clock ativo", não como
contador de pulsos.
</div>

## Conectores e componentes

{{conectores:CLOCK}}

{{bom:CLOCK}}
