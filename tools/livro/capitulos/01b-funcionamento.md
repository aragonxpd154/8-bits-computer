# Como funciona um computador {#funcionamento}

<p class="resumo">Neste capítulo: o modelo de von Neumann (processador, memória, entrada e saída, barramentos), o
ciclo de busca, decodificação e execução, os níveis de abstração do transistor ao programa, controle microprogramado
e controle por lógica fixa, e as técnicas que tornaram os processadores modernos tão complexos — sempre comparando com
o computador deste livro.</p>

## O modelo de von Neumann

Quase todo computador, do Computador de 8 Bits a um servidor, segue a organização descrita em 1945 no relatório do
EDVAC. Ela tem quatro partes ligadas por barramentos:

[[fig von-neumann | O modelo de von Neumann aplicado a este computador: CPU (controle, ULA e registradores), memória única para programa e dados, entrada e saída, e os três barramentos — dados, endereço e controle. | 92%]]

| Parte | Função | No nosso computador |
|---|---|---|
| **Unidade de controle** | busca as instruções, decodifica e comanda todas as outras partes | PC, IR, contador de passos, Decodificador de Controle (microcódigo) |
| **ULA** | faz as operações aritméticas e lógicas | placa da ULA: soma, subtração, AND, OR, XOR, NOT |
| **Registradores** | guardam os valores em uso, dentro do processador | A, B, OUT, MAR |
| **Memória** | guarda programa **e** dados, endereçados por número | RAM de 16 bytes (74S189) |
| **Entrada e saída** | comunicação com o mundo externo | chaves DIP (entrada), display decimal (saída) |
| **Barramento de dados** | transporta os valores | D0…D7 no backplane |
| **Barramento de endereço** | diz qual posição de memória acessar | as 4 linhas do MAR até a RAM |
| **Sinais de controle** | dizem quem fala e quem escuta, e quando | os 18 sinais do Decodificador |

A característica que define o modelo é a **memória única**: as instruções e os dados ficam no mesmo lugar e são
acessados pelo mesmo caminho. Isso tem uma consequência poderosa — um programa pode tratar outro programa como dado
(é o que faz um compilador ou um carregador) — e uma limitação, o chamado **gargalo de von Neumann**: instrução e
dado disputam o mesmo barramento. No nosso computador isso é visível: toda instrução que lê um dado (LDA, ADD…) usa o
MAR e a RAM duas vezes, uma para buscar a instrução e outra para buscar o dado.

A alternativa é a **arquitetura Harvard**, com memórias e barramentos separados para programa e dados. Muitos
microcontroladores (AVR, PIC, 8051) a usam: o programa fica na Flash e os dados na SRAM. Os processadores modernos são
"Harvard por dentro" (caches separadas de instruções e dados) e "von Neumann por fora" (memória principal única).

## O ciclo de busca, decodificação e execução

Todo processador repete, sem parar, o mesmo ciclo:

1. **Busca** (*fetch*): o endereço guardado no contador de programa é enviado à memória, e a instrução lida vai para o
   registrador de instrução. O contador de programa avança.
2. **Decodificação** (*decode*): a unidade de controle interpreta o código da operação e decide quais sinais ativar.
3. **Execução** (*execute*): os dados se movem entre registradores, memória e ULA conforme a instrução.

No Computador de 8 Bits essas etapas têm nomes e LEDs: a busca são os passos T0 e T1; a decodificação é instantânea
(o opcode entra no endereço das EEPROMs, que respondem em 150 ns); a execução são os passos T2 a T4. O [[cap ciclo]]
mostra esse ciclo acontecendo, borda a borda.

## Níveis de abstração

Um computador pode ser descrito em vários níveis, cada um construído sobre o de baixo e escondendo os seus detalhes.
Quem escreve um programa em Python não pensa em transistores — mas eles estão lá. Este livro percorre todos os níveis
com o mesmo exemplo:

[[fig niveis-abstracao | Os níveis de abstração de um computador, cada um exemplificado no Computador de 8 Bits. Este livro desce do programa até as tensões e correntes. | 92%]]

O nível mais importante para entender um processador é a fronteira entre a **arquitetura do conjunto de instruções**
(ISA) e a **microarquitetura**. A ISA é o contrato com o programador: quais instruções existem, o que cada uma faz,
como são codificadas. A microarquitetura é como o hardware cumpre o contrato. Um mesmo programa x86 roda num 8086 de
1978 e num processador atual: a ISA se manteve, a microarquitetura mudou por completo.

## Controle microprogramado e controle por lógica fixa

A unidade de controle pode ser construída de duas formas:

- **Lógica fixa** (*hardwired*): portas lógicas e flip-flops geram cada sinal de controle diretamente a partir do
  opcode e do passo. É mais rápida, mas qualquer mudança no conjunto de instruções exige refazer o circuito.
