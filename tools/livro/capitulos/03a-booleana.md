# Álgebra booleana, portas lógicas e mapas de Karnaugh {#booleana}

<p class="resumo">Neste capítulo: as portas lógicas e seus símbolos, a álgebra de Boole e os teoremas de De Morgan,
como passar de uma tabela-verdade para uma expressão e para um circuito, e o mapa de Karnaugh como ferramenta de
simplificação — aplicado a circuitos reais do computador: o somador completo, o detector de estouro, o seletor do
clock (com o risco de pulso falso) e os segmentos do display. No fim, o multiplexador que escolhe a operação da ULA,
porta por porta.</p>

## Portas lógicas

Uma **porta lógica** é um circuito com uma ou mais entradas binárias e uma saída binária que é uma função fixa das
entradas. Toda a lógica do computador — e de qualquer processador — é feita com combinações de poucas portas
básicas.

[[fig portas-basicas | As portas lógicas, com símbolo, expressão, tabela-verdade e o CI 74LS que as contém. A bolinha na saída indica inversão. | 96%]]

O computador usa, entre portas "soltas" e portas dentro de CIs maiores, quase todas elas:

| Porta | CI | Onde está no computador |
|---|---|---|
| NOT | 74LS04 | Clock (seleção de modo, CLK), RAM (saídas invertidas do 74S189), ULA (buffer de SUB e NOT) |
| NAND | 74LS00 | Clock (multiplexador e bloqueio por HLT), RAM (pulso de escrita) |
| NAND Schmitt | 74LS132 | Reset |
| AND | 74LS08 | ULA (operação AND) |
| OR | 74LS32 | ULA (operação OR e o truque do NOT) |
| XOR | 74LS86 | ULA (inversão de B na subtração; operação XOR) |
| Buffer 3 estados | 74LS245, 74HCT541 | todas as saídas para o barramento; Palavra de Controle |

## Álgebra de Boole

Em 1854, George Boole formalizou uma álgebra com apenas dois valores. Em 1937, Claude Shannon mostrou que ela
descreve exatamente circuitos de chaves — e a eletrônica digital nasceu dessa ponte. Usaremos a notação: **A·B** (E),
**A + B** (OU), **<span class="ov">A</span>** (NÃO) e **A ⊕ B** (OU exclusivo).

| Lei | Forma E | Forma OU |
|---|---|---|
| Identidade | A · 1 = A | A + 0 = A |
| Elemento nulo | A · 0 = 0 | A + 1 = 1 |
| Idempotência | A · A = A | A + A = A |
| Complemento | A · <span class="ov">A</span> = 0 | A + <span class="ov">A</span> = 1 |
| Dupla negação | <span class="ov"><span class="ov">A</span></span> = A | |
| Comutativa | A · B = B · A | A + B = B + A |
| Associativa | (A · B) · C = A · (B · C) | (A + B) + C = A + (B + C) |
| Distributiva | A · (B + C) = A·B + A·C | A + B·C = (A + B) · (A + C) |
| Absorção | A · (A + B) = A | A + A·B = A |
| De Morgan | <span class="ov">A · B</span> = <span class="ov">A</span> + <span class="ov">B</span> | <span class="ov">A + B</span> = <span class="ov">A</span> · <span class="ov">B</span> |
| Consenso | A·B + <span class="ov">A</span>·C + B·C = A·B + <span class="ov">A</span>·C | |

Duas observações sobre a tabela: a segunda forma da distributiva não vale na álgebra comum (A + B·C = (A + B)(A + C)
só vale com valores booleanos), e a lei do consenso, que diz que o termo B·C é **redundante**, vai reaparecer com um
papel importante no seletor do clock.

### Os teoremas de De Morgan

Os teoremas de De Morgan dizem que **inverter uma operação E é o mesmo que fazer OU das entradas invertidas**, e
vice-versa. Graficamente: trocar o formato da porta (E ↔ OU) e trocar todas as bolinhas de lugar (entradas ↔ saída).

[[fig demorgan | De Morgan em símbolos: uma NAND é uma OR com as entradas invertidas, e uma NOR é uma AND com as entradas invertidas. | 82%]]

A consequência prática é enorme: com **só portas NAND** (ou só NOR) é possível construir qualquer função lógica. Uma
NAND com as entradas ligadas juntas é um inversor; duas NANDs em cascata fazem um E; e uma estrutura de NANDs em dois
níveis faz qualquer soma de produtos:

$$ A·B + C·D = \overline{\overline{A·B} · \overline{C·D}} $$

