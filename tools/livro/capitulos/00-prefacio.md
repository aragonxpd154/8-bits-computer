%frente
# Prefácio

Um computador de verdade pode ser construído com peças que cabem na palma da mão e custam pouco: algumas
dezenas de circuitos integrados da família 74LS, quatro memórias EEPROM, dois temporizadores 555, LEDs, resistores
e capacitores. Não há microcontrolador escondido, não há processador pronto. Cada bit que passa pelo barramento
acende um LED, cada sinal de controle tem um nome e um fio, e cada decisão do circuito pode ser medida com um
multímetro ou acompanhada a olho, um passo de clock por vez.

Este livro acompanha o **Computador de 8 Bits v3.0**, projeto aberto que eu desenvolvi em 14 placas de circuito
impresso. Ele não é um manual de montagem — esse papel já é cumprido pela documentação do projeto e pelo guia
visual passo a passo. Aqui o objetivo é outro: **explicar por que cada coisa funciona** e **provar com números**
que ela funciona. Por que o resistor de descarga do clock é de 1 kΩ e não de 150 Ω. Quanto tempo dura o pulso que
grava a RAM, e por que esse tempo é suficiente. Quantas entradas cada sinal de controle precisa acionar e se a
EEPROM aguenta. Quantos miliampères o computador inteiro consome e quanto cai de tensão no cabo de 60 cm.
Qual é o caminho mais lento do circuito e qual seria o clock máximo teórico.

A segunda metade do livro é prática: como gravar um programa pelas chaves, como ler cada LED do painel, o que
acontece em cada borda do clock durante uma soma, e como diagnosticar um defeito comparando a placa real com o
emulador. Todas as tabelas de execução e formas de onda foram geradas pelo emulador do projeto usando **os mesmos
arquivos binários** gravados nas EEPROMs — o que você lê aqui é o que o hardware faz.

O texto foi escrito para quem já soldou alguma coisa e sabe o que é um resistor, mas não precisa de formação em
eletrônica digital: os fundamentos (binário, complemento de dois, níveis lógicos TTL, fan-out) são construídos
desde o início, sempre ligados a um ponto concreto do computador.

<p style="text-align:right; font-style:italic; margin-top:1.2em">Marcos Silva dos Santos (MarcosObel)</p>

# Como usar este livro

O livro tem quatro partes e um conjunto de apêndices de consulta:

- **Parte I — Fundamentos.** Uma breve história da computação (das válvulas aos microprocessadores, microcontroladores
  e SoCs), como funciona um computador (modelo de von Neumann, pipeline, cache), números binários e complemento de
  dois, portas lógicas, álgebra booleana e mapas de Karnaugh, a família lógica 74LS (níveis, correntes, margens de
  ruído, saídas três estados, desacoplamento) e a arquitetura do computador: barramento, registradores, microcódigo e
  o ciclo de busca e execução.
- **Parte II — O circuito, placa a placa.** Cada uma das 14 placas é explicada a partir do esquema real, com os
  cálculos de projeto: temporizadores, constantes RC, correntes de LED, cargas de cada sinal, conteúdo das EEPROMs,
  temporização e caminho crítico.
- **Parte III — Construção.** Fabricação, soldagem, montagem na base, os 58 cabos, gravação das EEPROMs e a subida
  do sistema por etapas, com as medidas esperadas em cada uma.
- **Parte IV — Operação.** O painel, a programação pelas chaves DIP, a execução ciclo a ciclo, os programas de
  exemplo, o montador e o emulador, o diagnóstico de defeitos e os caminhos de expansão.

Se o computador já está montado e você quer apenas usá-lo, comece pelo [[cap painel]] (O painel de controle) e
volte aos capítulos teóricos quando um LED fizer algo que você não esperava.

## Convenções {.sem-num}

- **Sinais ativos em nível baixo** levam uma barra antes do nome: `/ACI`, `/RMO`. No esquema elétrico eles aparecem
  com um traço em cima. "Ativar `/ACI`" significa colocá-lo em 0 V.
- **Números**: decimal sem marca (42), hexadecimal com o sufixo *h* ou o prefixo `0x` (2Ah, `0x2A`) e binário com
  o sufixo *b* ou separado em grupos de 4 bits (0010 1010b). O bit 0 é sempre o menos significativo, à direita.
- **Valores de folha de dados**: quando um cálculo usa um valor de catálogo, o texto diz se é típico (*típ.*) ou
  garantido (*mín.*/*máx.*). Projetar com os valores garantidos é o que faz um circuito funcionar com qualquer
  peça comprada em qualquer loja.
- Quadros em azul (**Cálculo**) trazem contas completas; em verde (**Nota**), observações; em vermelho
  (**Atenção**), o que pode danificar peças ou causar defeitos difíceis de achar; em amarelo (**Na prática**), dicas
  de bancada.
- Nomes de arquivos do projeto aparecem em `fonte fixa` e são relativos à pasta do repositório.
