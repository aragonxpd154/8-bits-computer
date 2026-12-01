# Unidade lógica e aritmética {#ula}

<p class="resumo">Neste capítulo: o somador de 8 bits com dois 74LS283, a subtração por complemento de dois com portas
XOR, as operações AND, OR, XOR e o truque que faz NOT com a mesma porta XOR, a seleção da operação por quatro
multiplexadores 74LS153, o buffer que corrige a sobrecarga das EEPROMs, a saída de carry para a futura placa de
flags e o caminho mais lento do computador.</p>

## Visão geral

A ULA é a maior placa do computador: 18 circuitos integrados. Ela calcula **ao mesmo tempo, o tempo todo**, cinco
resultados a partir das saídas dos registradores A e B — soma (ou subtração), AND, OR e XOR (ou NOT) — e um conjunto
de multiplexadores escolhe qual deles vai para o barramento. A ULA não tem memória nem clock; ela é **lógica
combinacional pura**: as saídas dependem só das entradas naquele instante.

[[fig docs/imagens/placas-funcionamento/alu-unidade-logica-aritmetica.png | Diagrama de funcionamento da ULA: quatro caminhos de cálculo em paralelo e um seletor de 4 para 1 por bit. | 98%]]

| CI | Tipo | Função |
|---|---|---|
| U1, U2 | 74LS283 | somador de 8 bits (U2 = bits 3…0, U1 = bits 7…4) |
| U3, U4 | 74LS86 | B ⊕ SUB: inverte B na subtração |
| U5, U6 | 74LS08 | A AND B |
| U7, U8 | 74LS32 | A OR B |
| U9, U11 | 74LS32 | B OR NOT: força 1111 1111 no NOT |
| U10, U12 | 74LS86 | A XOR (B OR NOT) |
| U13…U16 | 74LS153 | seletores de 4 para 1 (2 bits cada) |
| U17 | 74LS245 | resultado → barramento (`/ALUO`) |
| U18 | 74LS04 | buffer de SUB e NOT |

## O somador

Cada 74LS283 soma dois números de 4 bits mais um carry de entrada (C0) e entrega 4 bits de soma (Σ1…Σ4) e um carry
de saída (C4). O carry de saída de U2 (bits 3…0) entra como C0 de U1 (bits 7…4), formando um somador de 8 bits. O
carry final, C4 de U1, é o sinal **CARRY**, que sai no pino 2 do conector CTRL2 — reservado para a futura placa de
*flags*.

Dentro de cada 283 o carry não "corre" de bit em bit: um circuito de carry antecipado calcula os quatro carries
internos diretamente a partir das entradas, em dois níveis de porta. Entre os dois CIs o carry se propaga em série,
o que soma o atraso de dois somadores no caminho mais lento.

## A subtração

O [[cap numeros]] mostrou que A − B = A + <span class="ov">B</span> + 1. A ULA implementa essa expressão com o sinal **SUB** (bufferizado como
SUB_B):

- cada bit de B passa por uma porta XOR com SUB_B antes de entrar no somador: BX<sub>i</sub> = B<sub>i</sub> ⊕ SUB_B.
  Com SUB = 0, BX = B; com SUB = 1, BX = <span class="ov">B</span>;
- SUB_B entra também como carry de entrada (C0) de U2, fornecendo o "+1".

$$ Σ = A + (B ⊕ SUB) + SUB $$

$$ SUB = 0:\quad Σ = A + B \qquad\qquad SUB = 1:\quad Σ = A + \overline{B} + 1 = A − B $$

<div class="calc" markdown="1">
Cálculo — 90 − 25 (programa t06-sub)

```
A  = 90 = 0101 1010
B  = 25 = 0001 1001  →  BX = B XOR 1111 1111 = 1110 0110
C0 = 1
A + BX + C0 = 0101 1010 + 1110 0110 + 1 = 1 0100 0001
                                          ↑ carry = 1 (sem empréstimo)
resultado (8 bits) = 0100 0001 = 65
```

Na subtração, **carry = 1 significa A ≥ B** (não houve empréstimo) e carry = 0 significa A < B. É o inverso do que
a intuição sugere, e é a convenção que a placa de *flags* precisará respeitar para que `JC` funcione como "salta se
não houve empréstimo".
</div>

## As operações lógicas

AND e OR são diretas: um 74LS08 e um 74LS32 para cada nibble, uma porta por bit, entradas A<sub>i</sub> e
B<sub>i</sub>.

O XOR e o NOT compartilham as mesmas portas. A entrada B das portas XOR (U10, U12) não vem diretamente do registrador
B, mas de uma porta OR com o sinal NOT bufferizado:

$$ BN_i = B_i + NOT \qquad X_i = A_i ⊕ BN_i $$

- com NOT = 0: BN = B e X = A ⊕ B (**XOR**);
- com NOT = 1: BN = 1111 1111 e X = A ⊕ 1 = <span class="ov">A</span> (**NOT A**), qualquer que seja B.

O NOT, portanto, não precisa de 8 inversores extras nem de uma quinta entrada nos multiplexadores: custa duas portas
OR por bit. É por isso que a instrução NOT não tem operando nem lê a RAM — ela só precisa do passo
`ALU AL1 AL0 NOT ACI`.

## A seleção: 74LS153

O 74LS153 contém dois multiplexadores de 4 para 1 que compartilham as entradas de seleção A (pino 14) e B (pino 2).
Cada um escolhe uma de quatro entradas C0…C3 conforme o número binário BA. Na ULA, cada 153 serve a 2 bits do
resultado, e os quatro recebem a mesma seleção: **A = AL0 e B = AL1**. As entradas de habilitação (1G, 2G) estão no
GND.