É exatamente assim que o seletor do clock é construído: quatro NANDs de um único 74LS00 fazem um multiplexador e um
bloqueio (seção do seletor, adiante).

## Da tabela-verdade ao circuito

Toda função lógica pode ser escrita a partir da sua tabela-verdade como **soma de produtos**: para cada linha em que
a saída é 1 escreve-se um termo E (um **mintermo**) com as entradas — diretas se valem 1, barradas se valem 0 — e
somam-se todos os termos.

Para o carry de saída de um somador completo (entradas A, B e C<sub>in</sub>), a saída vale 1 nas linhas 011, 101, 110
e 111:

$$ C_{out} = \overline{A}·B·C_{in} + A·\overline{B}·C_{in} + A·B·\overline{C_{in}} + A·B·C_{in} $$

A expressão é correta, mas grande: quatro portas E de 3 entradas e uma OU de 4. Simplificar à mão com os teoremas é
possível, mas trabalhoso e sujeito a erro. O mapa de Karnaugh faz isso visualmente.

## O mapa de Karnaugh

O **mapa de Karnaugh** (Maurice Karnaugh, 1953) é a tabela-verdade redesenhada como uma grade, com as linhas e
colunas numeradas em **código Gray** (00, 01, 11, 10), em que vizinhos diferem em um único bit. Assim, duas células
vizinhas com 1 diferem em uma variável — que pode ser eliminada, porque X·Y + X·<span class="ov">Y</span> = X.

As regras são:

1. Agrupe os 1 em retângulos de **1, 2, 4, 8…** células (potências de 2).
2. Os grupos devem ser **os maiores possíveis** e podem se sobrepor.
3. O mapa "dá a volta": a última coluna é vizinha da primeira, e a última linha da primeira (as bordas se tocam,
   como num cilindro ou num toro).
4. Células com **X** ("não importa") podem entrar num grupo se isso o aumentar, mas não precisam ser cobertas.
5. Cada grupo vira um termo E com as variáveis que **não mudam** dentro dele; a função é a soma dos termos.

### Exemplo 1: o somador completo

[[fig km-somador | Mapas de Karnaugh do somador completo. A soma é um xadrez — nenhum 1 tem vizinho com 1, e a função não simplifica: é o OU exclusivo. O carry tem três grupos de dois. | 92%]]

O mapa do carry tem três grupos de duas células: a coluna B·C<sub>in</sub> = 11 (azul), e na linha A = 1 os pares
01–11 (A·C<sub>in</sub>, verde) e 11–10 (A·B, vermelho).

$$ C_{out} = A·B + A·C_{in} + B·C_{in} $$

O mapa da soma mostra o padrão característico do OU exclusivo: os 1 ficam em diagonal, sem vizinhos, e não há
simplificação possível em soma de produtos. Por isso existe a porta XOR — ela faz numa só porta o que exigiria quatro
termos E:

$$ S = A ⊕ B ⊕ C_{in} $$

Usando o resultado intermediário P = A ⊕ B, o carry pode ser reescrito como A·B + P·C<sub>in</sub>, o que leva ao
circuito clássico de dois XOR, dois E e um OU:

[[fig somador-completo | O somador completo em portas lógicas. O 74LS283 da ULA tem quatro destes, com um circuito adicional de carry antecipado. | 86%]]

### Exemplo 2: o detector de estouro com sinal

O [[cap numeros]] mostrou que o estouro com sinal acontece quando dois números de mesmo sinal produzem resultado de sinal
oposto. Em termos dos bits de sinal a<sub>7</sub>, b<sub>7</sub> (operandos) e s<sub>7</sub> (resultado):

[[fig km-overflow | Mapa do estouro com sinal V. Os dois 1 não são vizinhos: a expressão fica com dois mintermos. | 54%]]

$$ V = \overline{a_7}·\overline{b_7}·s_7 + a_7·b_7·\overline{s_7} $$

Esse é o circuito que a futura placa de *flags* usaria para um sinalizador de estouro (V), com um 74LS04, um 74LS11
(E de 3 entradas) e um 74LS32.

### Exemplo 3: o seletor do clock e o pulso falso

A placa de Clock escolhe entre o astável (AST, modo automático) e o monoestável (MONO, modo manual) conforme a chave
MODE. Como o CLK é a saída do astável invertida, a função implementada é:

$$ CLKSEL = MODE·\overline{AST} + \overline{MODE}·MONO $$

[[fig km-clock | À esquerda, o mapa da função como está na placa: dois grupos. À direita, com o termo de consenso (vermelho), que cobre a fronteira entre os dois grupos. | 92%]]

