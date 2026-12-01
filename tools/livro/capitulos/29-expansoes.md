# Limites e caminhos de expansão {#expansoes}

<p class="resumo">Neste capítulo: o que o computador não faz e por quê, e propostas concretas de expansão — a placa de
flags que habilita JC e JZ, instruções mais curtas, clock a cristal, um display de texto, mais memória e o que seria
preciso para 16 bits e vídeo. As propostas são projetos para o futuro: nenhuma exige mudar o backplane já fabricado.</p>

## Os limites da v3.0

| Limite | Causa | Consequência |
|---|---|---|
| 16 bytes de memória | operando de 4 bits; MAR e PC de 4 bits | programas de até 16 instruções e dados, somados |
| Sem decisões | CF e ZF fixos em 0 (sem placa de *flags*) | laços não sabem parar; JC e JZ agem como NOP |
| Toda instrução dura 5 ciclos | o contador de passos sempre vai até 5 | até 40 % de ciclos vazios |
| Clock até 141 Hz | 555 com C1 = 10 µF | lento por escolha; o limite teórico é ≈0,5 MHz |
| Entrada só pelas chaves | não há instrução de entrada | o programa não lê nada enquanto roda |
| Programa volátil | 74S189 é RAM estática | regravar a cada liga-desliga |

## A placa de flags (JC e JZ)

É a expansão mais útil, e o projeto já está preparado para ela: o microcódigo de JC e JZ está gravado, as EEPROMs têm
as entradas A7 (CF) e A8 (ZF) no conector FLAGS, a ULA entrega o CARRY no conector CTRL2 e o backplane tem o conector
EXPANSAO com CLK, RST e duas saídas livres do microcódigo (E0_4 e E0_5).

**Proposta de circuito:**

- **ZF** (resultado zero): um comparador 74LS688 compara o barramento D7…D0 com 0000 0000 (entradas Q no GND); a saída
  /P=Q vai a 0 quando o barramento é zero, e um inversor 74LS04 a transforma em Z.
- **CF**: o sinal CARRY da ULA (C4 do somador alto).
- **Registrador**: um 74LS173 guarda Z e C na borda de subida do CLK quando o sinal **FI** (*flags in*) está ativo. FI
  é a saída livre **E0_5** do microcódigo, configurada como ativa em 0 (acrescentando o bit à máscara ATIVO_BAIXO).
- As saídas do 173 vão ao conector FLAGS do Decodificador (CF e ZF), substituindo os pull-downs.

**Microcódigo:** acrescentar FI ao passo T4 de ADD e SUB (`ALU ACI FI`) e, se desejado, de AND, OR, XOR e NOT (para
ZF). Nenhuma outra mudança: o gerador já cria os passos de JC e JZ dependentes de CF e ZF.

<div class="calc" markdown="1">
Cálculo — o barramento aguenta mais um leitor?

O 74LS688 acrescenta uma entrada 74LS por linha: 0,4 mA em nível 0 e 20 µA em nível 1. A carga de D0 passa de 3,8 mA
para 4,2 mA (o 74LS245 aguenta 24 mA) e, em nível 1, de ≈1,84 mA para ≈1,86 mA (de 3 mA). Folga mantida.

Tempo: o 688 leva ≈25 ns do barramento à saída, e o inversor mais 10 ns. Somados ao caminho de dados de 169 ns, o
setup do registrador de flags fica em ≈200 ns — irrelevante para o clock do 555.
</div>

Como o backplane não tem conectores de barramento livres, a placa de flags pode ler D7…D0 com cabos em "Y" nos
conectores BL_ALU e BH_ALU (o resultado que importa sai justamente da ULA) ou com uma segunda barra de pinos soldada
em paralelo na placa da ULA. Com as flags, programas como "multiplique dois números", "conte até N e pare" e
"Fibonacci até estourar" ficam possíveis.

## Instruções mais curtas

A segunda saída livre, **E0_4**, pode sinalizar "fim de instrução": gravada no primeiro passo vazio de cada
instrução, ela zera o contador de passos imediatamente, como o /Y5 faz hoje. Basta uma porta AND (74LS08) entre
/Y5 e /E0_4 no caminho para a placa de Reset (as duas ativas em 0: a AND de dois sinais ativos em 0 é um OU dos
eventos). O passo vazio dura então só o tempo de resposta da EEPROM (≈200 ns), e a busca seguinte começa ainda na
mesma fase do clock.

| Instrução | Ciclos hoje | Com "fim" |
|---|---|---|
| LDI, JMP, OUT, NOT | 5 | 3 |
| LDA, STA | 5 | 4 |
| ADD, SUB, AND, OR, XOR | 5 | 5 |

Para o Fibonacci, a volta cai de 45 para 35 ciclos (−22 %); para o contador, de 15 para 11 (−27 %).

## Clock a cristal

Para quem quiser ver programas rodando "rápido", um oscilador a cristal de 1 MHz (módulo de 4 pinos) seguido de um
74LS161 como divisor por 4 dá 250 kHz com ciclo de trabalho de 50 % — metade do limite calculado no [[cap tempo]].
O sinal entraria no lugar da saída do astável, mantendo o modo MANUAL e o HLT. Nessa velocidade, os LEDs deixam de
ser legíveis e o display passa a ser a única saída útil.

## Um display de texto

O registrador OUT tem 8 bits — exatamente o barramento de dados de um módulo LCD alfanumérico de 16 × 2 com controlador
HD44780 no modo de 8 bits. Uma pequena placa ligaria O7…O0 ao LCD e geraria o pulso de habilitação (E) a partir de
uma terceira saída do microcódigo, ativa junto com ORI numa nova instrução `OUTC` (opcode D, hoje reservado). O
computador passaria a escrever letras: com 16 bytes de memória, um "OI" ou um contador com legenda.

## Mais memória

A limitação de 16 bytes vem do formato de instrução: 4 bits de operando endereçam 16 posições. Para 256 bytes seria
preciso:

- instruções de 2 bytes (opcode, depois endereço), com um passo de busca a mais;
- MAR e PC de 8 bits (PC com dois 74LS161; MAR com dois 74LS173);
- RAM maior (por exemplo, uma 6116 de 2 KB, usando 256 bytes) e chaves de endereço de 8 vias;
- microcódigo com mais passos (um contador de 4 bits no lugar do 74LS138 de 3).

O barramento e o backplane continuam servindo — o PC e o MAR já estão ligados às 8 linhas —, mas as placas de PC,
RAM, IR e contador de passos seriam novas. É uma "v4", não uma expansão.

## 16 bits e vídeo

Um computador de 16 bits com a mesma filosofia é possível, mas é **outro computador**: barramento de 16 linhas, novo
backplane, registradores, ULA e memória com o dobro dos CIs, e um conjunto de instruções novo. A v3.0 serve de base de
estudo, não de ponto de partida mecânico.

Uma saída de vídeo VGA também é possível como placa extra, mas com uma separação importante: o sinal VGA exige
temporização de 25,175 MHz por pixel, milhares de vezes mais rápido que o computador. A placa de vídeo teria o seu
próprio oscilador, contadores de linha e coluna, uma memória de vídeo e uma EEPROM de caracteres; o computador
apenas **escreveria** nessa memória, por uma instrução de saída, e a placa de vídeo a leria sozinha. É um projeto
maior que o próprio computador — e uma excelente continuação.
