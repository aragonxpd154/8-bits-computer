# Um computador feito de portas lógicas {#visao}

<p class="resumo">Neste capítulo: o que o computador faz, de que ele é feito, como as 14 placas se dividem o trabalho
e o que cada parte do livro vai explicar.</p>

## O que é, e o que não é

O Computador de 8 Bits é uma máquina de programa armazenado: o programa e os dados ficam na mesma memória, e um
circuito de controle busca uma instrução por vez, decodifica e executa. É exatamente o princípio de qualquer
computador moderno — a diferença está na escala. Aqui há **16 bytes** de memória, **16 instruções**, um clock que
vai de menos de 1 Hz até cerca de 140 Hz, e todos os registradores à vista em LEDs.

A arquitetura pertence à família conhecida como **SAP** (*Simple As Possible*), criada para o ensino de
arquitetura de computadores nos anos 1970–80. O projeto v3.0 mantém a ideia original, mas acrescenta:

- uma **ULA completa** (soma, subtração, AND, OR, XOR e NOT), em vez de apenas soma e subtração;
- **microcódigo em três EEPROMs** com sinais ativos em nível baixo tratados no próprio firmware (sem inversores);
- **display decimal de 4 dígitos** com modo sem sinal (0…255) e com sinal (−128…127);
- **reset automático ao ligar**, clock manual sem repique e gravação da RAM sincronizada com o clock;
- uma placa opcional, a **Palavra de Controle**, que mostra os 18 sinais de controle em LEDs;
- um **backplane** com proteção contra inversão de polaridade e fusível rearmável;
- **montador, emulador e testes automáticos** que usam os mesmos binários gravados no hardware.

[[fig docs/imagens/montagem/montagem-final.png | O computador completo montado na base de madeira, com tampa de acrílico. Os cabos passam por baixo das placas, presos por abraçadeiras. | 100%]]

## Características

| Característica | Valor |
|---|---|
| Largura de dados | 8 bits (barramento D0…D7) |
| Endereçamento | 4 bits → 16 posições de 8 bits (RAM 74S189 ×2) |
| Registradores | A (acumulador), B, IR (instrução), OUT (saída), MAR (endereço), PC (programa) |
| Instruções | 16 opcodes: NOP, LDA, LDI, STA, ADD, SUB, AND, OR, XOR, NOT, JMP, JC, JZ, OUT, HLT (+1 reservado) |
| Microinstruções | 5 passos por instrução (T0…T4), 18 sinais de controle |
| Clock | automático de ≈0,72 Hz a ≈141 Hz, ou manual (um pulso por toque) |
| Saída | display de 7 segmentos, 4 dígitos, decimal |
| Entrada | chaves DIP de endereço (4) e de dados (8), botão GRAVAR |
| Alimentação | 5,0 V ±5 %, consumo estimado ≈1,1 A (≈5,6 W) |
| Construção | 13 módulos + 1 backplane, 2 camadas, furo metalizado; 59 CIs + 1 display (56 sem a Palavra de Controle) |

## As placas

Cada placa faz uma única função e pode ser montada e testada sozinha. A Tabela abaixo segue a ordem em que o
livro as estuda, que também é a ordem recomendada de montagem e teste.

| Placa | CIs principais | Função |
|---|---|---|
| Backplane | — | entrada de 5 V protegida, barramento D0…D7 com LEDs, distribuição de todos os sinais |
| Clock | NE556, 74LS00, 74LS04 | gera CLK e /CLK: automático (astável) ou manual (monoestável); para com HLT |
| Reset | 74LS132 | RESET por botão e ao ligar; zera o contador de passos ao fim de cada instrução |
| Contador de Passos | 74LS161, 74LS138 | conta T0…T4 e avisa o passo 5 (/Y5) |
| Contador de Programa | 74LS161, 74LS245 | endereço da próxima instrução; incrementa, salta e escreve no barramento |
| RAM e MAR | 74S189 ×2, 74LS173, 74LS157 ×4, 555 | 16 bytes; MAR guarda o endereço; programação por chaves |
| Registrador de Instrução | 74LS173 ×2, 74LS245 | guarda a instrução; entrega o opcode ao controle e o operando ao barramento |
| Decodificador de Controle | AT28C16 ×3 | microcódigo: (opcode, passo) → 18 sinais de controle |
| Palavra de Controle *(opcional)* | 74HCT541 ×3 | repete os sinais de controle e os mostra em 18 LEDs |
| Registrador A | 74LS173 ×2, 74LS245 | acumulador: primeiro operando e resultado |
| Registrador B | 74LS173 ×2 | segundo operando da ULA |
| ULA | 74LS283 ×2, 74LS86/08/32, 74LS153 ×4 | soma, subtração, AND, OR, XOR, NOT |
| Registrador de Saída | 74LS173 ×2 | guarda o valor mostrado no display |
| Display Decimal | AT28C16, 555, 74LS161, 74LS139 | converte binário em decimal e varre 4 dígitos |

[[fig docs/imagens/diagrama-blocos.png | Diagrama de blocos. Todas as placas que trocam dados estão ligadas ao barramento de 8 bits; o Decodificador de Controle comanda quem escreve e quem lê em cada passo. | 92%]]

## Como o livro está organizado

A **Parte I** constrói o vocabulário. O [[cap historia]] situa o projeto na história da computação e o
[[cap funcionamento]] apresenta o modelo de computador que todos seguem. Depois deste panorama do nosso computador, o
[[cap numeros]] trata dos números (binário, hexadecimal e complemento de dois), o [[cap booleana]] das portas lógicas, da
álgebra booleana e dos mapas de Karnaugh, o [[cap ttl]] da eletrônica da família 74LS — níveis de tensão, correntes,
fan-out, saídas três estados — e o [[cap arquitetura]] junta tudo: o que é um barramento, o que acontece em cada borda do
clock e como o microcódigo transforma uma instrução em sinais.

A **Parte II** abre cada placa. Para cada uma há o diagrama de funcionamento, o esquema, os cálculos de projeto,
a tabela de conectores e a lista de componentes. O capítulo final da parte junta as temporizações de todas as
placas e calcula o clock máximo do sistema.

A **Parte III** é a construção, e a **Parte IV** é a operação: programar, executar, observar e consertar.

<div class="nota" markdown="1">
Nota

Todos os arquivos citados — esquemas do KiCad, Gerbers, binários das EEPROMs, o montador, o emulador e o próprio
código-fonte deste livro — estão no repositório do projeto, em `github.com/aragonxpd154/8-bits-computer`. As
tabelas de conectores, sinais, cabos e materiais deste livro foram geradas automaticamente a partir da mesma
descrição das placas usada para desenhar os circuitos impressos; por isso elas não podem divergir do hardware.
</div>