O mapa da esquerda mostra a forma mínima, com dois grupos — é o que as NANDs do 74LS00 implementam. Mas repare que os
dois grupos se **tocam** (na coluna AST·MONO = 01) sem que nenhum grupo cubra a fronteira. Quando MODE muda com AST = 0
e MONO = 1 — a saída deveria ficar em 1 —, um termo se desliga e o outro se liga com atrasos diferentes (o caminho de
MODE passa por um inversor a mais). Por alguns nanossegundos nenhum dos dois está em 1, e a saída dá um **pulso falso**
para 0: um *hazard* estático.

O termo de consenso <span class="ov">AST</span>·MONO, logicamente redundante (lei do consenso), cobre exatamente essa
fronteira e eliminaria o pulso. Ele não está na placa — e é um dos motivos do aviso do [[cap clock]]: troque de modo
com o computador parado e aperte RESET depois. Em projetos onde a chave de modo precisasse ser acionada com o
computador rodando, o termo extra (uma NAND de 3 entradas) valeria o CI a mais.

### Exemplo 4: os segmentos do display

Um decodificador de BCD (0 a 9) para 7 segmentos é o exemplo clássico de Karnaugh com "não importa": as entradas ABCD
de 1010 a 1111 nunca acontecem, e essas células podem ser usadas livremente para aumentar os grupos.

[[fig km-7seg | Mapas dos segmentos a e g para algarismos BCD. Os X (códigos 10 a 15) ajudam a formar grupos grandes. O grupo vermelho do segmento a usa os quatro cantos, que são vizinhos porque o mapa dá a volta. | 96%]]

$$ a = A + C + B·D + \overline{B}·\overline{D} \qquad g = A + B·\overline{C} + \overline{B}·C + C·\overline{D} $$

Repetindo para os 7 segmentos, um decodificador BCD-7 segmentos (como o CI 7447) tem algumas dezenas de portas. Mas o
nosso display precisa de mais: converter um número **binário de 8 bits** em três algarismos decimais, tratar o sinal e
escolher qual dígito mostrar a cada instante. As funções resultantes têm 11 variáveis de entrada (8 do valor, 2 do
dígito, 1 do modo) — mapas de Karnaugh de 2 048 células para cada um dos 8 bits de saída. É aí que uma **EEPROM vence
qualquer circuito de portas**: ela é uma tabela-verdade completa, gravada diretamente, sem precisar de simplificação.
O mesmo raciocínio vale para o microcódigo: as 3 EEPROMs do Decodificador são 18 tabelas-verdade de 9 variáveis.

<div class="nota" markdown="1">
Nota — portas ou memória?

Lógica com portas é rápida (dezenas de nanossegundos) e barata para funções simples; uma memória (ROM, EEPROM, PLA)
substitui qualquer função de até N entradas, mas é mais lenta (150 ns na AT28C16) e cresce como 2<sup>N</sup>. O
projeto usa cada uma onde faz sentido: portas na ULA (o caminho mais rápido) e memória no controle e no display
(funções grandes e irregulares).
</div>

## Um circuito completo: o multiplexador 4 para 1

O 74LS153 da ULA escolhe, para cada bit, uma de quatro entradas (soma, AND, OR, XOR) conforme dois bits de seleção.
Por dentro, cada metade do CI é uma soma de produtos: quatro portas E de 3 entradas, cada uma "abrindo" uma entrada
para uma combinação de seleção, e uma porta OU juntando as quatro.

[[fig mux-4x1 | Metade de um 74LS153 em portas lógicas. Os inversores geram A barrado e B barrado; cada porta E deixa passar uma entrada para uma combinação de AL1 AL0; a OU junta tudo. | 90%]]

$$ R = C_0·\overline{B}·\overline{A} + C_1·\overline{B}·A + C_2·B·\overline{A} + C_3·B·A $$

Com AL1 AL0 = 01 (instrução AND), só o termo C<sub>1</sub>·<span class="ov">B</span>·A pode valer 1, e R = C<sub>1</sub> = A AND B.

## Resumo

- Qualquer função lógica pode ser escrita como soma de produtos e construída só com NANDs.
- De Morgan: inverter um E é fazer OU das entradas invertidas (e vice-versa).
- O mapa de Karnaugh simplifica funções de até 4–5 variáveis agrupando 1 vizinhos (código Gray, bordas que dão a
  volta, "não importa" como curinga).
- A forma mínima nem sempre é a melhor: o termo de consenso evita pulsos falsos.
- Para funções com muitas variáveis, uma memória (EEPROM) é a tabela-verdade pronta.
