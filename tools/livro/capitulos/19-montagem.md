# Montagem na base e cabeamento {#montagem}

<p class="resumo">Neste capítulo: a base de madeira com tampa de acrílico, a posição de cada placa, os 58 cabos de 4
vias (44 para o backplane e 14 diretos entre placas), o comprimento de cada um, como passá-los por baixo das placas
com abraçadeiras e a regra do cabo reto.</p>

## A base

O computador final fica sobre uma base de MDF ou madeira de **65 × 56 cm** (18 mm), com as 14 placas presas por
espaçadores M3 de **25 mm** — altura suficiente para que os cabos passem por baixo delas. Uma tampa de acrílico
transparente de 4–5 mm, apoiada em seis colunas de alumínio, protege o conjunto sem esconder os LEDs.

[[fig docs/imagens/montagem/montagem-vista-de-cima.png | Vista de cima da montagem: o backplane ao centro, as placas de controle e memória de um lado e as de cálculo e saída do outro. | 86%]]

O arranjo segue o fluxo dos sinais: o backplane no centro, a coluna de controle (Clock, Reset, Passos, PC, RAM, IR,
Decodificador e Palavra de Controle) de um lado e a coluna de dados (A, ULA, B, OUT e Display) do outro. Com isso, os
cabos diretos (IR → Decodificador, Passos → Decodificador, A → ULA, B → ULA, OUT → Display) ficam curtos, e os cabos
para o backplane saem em leque.

[[fig docs/imagens/guia/06-base-e-cabos.png | Base, espaçadores de 25 mm e cabos presos por abraçadeiras por baixo das placas. | 96%]]

## A regra do cabo reto

Todo cabo do projeto liga **pino 1 a pino 1**. Isso só é possível porque cada conector de um módulo tem exatamente a
mesma pinagem impressa que o conector correspondente no backplane ou na outra placa. Não existe cabo cruzado. Antes
de encaixar, confira o pad quadrado (pino 1) dos dois lados.

[[fig docs/imagens/guia/07-cabo-reto.png | O cabo reto: pino 1 com pino 1. Uma marca de caneta no fio do pino 1 evita erros. | 96%]]

<div class="pratica" markdown="1">
Na prática — prendendo os cabos

Passe os cabos por baixo das placas e prenda-os à base com **abraçadeiras de nylon (enforca-gato) de 100 mm em bases
adesivas de 20 × 20 mm**, a cada 10–15 cm. Deixe uma folga de 3–5 cm perto de cada conector, para poder desencaixar
o cabo sem tirar a placa. Agrupe os cabos de alimentação separados dos de sinal sempre que possível; o caminho
paralelo longo entre um cabo de clock e um de dados é a principal fonte de diafonia.
</div>

## Os 58 cabos

A tabela abaixo foi gerada a partir da mesma descrição das placas usada no desenho dos circuitos impressos e inclui
o comprimento de cada cabo, medido no modelo 3D da montagem final (com folga). Os cabos marcados como **cabo direto**
ligam duas placas sem passar pelo backplane.

{{cabos}}

### Sem a Palavra de Controle

A Palavra de Controle é opcional. Sem ela, os cinco cabos do Decodificador (J5…J9) vão direto aos conectores
CD_A…CD_E do backplane, e o conector de alimentação do Decodificador (J1) vai ao P_CD. São 52 cabos em vez de 58, e
o backplane é exatamente o mesmo nos dois casos.

### Pinos que mudam de nome de propósito

| Onde | Por quê |
|---|---|
| Registrador B, conector CONTROLE, pino 4 | `/BRO` fica fixo em +5 V no backplane (o B nunca escreve) |
| RAM, conector CONTROLE2, pinos 1, 2 e 4 | /WE, /CLK e RUN são pontos de teste; não vão ao backplane |
| ULA, conector CTRL2, pino 2 | CARRY, reservado para a placa de *flags* |
| IR J5 → Decodificador J3 | I7…I4 no IR, OP3…OP0 no Decodificador: mesmo sinal, nomes diferentes |

## Ordem de ligação

Ligue os cabos na mesma ordem da subida do sistema (próximo capítulo), testando a cada etapa: alimentação de todas as
placas; Clock; Reset e Passos; PC; RAM; IR e Decodificador; A, B, ULA, OUT e Display. Um defeito encontrado com três
placas ligadas leva minutos para achar; com catorze, horas.
