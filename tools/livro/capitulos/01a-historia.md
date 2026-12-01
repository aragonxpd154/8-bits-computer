# Uma breve história da computação {#historia}

<p class="resumo">Neste capítulo: das máquinas de calcular mecânicas aos computadores de relés e de válvulas, a
invenção do transistor e do circuito integrado, a série 7400 em que este computador é construído, o nascimento do
microprocessador e do microcontrolador, e a escalada de complexidade até os processadores e SoCs de hoje. Um
panorama para situar o Computador de 8 Bits na história.</p>

## Antes da eletrônica

A ideia de uma máquina que calcula sozinha é antiga. Pascal (1642) e Leibniz (1673) construíram calculadoras de
engrenagens que somavam e multiplicavam. No século XIX, Charles Babbage projetou a **Máquina Analítica** (1837), que
já tinha os ingredientes de um computador: uma unidade de cálculo (o *moinho*), uma memória (o *armazém*), um programa
em cartões perfurados e a capacidade de desviar o fluxo conforme um resultado. Ela nunca foi concluída, mas Ada
Lovelace escreveu para ela o que é considerado o primeiro algoritmo publicado para uma máquina.

Em 1936, Alan Turing descreveu matematicamente uma máquina abstrata capaz de executar qualquer procedimento que
possa ser descrito passo a passo — a **máquina de Turing**. Até hoje, "Turing-completo" é o critério para dizer que
um computador é de uso geral. (O nosso computador de 16 bytes não é, no sentido estrito, por ter memória finita e,
sem a placa de *flags*, nenhum desvio condicional; com JC e JZ habilitados, ele passa a ter todos os ingredientes,
limitados apenas pela memória.)

## Relés e válvulas: os primeiros computadores (1941–1958)

Os primeiros computadores programáveis usaram **relés eletromecânicos** — chaves acionadas por eletroímãs, as mesmas
das centrais telefônicas. O **Z3** de Konrad Zuse (Alemanha, 1941) e o **Harvard Mark I** (EUA, 1944) faziam algumas
operações por segundo, com o barulho de milhares de contatos batendo.

A **válvula termiônica** mudou a escala. Uma válvula é um tubo de vidro com vácuo onde um filamento aquecido emite
elétrons; uma grade de controle permite ou bloqueia a corrente — uma chave sem partes móveis, milhares de vezes mais
rápida que um relé. O **ENIAC** (EUA, 1945) tinha cerca de 17 500 válvulas, ocupava uma sala inteira, consumia
perto de 150 kW e fazia cerca de 5 000 somas por segundo. Mas era programado religando cabos em painéis, como uma
mesa telefônica: mudar o programa levava dias.

Em 1945, John von Neumann (com a equipe do ENIAC) redigiu o relatório sobre o sucessor, o EDVAC, que propôs a ideia
decisiva: **guardar o programa na mesma memória que os dados**. O computador passaria a buscar as instruções da
memória, uma a uma, em vez de tê-las fisicamente ligadas. O **Manchester Baby** (Inglaterra, 1948) foi o primeiro a
executar um programa guardado na memória, e o **EDSAC** (Cambridge, 1949) foi o primeiro a fazer disso um serviço
regular. É exatamente o princípio do computador deste livro — e de todos os computadores desde então.

Em 1951, Maurice Wilkes, criador do EDSAC, propôs organizar a unidade de controle como uma tabela gravada numa
memória: cada instrução viraria uma sequência de **microinstruções**. Nascia a **microprogramação** — a mesma ideia
que, 75 anos depois, está nas três EEPROMs do Decodificador de Controle.

## O transistor e o circuito integrado (1947–1970)

Em dezembro de 1947, John Bardeen, Walter Brattain e William Shockley, nos Laboratórios Bell, demonstraram o
**transistor**: uma chave de semicondutor, sem filamento e sem vácuo, pequena, fria e durável. Na década de 1950 os
computadores passaram a ser **transistorizados** (o TX-0 do MIT, de 1956, é um dos primeiros), menores e mais
confiáveis, mas ainda montados transistor por transistor em placas.

