# Números dentro da máquina {#numeros}

<p class="resumo">Neste capítulo: como 8 fios representam um número, a notação hexadecimal usada nas chaves e nas
EEPROMs, o complemento de dois que faz o circuito somador também subtrair, o que são carry e estouro, as operações
lógicas bit a bit e como um número vira desenho no display de 7 segmentos.</p>

## Bits, bytes e pesos

Cada fio do barramento só tem dois estados úteis: tensão baixa (perto de 0 V), que chamamos de **0**, e tensão alta
(perto de 5 V), que chamamos de **1**. Um fio carrega um **bit**. Oito fios lado a lado carregam um **byte**, e um
byte representa um número inteiro pela soma dos **pesos** dos bits que estão em 1. O bit *i* tem peso 2<sup>i</sup>:

$$ N = b_7·2^7 + b_6·2^6 + b_5·2^5 + b_4·2^4 + b_3·2^3 + b_2·2^2 + b_1·2^1 + b_0·2^0 $$

| Bit | b7 | b6 | b5 | b4 | b3 | b2 | b1 | b0 |
|---|---|---|---|---|---|---|---|---|
| Peso | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
| LED no painel | D7 (esquerda) | D6 | D5 | D4 | D3 | D2 | D1 | D0 (direita) |
| Exemplo: 42 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |

O número 42 tem os bits 5, 3 e 1 em 1: 32 + 8 + 2 = 42. O maior valor de 8 bits é 1111 1111b = 255, e o menor é 0,
o que dá 2<sup>8</sup> = 256 valores diferentes.

### Converter de decimal para binário

O método mais rápido de cabeça é **subtrair os pesos do maior para o menor**: se o peso cabe no que sobrou, o bit é 1
e o peso é subtraído; se não cabe, o bit é 0.

<div class="calc" markdown="1">
Cálculo — 200 em binário

200 ≥ 128 → b7 = 1, sobram 72 · 72 ≥ 64 → b6 = 1, sobram 8 · 8 < 32 → b5 = 0 · 8 < 16 → b4 = 0 ·
8 ≥ 8 → b3 = 1, sobra 0 · b2 = b1 = b0 = 0.

Resultado: **1100 1000b** = C8h. Nas chaves DIP de dados: 8 e 7 ligadas, 4 ligada, demais desligadas.
</div>

O outro método, útil em programa, é dividir sucessivamente por 2 e ler os restos de baixo para cima. Os dois dão o
mesmo resultado.

## Hexadecimal: binário em grupos de quatro

Escrever oito dígitos binários é cansativo e fácil de errar. Como 4 bits têm exatamente 16 combinações, cada grupo
de 4 bits (um *nibble*) é escrito com um único dígito **hexadecimal**: 0…9 e A…F.

| Hex | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Binário | 0000 | 0001 | 0010 | 0011 | 0100 | 0101 | 0110 | 0111 | 1000 | 1001 | 1010 | 1011 | 1100 | 1101 | 1110 | 1111 |
| Decimal | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |

O hexadecimal casa perfeitamente com este computador, porque **cada instrução tem um nibble de opcode e um nibble de
operando**. A instrução `ADD 15` é o byte 4Fh: o nibble alto 4 é o opcode de ADD e o nibble baixo F é o endereço 15.
Lendo o byte em hexadecimal, você lê a instrução diretamente. O mesmo vale para os endereços das EEPROMs do
microcódigo, que o [[cap decodificador]] decompõe campo a campo.

## Soma binária e o carry

Somar em binário segue a mesma regra da escola: soma-se coluna a coluna, da direita para a esquerda, e o que passa
de 1 "vai um" (*carry*) para a coluna seguinte. Em cada coluna há três entradas (os dois bits e o carry que veio da
direita) e duas saídas (o bit da soma e o carry para a esquerda):

| a | b | c<sub>in</sub> | soma | c<sub>out</sub> |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 |

$$ soma = a ⊕ b ⊕ c_{in} \qquad c_{out} = a·b + c_{in}·(a ⊕ b) $$

O circuito que implementa essa tabela é o **somador completo**. O 74LS283 da ULA tem quatro deles encadeados e um
circuito de *carry antecipado* (*look-ahead*) que calcula os carries internos em paralelo, sem esperar que eles se
propaguem de bit em bit. Dois 74LS283 em cascata formam o somador de 8 bits.

<div class="calc" markdown="1">
Cálculo — 28 + 14

```
   carry:   0011 1000
      28 =  0001 1100
    + 14 =  0000 1110
    -----------------
      42 =  0010 1010   (2Ah)
```

É exatamente o que o programa `01-soma.asm` faz e o que o [[cap ciclo]] acompanha ciclo a ciclo nos LEDs.
</div>

Se a soma passa de 255, o nono bit não cabe no registrador: o resultado fica **módulo 256** e o carry de saída do
bit 7 vai a 1. Por exemplo, 200 + 100 = 300 = 256 + 44: o registrador A fica com 44 e o carry final é 1. O programa
de teste `t05-add-estouro.asm` verifica exatamente esse caso. Neste computador o carry final sai da ULA no pino 2 do
conector CTRL2, reservado para a futura placa de *flags* que vai habilitar a instrução `JC` (salta se carry).

## Números negativos: complemento de dois

Para representar números negativos com os mesmos 8 bits, a convenção universal é o **complemento de dois**: o bit 7
passa a ter peso **negativo**, −128, e os outros mantêm os pesos positivos.

$$ N = −b_7·128 + b_6·64 + b_5·32 + b_4·16 + b_3·8 + b_2·4 + b_1·2 + b_0 $$

