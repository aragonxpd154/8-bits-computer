# Registradores A, B, IR e OUT {#registradores}

<p class="resumo">Neste capítulo: o 74LS173, flip-flop de 4 bits com carga habilitada e *clear*, a topologia comum
às quatro placas de registrador, as diferenças entre elas (saída para a ULA, nibble de opcode, saída para o display)
e as cargas que cada bit aciona.</p>

## Uma topologia, quatro placas

As placas dos registradores A, B, IR e OUT foram desenhadas a partir de uma única função no gerador do projeto. Todas
têm:

- **dois 74LS173** — U1 guarda os bits 7…4 e U2 os bits 3…0;
- **oito LEDs** (verdes, 470 Ω) mostrando o conteúdo;
- conectores de alimentação, de controle (CLK, sinal de carga, RST, sinal de saída) e de barramento (BUS_L, BUS_H).

Três delas têm também um **74LS245** para escrever no barramento. As diferenças estão no que cada uma faz com as
saídas:

| Placa | Carga | Escreve no barramento | Saída direta |
|---|---|---|---|
| Registrador A | `/ACI` | 8 bits, com `/ACO` | A7…A0 → ULA (2 cabos) |
| Registrador B | `/BRI` | nunca (`/BRO` fixo em 1) | B7…B0 → ULA (2 cabos) |
| Registrador de Instrução | `/IRI` | só o nibble baixo, com `/IRO` | I7…I4 (opcode) → Decodificador |
| Registrador de Saída | `/ORI` | não tem 74LS245 | O7…O0 → Display (2 cabos) |

[[fig docs/imagens/placas-funcionamento/acc-registrador-a.png | Registrador A: dois 74LS173 guardam o valor, o 74LS245 o coloca no barramento quando /ACO = 0, e as saídas seguem permanentemente para a ULA. | 90%]]

## O 74LS173

O 74LS173 é um registrador de 4 bits tipo D, com:

| Pino | Nome | Ligação no computador | Função |
|---|---|---|---|
| 7 | CLK | CLK | copia na borda de subida |
| 9, 10 | /G1, /G2 | sinal de carga (`/ACI`, `/BRI`…) | carga habilitada só com os dois em 0 |
| 15 | CLR | RST | zera as saídas (ativo em 1, assíncrono) |
| 1, 2 | M, N | GND | habilitação das saídas três estados (sempre ligadas) |
| 14…11 | D1…D4 | barramento | entradas de dados |
| 3…6 | Q1…Q4 | LEDs, 74LS245, saídas diretas | saídas |

Internamente, cada bit é um flip-flop D com um multiplexador na entrada: se a carga não está habilitada, o flip-flop
recebe a sua própria saída de volta e "recopia" o mesmo valor a cada borda. Por isso o registrador **mantém** o valor
indefinidamente, mesmo com o clock correndo, e só muda quando /G1 = /G2 = 0 na borda.

<div class="calc" markdown="1">
Cálculo — as cargas de uma saída do registrador A

Cada bit A<sub>i</sub> aciona: o 74LS245 de saída (1 entrada), o LED (≈2,5 mA em nível 1) e, pelo cabo, na ULA: o
somador 74LS283, o 74LS08 (AND), o 74LS32 (OR) e o 74LS86 do XOR/NOT — 4 entradas.

Nível 0: 5 × 0,4 = 2,0 mA. O 74LS173 garante 24 mA.

Nível 1: 5 × 20 µA + 2,5 mA ≈ 2,6 mA. O 74LS173 garante **2,6 mA** com V<sub>OH</sub> ≥ 2,4 V.

O nível 1 está exatamente no limite garantido — e a tensão real, pela reta de carga do LED, fica em ≈3,2 V. Se
for preciso acrescentar cargas ao registrador A (por exemplo, a placa de *flags* lendo A para calcular ZF), use LEDs
com resistor maior (1 kΩ) nessa placa ou leia o resultado pelo barramento.
</div>

## Registrador A (acumulador)

O A é o centro das operações: é o primeiro operando da ULA, recebe o resultado (`ALU ACI`) e é a fonte de `STA` e
`OUT` (`ACO`). As suas saídas vão para a ULA por dois cabos diretos (ACC_L e ACC_H), sem passar pelo backplane — a
ULA precisa ver o A **o tempo todo**, não só quando ele escreve no barramento.

{{conectores:ACC}}

## Registrador B

O B é o segundo operando da ULA. Ele só é carregado pelas instruções aritméticas e lógicas, sempre no passo T3
(`RMO BRI`). Como a ULA calcula continuamente a partir de A e B, o resultado está pronto no passo T4, quando é
copiado para o A.

A placa do B é idêntica à do A, inclusive com o 74LS245; o backplane mantém `/BRO` em 1 e o transceptor fica
desligado. Dois cabos (B_L e B_H) levam B7…B0 até a ULA.

{{conectores:B}}

## Registrador de Instrução (IR)

O IR recebe a instrução inteira em T1 (`RMO IRI`) e a divide em duas metades:

- o **nibble alto** (I7…I4) é o opcode e vai direto ao Decodificador de Controle pelo conector OPCODE. Na v3.0, o
  conector tem **OP3 no pino 1**, na mesma ordem do conector do Decodificador, para que o cabo seja reto;
- o **nibble baixo** (I3…I0) é o operando e volta ao barramento pelo 74LS245 quando `/IRO` = 0. As entradas
  A1…A4 do 245 estão no GND, então o barramento recebe **0000 + operando**.

É assim que o operando de uma instrução vira endereço (`IRO MAI` em LDA, ADD, STA…), valor (`IRO ACI` em LDI) ou
destino de salto (`IRO JMP` em JMP).

[[fig docs/imagens/placas-funcionamento/ir-registrador-instrucao.png | Registrador de Instrução: o opcode segue para o Decodificador, o operando volta ao barramento. | 88%]]

{{conectores:IR}}

## Registrador de Saída (OUT)

O OUT guarda o número mostrado no display. Ele é carregado por `ACO ORI` (instrução OUT) e mantém o valor até a
próxima instrução OUT — enquanto o programa continua calculando, o display mostra o último resultado. As saídas
O7…O0 vão para a placa do Display por dois cabos (DISPLAY_L e DISPLAY_H). Como ele nunca escreve no barramento, a
placa não tem 74LS245.

{{conectores:OUT}}

## Componentes (registrador A; B e IR são iguais, OUT sem o U3)

{{bom:ACC}}