Em 1958, Jack Kilby, na Texas Instruments, construiu vários componentes num único pedaço de germânio: o primeiro
**circuito integrado**. Em 1959, Robert Noyce, na Fairchild, criou o processo planar em silício, que permitia
fabricar CIs em série. Os primeiros CIs tinham poucas portas — integração em pequena escala (**SSI**) — e logo
chegaram às dezenas de portas (**MSI**): contadores, registradores, decodificadores, somadores.

<div class="nota" markdown="1">
Nota — onde este computador se encaixa

A **série 7400** (TTL) da Texas Instruments, lançada em meados dos anos 1960, padronizou funções e pinagens que se
mantêm até hoje. Com ela, minicomputadores inteiros eram montados em placas cheias de CIs, exatamente como este
computador. A variante **74LS**, de baixo consumo, veio no início dos anos 1970. Construir o Computador de 8 Bits é,
portanto, repetir a tecnologia de um minicomputador de cerca de 1970 — só que com 16 bytes de memória em vez de
alguns milhares.
</div>

Dois marcos desse período mostram como a arquitetura começou a se separar da implementação:

- O **IBM System/360** (1964) definiu um único conjunto de instruções para uma família inteira de máquinas, das
  pequenas às grandes, todas capazes de rodar os mesmos programas. Como? Os modelos menores implementavam as
  instruções complexas com **microcódigo**. Pela primeira vez, "arquitetura" (o que o programador vê) e
  "microarquitetura" (como o hardware faz) eram coisas distintas.
- O **Apollo Guidance Computer** (1966), que levou as missões Apollo à Lua, foi construído quase inteiramente com
  CIs de portas NOR — uma das primeiras grandes aplicações de circuitos integrados.

Em 1965, Gordon Moore observou que o número de componentes num chip dobrava em intervalos regulares (revisado em 1975
para cerca de dois anos). A **Lei de Moore** não é uma lei física, e sim uma tendência industrial que se sustentou por
mais de meio século.

[[fig linha-do-tempo | Linha do tempo da computação, das máquinas de relés aos SoCs atuais. Este computador usa a tecnologia da faixa verde-água: CIs TTL de pequena e média integração, dos anos 1960–70. | 98%]]

## O microprocessador (1971–1985)

Em 1971, a Intel colocou num único chip toda a CPU de uma calculadora: o **4004**, de 4 bits, com 2 300 transistores
e clock de 740 kHz. Ele fazia, num chip de 3 × 4 mm, o que o ENIAC fazia numa sala. Seguiram-se o **8008** (1972), o
**8080** (1974) e, no mesmo ano, o **Motorola 6800**. Em 1975, o **MOS 6502** custava uma fração dos concorrentes e
foi parar, ele ou suas variantes, no Apple II, no Atari 2600, no Nintendo NES e — como 6510 — no
**Commodore 64** (1982). O **Zilog Z80**
(1976) dominou os computadores CP/M e o MSX.

Esses processadores de 8 bits são parentes próximos do computador deste livro. Eles têm o mesmo esqueleto — um
acumulador, uma ULA, um contador de programa, um registrador de instrução e uma unidade de controle que percorre
passos —, mas com centenas de instruções, endereços de 16 bits (64 KB de memória), pilha, interrupções e vários
registradores. Muitos usavam controle microprogramado ou tabelas lógicas (PLA) para decodificar as instruções, a
mesma função das nossas EEPROMs.

Em 1977, o livro didático *Digital Computer Electronics*, de Albert Paul Malvino, apresentou o **SAP-1** (*Simple As
Possible*), um computador de 8 bits com 16 bytes de memória, criado para ensino: a arquitetura de que este projeto
descende. Em 1978, o **Intel 8086** inaugurou a família x86, que, por compatibilidade, está nos computadores pessoais
até hoje.