Com isso, os valores de 0000 0000b a 0111 1111b continuam sendo 0…127, e os de 1000 0000b a 1111 1111b passam a
ser −128…−1. O mesmo padrão de bits pode ser lido das duas formas; quem decide é quem lê. No display decimal, essa
escolha é a chave **SEM SINAL / COM SINAL**: o byte 1111 1100b aparece como 252 em um modo e como −4 no outro.

[[fig comp2-circulo | O círculo de 8 bits. Andar no sentido horário soma 1; passar de 255 para 0 é o estouro sem sinal, e passar de 127 para −128 é o estouro com sinal. | 66%]]

### Por que funciona: a subtração vira soma

A propriedade que torna o complemento de dois tão útil é esta: **o negativo de um número é obtido invertendo todos
os bits e somando 1**.

$$ −B = \overline{B} + 1 \qquad \text{logo} \qquad A − B = A + \overline{B} + 1 $$

A prova é curta: um número somado com o seu inverso dá sempre 1111 1111b = 255, porque cada coluna tem exatamente
um 1. Então B + <span class="ov">B</span> + 1 = 256, que em 8 bits é 0. Logo <span class="ov">B</span> + 1 é o número que somado a B dá zero — isto é, −B.

A ULA usa essa identidade literalmente. O sinal de controle **SUB** faz duas coisas ao mesmo tempo:

1. passa pelas portas XOR (74LS86) que ficam entre o registrador B e o somador, invertendo os 8 bits de B
   (x ⊕ 1 = <span class="ov">x</span>, x ⊕ 0 = x);
2. entra como **carry de entrada** (C0) do somador baixo, somando o "+1".

Assim um único somador faz as duas operações, e a subtração custa apenas quatro portas XOR.

<div class="calc" markdown="1">
Cálculo — 5 − 9, como a ULA faz

```
   A =  5 = 0000 0101
   B =  9 = 0000 1001  →  NOT B = 1111 0110
   A + (NOT B) + 1 = 0000 0101 + 1111 0110 + 1 = 1111 1100 = FCh
```

FCh lido sem sinal é 252; com sinal é −128 + 64 + 32 + 16 + 8 + 4 = **−4**. O carry final é 0, o que na subtração
significa "houve empréstimo" (A < B). Esse é o programa de teste `t07-sub-negativo.asm`.
</div>

### Estouro com sinal

Somando dois números com sinal, o resultado só está errado quando **os dois operandos têm o mesmo sinal e o resultado
tem o sinal oposto** — por exemplo, 100 + 50 = 150, que não cabe em −128…127 e aparece como −106. Esse é o *overflow*
(V). Ele não é calculado pelo hardware atual; se um dia for preciso, basta uma porta XOR entre o carry que entra no
bit 7 e o carry que sai dele, ou a expressão equivalente com os bits de sinal:

$$ V = \overline{a_7}·\overline{b_7}·s_7 + a_7·b_7·\overline{s_7} $$

## Operações lógicas bit a bit

Além das operações aritméticas, a ULA faz operações lógicas, que tratam cada bit isoladamente, sem carry:

| a | b | a AND b | a OR b | a XOR b | NOT a |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 |

Elas são ferramentas de manipulação de bits:

- **AND** com uma *máscara* zera os bits onde a máscara tem 0: 1011 0110 AND 0000 1111 = 0000 0110 (isola o nibble
  baixo).
- **OR** liga os bits onde a máscara tem 1: 1011 0000 OR 0000 0101 = 1011 0101.
- **XOR** inverte os bits onde a máscara tem 1, e XOR de um valor com ele mesmo dá zero. É também um comparador:
  A XOR B = 0 se e somente se A = B.
- **NOT** inverte todos os bits. Neste computador ele é feito como A XOR 1111 1111b (veja o [[cap ula]]).

O programa `05-logica.asm` aplica as quatro operações a F0h e 3Ch e mostra 48, 252, 204 e 15 no display:
F0h AND 3Ch = 30h = 48, F0h OR 3Ch = FCh = 252, F0h XOR 3Ch = CCh = 204 e NOT F0h = 0Fh = 15.

## De binário para o display de 7 segmentos

Um dígito de 7 segmentos é um conjunto de 7 LEDs em forma de "8" (mais o ponto). Os segmentos se chamam **a** a
**g**, no sentido horário a partir do topo, com **g** no meio. Desenhar um algarismo é acender um subconjunto deles —
o "4", por exemplo, usa b, c, f e g.

[[fig sete-segmentos | Os segmentos a…g e o ponto (dp), e os bytes gravados na EEPROM do display para cada algarismo. No bit 6 está o segmento a; no bit 0, o g. | 88%]]

Converter um byte em três algarismos decimais (centenas, dezenas, unidades) exige divisões por 10 — algo caro de
fazer com portas lógicas. O projeto resolve isso com uma **tabela gravada numa EEPROM**: o endereço é formado pelo
valor de 8 bits, pelo número do dígito (2 bits) e pelo modo com ou sem sinal (1 bit); o dado gravado é o padrão de
segmentos daquele dígito. A EEPROM tem 2<sup>11</sup> = 2048 posições e a tabela usa todas: 256 valores × 4 dígitos ×
2 modos. O [[cap display]] mostra a tabela, os endereços e a varredura dos dígitos.

## Resumo

- Um byte representa 0…255 (sem sinal) ou −128…127 (complemento de dois). O padrão de bits é o mesmo; muda a leitura.
- Hexadecimal agrupa 4 bits por dígito; no computador, o nibble alto de uma instrução é o opcode e o baixo é o
  operando.
- A − B = A + <span class="ov">B</span> + 1: por isso a ULA subtrai com o mesmo somador, usando portas XOR e o carry de entrada.
- As operações lógicas atuam bit a bit e servem para mascarar, ligar, inverter e comparar bits.
