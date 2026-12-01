# O painel de controle {#painel}

<p class="resumo">Neste capítulo: onde fica e para que serve cada chave e botão, o significado de cada grupo de LEDs, e
como ler o estado completo do computador num relance.</p>

## Controles

O computador não tem um painel único: cada controle fica na placa a que pertence. São seis lugares:

| Placa | Controle | Função |
|---|---|---|
| Backplane | SW1 LIGA/DESLIGA | alimentação geral |
| Reset | botão RESET | zera PC, MAR, IR, A, B, OUT e o contador de passos (também acontece sozinho ao ligar) |
| Clock | chave AUTO / MANUAL | clock automático ou passo a passo |
| Clock | botão PASSO | um pulso de clock por toque (em MANUAL) |
| Clock | potenciômetro VELOCIDADE (RV1) | ≈0,72 Hz a ≈141 Hz (em AUTO) |
| RAM | chave PROG / RUN | PROG (LED vermelho): você grava pelas chaves · RUN (LED verde): o computador usa a RAM |
| RAM | chaves END (DIP de 4) | endereço a gravar ou ler: chaves 4 3 2 1 = A3 A2 A1 A0 |
| RAM | chaves DADO (DIP de 8) | byte a gravar: chaves 8 … 1 = D7 … D0 |
| RAM | botão GRAVAR | grava o DADO no END (só em PROG) |
| Display | chave SEM SINAL / COM SINAL | mostra 0…255 ou −128…127 |

<div class="nota" markdown="1">
Nota — chave LIGADA = 1

Nas duas chaves DIP da RAM, **chave ligada = bit 1** e a **chave 1 é o bit 0**, à direita. A posição "ON" impressa no
corpo da chave DIP é a posição ligada. Um byte se lê nas chaves da esquerda para a direita, do bit 7 ao bit 0 — a
mesma ordem em que se escreve o número em binário.
</div>

[[fig docs/imagens/3d/ram-mar-memoria.png | A placa da RAM: chaves END e DADO, botão GRAVAR, chave PROG/RUN com seus LEDs, LEDs amarelos de endereço e LEDs verdes de conteúdo. | 82%]]

## Os LEDs

São 95 LEDs, mais o display. Agrupados pelo que mostram:

| Placa | LEDs | Mostram | Leitura |
|---|---|---|---|
| Backplane | 1 verde | 5 V presente | — |
| Backplane | 8 vermelhos | barramento D7…D0 | o valor que está passando **agora** entre as placas |
| Clock | 1 | CLK | pisca com o clock (fraco se for azul; ver [[cap clock]]) |
| Reset | 1 vermelho | reset ativo | aceso durante o reset |
| Passos | 3 amarelos | T2 T1 T0 em binário | o endereço de passo que vai às EEPROMs |
| Passos | 5 | T0 … T4 | um LED por passo: o passo atual |
| PC | 4 | P3…P0 | endereço da **próxima** instrução |
| RAM | 4 amarelos | endereço RA3…RA0 | MAR (em RUN) ou chaves END (em PROG) |
| RAM | 8 verdes | conteúdo da RAM | o byte guardado no endereço mostrado pelos amarelos |
| RAM | vermelho / verde | PROG / RUN | o modo da RAM |
| IR | 8 | I7…I4 · I3…I0 | opcode · operando da instrução atual |
| Palavra de Controle | 18 azuis | sinais de controle | **aceso = sinal ativo**, inclusive nos sinais com barra |
| Registrador A | 8 | A7…A0 | o acumulador |
| Registrador B | 8 | B7…B0 | o segundo operando |
| ULA | 8 | R7…R0 | o resultado que a ULA está calculando **agora** |
| OUT | 8 | O7…O0 | o valor mostrado no display, em binário |
| Display | 4 dígitos | OUT em decimal | — |

## Lendo o computador num relance

Com o clock em MANUAL, o computador pode ficar parado em qualquer passo indefinidamente, e os LEDs contam tudo:

1. **Em que instrução estou?** IR: os 4 LEDs da esquerda são o opcode. Os 4 da direita, o operando.
2. **Em que passo?** Os 5 LEDs de passo.
3. **O que vai acontecer no próximo toque de PASSO?** A Palavra de Controle: os LEDs acesos são as transferências
   que serão feitas na borda de subida. Sem essa placa, consulte a tabela de microcódigo do [[cap ap-micro]] com o
   opcode e o passo.
4. **Que valor vai ser transferido?** O barramento (LEDs vermelhos do backplane).
5. **Para onde?** O registrador cujo sinal "in" está aceso na Palavra de Controle.

[[fig docs/imagens/3d/cw-palavra-de-controle.png | A Palavra de Controle: 18 LEDs azuis com o nome de cada sinal na serigrafia. Num passo vazio, todos apagados. | 76%]]

<div class="pratica" markdown="1">
Na prática — o que os LEDs mostram em MANUAL

Em repouso no modo MANUAL, o CLK está em 0 e o computador está **no meio** de um passo: os sinais desse passo já
estão ativos e o valor já está no barramento, mas a transferência só acontece no próximo toque. Ou seja, o painel
mostra a **pergunta** ("vou copiar 42 do barramento para A") e o toque executa a **resposta**. Depois do toque, o
registrador de destino mostra o novo valor e o contador de passos já avançou para o passo seguinte.
</div>