## O microcontrolador: um computador num chip

Um microprocessador precisa de memória e de circuitos de entrada e saída externos. Para controlar um forno de
micro-ondas ou uma calculadora, era mais barato colocar **tudo no mesmo chip**: CPU, memória de programa, memória de
dados, temporizadores e pinos de E/S. Assim surgiu o **microcontrolador** — o **TI TMS1000** (1974) é considerado o
primeiro.

| Ano | Microcontrolador | Destaque |
|---|---|---|
| 1974 | TI TMS1000 | 4 bits; calculadoras e brinquedos |
| 1976 | Intel 8048 | usado nos teclados do IBM PC |
| 1980 | Intel 8051 | arquitetura copiada por dezenas de fabricantes, ainda produzida |
| 1976–1990s | PIC (General Instrument, depois Microchip) | simples e barato; muito popular em hobby e indústria |
| 1996 | Atmel AVR | memória Flash regravável; base do Arduino (2005) |
| 2004 | ARM Cortex-M3 | 32 bits de baixo consumo; STM32, RP2040 (Raspberry Pi Pico) e muitos outros |

[[fig microcontrolador | Dentro de um microcontrolador: CPU, memórias e periféricos no mesmo chip. Este computador ocupa 14 placas para fazer o que é uma fração mínima do bloco "CPU". | 92%]]

A diferença prática entre os dois é de propósito: o **microprocessador** é o centro de um sistema maior (memória e
periféricos externos, sistema operacional); o **microcontrolador** é um sistema completo e barato para uma tarefa
dedicada. Hoje há microcontroladores de 32 bits que custam menos que um 74LS245.

## A escalada de complexidade (1985–hoje)

Com mais transistores disponíveis a cada geração, os projetistas passaram a usá-los para executar mais instruções
por segundo, e não só para aumentar o clock:

- **RISC** (*Reduced Instruction Set Computer*, anos 1980: IBM 801, Berkeley RISC, Stanford MIPS, **ARM1** em 1985):
  instruções simples e uniformes, que cabem num ciclo e facilitam o pipeline.
- **Pipeline** (Intel 486, 1989): a execução é dividida em estágios, e várias instruções avançam ao mesmo tempo, como
  numa linha de montagem.
- **Memória cache** no chip: pequenas memórias rápidas que escondem a lentidão da memória principal.
- **Superescalar** (Pentium, 1993): mais de uma instrução iniciada por ciclo.
- **Execução fora de ordem** (Pentium Pro, 1995): o hardware reordena as instruções para aproveitar unidades ociosas,
  mantendo o resultado como se tudo fosse em ordem.
- **Multinúcleo** (2005): quando aumentar o clock ficou caro em energia e calor, os chips passaram a ter vários
  processadores completos.
- **SoC** (*System on a Chip*, smartphones a partir de 2007): CPU, GPU, processador de sinais, rádio, controladores de
  memória e aceleradores de inteligência artificial no mesmo silício.

[[fig lei-de-moore | Número de transistores de processadores marcantes, em escala logarítmica. A linha tracejada dobra a cada dois anos. A faixa vermelha é a ordem de grandeza da lógica deste computador — próxima do Intel 4004. | 92%]]

O [[cap funcionamento]] mostra, lado a lado, o que mudou por dentro: do barramento único do nosso computador a um
núcleo moderno com dezenas de unidades trabalhando em paralelo.

## Por que construir um computador de 1970 hoje

Um processador atual tem dezenas de bilhões de transistores e é impossível de observar por dentro. O Computador de
8 Bits tem algo da ordem de alguns milhares de transistores na lógica, distribuídos em 59 CIs que se podem trocar, medir
e entender um a um. As ideias centrais — programa armazenado, barramento, registradores, ULA, microcódigo, ciclo de
busca e execução — são **as mesmas**. O que este livro ensina sobre o pequeno vale, em escala, para o grande.