- **Microprogramada**: os sinais de cada passo ficam gravados numa memória (o **microcódigo**), endereçada pelo opcode
  e pelo passo. Mudar uma instrução é regravar a memória.

O nosso computador é microprogramado, como o IBM System/360 e muitos processadores clássicos. Processadores RISC
tendem a usar lógica fixa; os x86 modernos misturam as duas — as instruções simples são decodificadas diretamente em
micro-operações, e as complexas recorrem a uma ROM de microcódigo que, inclusive, pode ser corrigida por atualizações.

## Como os processadores ficaram complexos

O nosso computador executa uma instrução de cada vez, em 5 ciclos, e quase todo o hardware fica parado esperando:
enquanto a RAM é lida, a ULA não faz nada; enquanto a ULA calcula, a RAM descansa. Os processadores modernos são
complexos porque atacam exatamente esse desperdício.

### Pipeline

A primeira ideia é a **linha de montagem**: dividir a execução em estágios e começar uma instrução nova a cada ciclo,
antes de a anterior terminar. Com 5 estágios, há até 5 instruções em andamento ao mesmo tempo, e, idealmente, uma
termina a cada ciclo.

[[fig pipeline | Em cima, o nosso computador: uma instrução por vez, 5 ciclos cada. Embaixo, um pipeline de 5 estágios: depois de encher, termina uma instrução por ciclo — 5 vezes mais vazão com os mesmos estágios. | 94%]]

O preço do pipeline são os **conflitos**: uma instrução que precisa do resultado da anterior antes de ele estar pronto
(dependência de dados), ou um salto que só se resolve no meio do pipeline (dependência de controle). Para não parar o
pipeline a cada salto, os processadores **preveem** o caminho dos desvios e executam especulativamente; se a previsão
errar, descartam o trabalho.

### Cache e hierarquia de memória

O processador ficou centenas de vezes mais rápido que a memória principal (DRAM). A solução é uma **hierarquia** de
memórias: registradores (acesso em 1 ciclo), cache L1 (alguns ciclos, dezenas de KB), L2, L3 (dezenas de ciclos,
megabytes) e, só então, a DRAM (centenas de ciclos, gigabytes). A cache funciona porque os programas tendem a reusar
os mesmos dados e instruções (localidade). No nosso computador, a RAM responde em 35 ns e o clock tem milissegundos:
não há gargalo de memória — e, por isso, nenhuma necessidade de cache.

### Superescalar e fora de ordem

Um processador **superescalar** tem várias ULAs e busca várias instruções por ciclo. Para mantê-las ocupadas, a
**execução fora de ordem** analisa uma janela de centenas de instruções, descobre quais já têm os operandos prontos e
as executa primeiro, reordenando os resultados no final para que o programa "pareça" ter sido executado em ordem. A
**renomeação de registradores** elimina falsas dependências entre instruções que só reaproveitam o mesmo registrador.

[[fig nucleo-moderno | Um núcleo de processador moderno, muito simplificado. Cada bloco é maior que o computador inteiro deste livro. | 92%]]

### Paralelismo explícito

Quando ficou difícil extrair mais desempenho de uma única sequência de instruções, o paralelismo passou a ser
explícito: instruções **vetoriais** (SIMD), que aplicam a mesma operação a vários dados de uma vez; **vários núcleos**
num mesmo chip; e **aceleradores** especializados (GPU para gráficos e cálculo paralelo, NPU para redes neurais).

| | Este computador | Intel 4004 (1971) | MOS 6502 (1975) | Processador atual de PC |
|---|---|---|---|---|
| Largura de dados | 8 bits | 4 bits | 8 bits | 64 bits (+ vetores de 256–512 bits) |
| Memória endereçável | 16 bytes | 4 KB de programa | 64 KB | terabytes (virtual) |
| Clock | até 141 Hz | 740 kHz | 1–2 MHz | 3–6 GHz |
| Instruções | 16 | 46 | 56 | milhares |
| Ciclos por instrução | 5 | 8–16 | 2–7 | ≪ 1 (várias por ciclo, por núcleo) |
| Transistores (ordem) | 10³–10⁴ na lógica | 2 300 | ≈3 500 | 10¹⁰ |
| Controle | microcódigo em EEPROM | lógica fixa | PLA de decodificação | lógica + microcódigo atualizável |

## O que não muda

Apesar de tudo isso, um processador atual continua fazendo, em essência, o que o nosso faz: busca uma instrução no
endereço do contador de programa, decodifica, move dados entre registradores pela ULA e grava o resultado. Cada
técnica descrita acima é uma forma de fazer esse mesmo ciclo mais vezes por segundo. Quem entende o Computador de 8
Bits entende o esqueleto de todos os outros.