| AL1 | AL0 | Entrada escolhida | Resultado R | Instruções |
|---|---|---|---|---|
| 0 | 0 | C0 = Σ | A + B ou A − B (com SUB) | ADD, SUB |
| 0 | 1 | C1 = AND | A AND B | AND |
| 1 | 0 | C2 = OR | A OR B | OR |
| 1 | 1 | C3 = X | A XOR B, ou NOT A (com NOT) | XOR, NOT |

<div class="calc" markdown="1">
Cálculo — as seis operações com A = F0h (1111 0000) e B = 3Ch (0011 1100)

| Sinais | Operação | Binário | Hex | Decimal |
|---|---|---|---|---|
| — | A + B | 1 0010 1100 → 0010 1100 (carry 1) | 2Ch | 44 |
| SUB | A − B | 1011 0100 (carry 1) | B4h | 180 (−76 com sinal) |
| AL0 | A AND B | 0011 0000 | 30h | 48 |
| AL1 | A OR B | 1111 1100 | FCh | 252 |
| AL1 AL0 | A XOR B | 1100 1100 | CCh | 204 |
| AL1 AL0 NOT | NOT A | 0000 1111 | 0Fh | 15 |

Os quatro últimos valores são os que o programa `05-logica.asm` mostra no display.
</div>

## Um bit da ULA, porta por porta

Juntando as peças, cada bit da ULA é o circuito abaixo — repetido 8 vezes, com o carry encadeando os bits no somador.
O multiplexador de 4 para 1 está detalhado em portas no [[cap booleana]].

[[fig ula-bit | Um bit da ULA: XOR para a subtração, somador, AND, OR, o par OR + XOR que faz XOR ou NOT, o seletor 74LS153 e o 74LS245 de saída. | 98%]]

## O buffer U18: corrigindo a sobrecarga da EEPROM

SUB precisa chegar a 9 entradas (8 XOR + o C0 do somador) e NOT a 8 entradas (as portas OR). O [[cap ttl]] calculou
que a saída da EEPROM garante apenas 2,1 mA em nível 0, o suficiente para 5 entradas 74LS. Ligado diretamente, SUB
exigiria 3,6 mA.

A v3.0 resolve isso com dois inversores em série para cada sinal (74LS04, U18): SUB → /SUB → SUB_B e NOT → /NOT →
NOT_B. A EEPROM vê uma única carga (0,4 mA), e a saída do 74LS04 (8 mA) aciona as 9 entradas (3,6 mA) com folga.
Os dois inversores não usados de U18 têm a entrada no GND.

## O resultado no barramento e os LEDs

As saídas R7…R0 dos multiplexadores vão para o 74LS245 (U17), que as coloca no barramento quando `/ALUO` = 0, e para
oito LEDs com 470 Ω. Os LEDs da ULA mostram o **resultado calculado continuamente**, não só quando ele vai para o
barramento — é instrutivo observar que eles mudam assim que A ou B mudam, mesmo em passos que não têm nada a ver
com a ULA.

## Correções desta placa na v3.0

| Problema no projeto anterior | Efeito | Correção |
|---|---|---|
| AL0 e AL1 não chegavam a nenhum conector | a seleção ficava flutuando (lida como 11): a ULA só fazia XOR | AL0 e AL1 em CTRL1, pinos 3 e 4 |
| as saídas 2Y de U5 e U6 (AND dos bits 1 e 5) ligadas ao GND | curto-circuito permanente quando o AND dava 1 | AND1 e AND5 ligados aos 153 |
| SUB e NOT direto da EEPROM | 9 e 8 cargas para uma saída que aguenta 5 | buffer U18 |
| carry final não acessível | impossível implementar JC | CARRY em CTRL2, pino 2 |

## O caminho mais lento

O pior caso de atraso do computador passa pela ULA: depois da borda de subida que carrega um novo valor em A, esse
valor precisa atravessar a subtração e o somador de 8 bits, passar pelo seletor e pelo 74LS245 e chegar à entrada do
registrador A antes da próxima borda.

[[fig caminho-critico | Soma dos atrasos no caminho registrador A → XOR → somador (8 bits) → 74LS153 → 74LS245 → setup do 74LS173. Típico ≈111 ns, máximo ≈169 ns. | 92%]]

<div class="calc" markdown="1">
Cálculo — atraso do caminho de dados

| Etapa | Típico | Máximo |
|---|---|---|
| 74LS173: CLK → Q | 28 ns | 43 ns |
| 74LS86 (B ⊕ SUB) | 12 ns | 23 ns |
| 74LS283 (U2): entradas → C4 | 16 ns | 24 ns |
| 74LS283 (U1): C0 → Σ4 | 16 ns | 24 ns |
| 74LS153: dado → saída | 14 ns | 23 ns |
| 74LS245: A → B | 8 ns | 12 ns |
| 74LS173: setup | 17 ns | 20 ns |
| **Total** | **111 ns** | **169 ns** |

Esse caminho precisa caber em **um período inteiro** de clock (de uma borda de subida à seguinte). Em 169 ns, ele
permitiria até ≈5,9 MHz — mas o [[cap tempo]] mostra que outros caminhos, ligados ao controle e ao pulso de escrita da
RAM, limitam o clock bem antes disso.
</div>

{{conectores:ALU}}

{{bom:ALU}}
