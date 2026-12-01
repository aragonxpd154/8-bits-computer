# Reset e contador de passos {#reset}

<p class="resumo">Neste capítulo: o reset por botão e o reset automático ao ligar (constante RC e Schmitt trigger),
a geração de RST e /RST, o contador de passos T0…T4 com o 74LS161 e o 74LS138, e o reinício do contador no passo 5 —
um pulso de algumas dezenas de nanossegundos cuja duração é calculada aqui.</p>

## A placa de Reset

Um computador precisa começar de um estado conhecido. A placa de Reset gera três sinais:

- **RST** (ativo em 1): zera os registradores 74LS173 — MAR, IR, A, B e OUT;
- **/RST** (ativo em 0): zera o contador de programa (o 74LS161 tem *clear* ativo em 0);
- **/STEPCLR** (ativo em 0): zera o contador de passos, tanto no reset quanto ao final de cada instrução.

Tudo é feito com um único CI, o 74LS132, que tem quatro portas NAND com entrada Schmitt trigger.

[[fig docs/imagens/placas-funcionamento/reset-circuito.png | Diagrama de funcionamento do Reset. O mesmo capacitor serve ao botão e ao reset automático; a última porta combina o reset com o fim de instrução (/Y5). | 92%]]

### O circuito

| Porta 74LS132 | Entradas | Saída | Função |
|---|---|---|---|
| 4 (12,13 → 11) | /BTN, /BTN | RST | inversor: RST = NOT /BTN |
| 3 (9,10 → 8) | RST, RST | /RST | inversor: /RST = NOT RST |
| 1 (1,2 → 3) | /RST, /Y5 | SC | SC = NOT(/RST · /Y5) = RST + Y5 |
| 2 (4,5 → 6) | SC, SC | /STEPCLR | inversor: /STEPCLR = NOT SC |

[[fig reset-portas | O circuito de Reset em portas: o mesmo 74LS132 gera RST, /RST e /STEPCLR. O símbolo de histerese dentro das portas indica entrada Schmitt trigger. | 94%]]

O nó **/BTN** tem um pull-up de 10 kΩ (R1) para o +5 V, o botão RESET para o GND e o capacitor C1 (10 µF) para o
GND. Com o botão solto e C1 carregado, /BTN = 1 e RST = 0. Apertar o botão descarrega C1 instantaneamente e leva
/BTN a 0: RST = 1.

A expressão da porta 1 mostra a dupla função de /STEPCLR: o contador de passos é zerado **quando há reset ou quando
o contador chega ao passo 5** (Y5).

$$ \overline{STEPCLR} = \overline{RST + Y5} $$

### O reset automático ao ligar

Quando a fonte é ligada, C1 está descarregado: /BTN começa em 0 e o computador nasce em reset. C1 carrega por R1 com
constante de tempo:

$$ τ = R_1·C_1 = 10\ kΩ × 10\ µF = 100\ ms $$

O reset termina quando /BTN passa do limiar superior do Schmitt trigger, V<sub>T+</sub> ≈ 1,6–1,7 V:

$$ t_{reset} = −τ·\ln\left(1 − \frac{V_{T+}}{V_{CC}}\right) = −100\ ms × \ln\left(1 − \frac{1,6}{5}\right) ≈ 39\ ms $$

[[fig reset-rc | Carga de C1 ao ligar. O reset fica ativo até a tensão passar de V<sub>T+</sub>, cerca de 39 ms depois. A histerese (V<sub>T−</sub> ≈ 0,8–0,9 V) impede que ruído durante a subida lenta gere pulsos. | 86%]]

<div class="calc" markdown="1">
Cálculo — o efeito da corrente de entrada

Na conta acima, só R1 carrega C1. Na verdade as duas entradas do 74LS132 ligadas a /BTN também empurram corrente
para fora enquanto estão em nível baixo (até 0,4 mA cada). No começo da carga:

$$ I_{carga} = \frac{5\ V}{10\ kΩ} + 2 × 0,4\ mA ≈ 1,3\ mA $$

A carga começa mais de duas vezes mais rápida, e a corrente das entradas diminui à medida que a tensão sobe. O
reset real fica entre ≈20 e 40 ms, dependendo do fabricante do 74LS132. Mesmo no menor valor, isso é muito mais que o
necessário: a fonte e o 556 se estabilizam em poucos milissegundos, e o 74LS161 precisa de apenas 20 ns de *clear*.
</div>

### Por que o 74LS132 (e não o 74LS00)

A tensão em C1 sobe devagar — leva dezenas de milissegundos para atravessar a região proibida de 0,8 V a 2,0 V. Uma
porta comum com limiar único (≈1,4 V) passaria esse tempo todo "decidindo", e qualquer ruído na alimentação faria a
saída oscilar, gerando vários resets curtos seguidos. O Schmitt trigger só muda a saída uma vez. O 74LS00 tem a
mesma pinagem e funciona no lugar, mas é a opção menos robusta.

### O LED de reset

O LED1 vermelho vai do +5 V, por R3 (1 kΩ), até a saída /RST: acende enquanto o reset está ativo.

$$ I = \frac{5 − 1,9 − 0,35}{1\ kΩ} ≈ 2,8\ mA $$

<div class="nota" markdown="1">
Nota — o botão descarrega um capacitor de 10 µF

Apertar RESET curto-circuita C1, que estava em 5 V. O pico de corrente é limitado só pela resistência do contato e
das trilhas, mas a energia é pequena (½·C·V² = ½ × 10 µF × 25 = 125 µJ) e os botões táteis suportam isso por
centenas de milhares de acionamentos. Quem quiser poupar o contato pode soldar um resistor de 100 Ω em série com o
botão: o reset continua instantâneo (τ<sub>descarga</sub> = 1 ms).
</div>

{{conectores:RESET}}

{{bom:RESET}}

## O contador de passos

A placa do contador de passos (*Fetch/Execute*) diz ao Decodificador de Controle em qual passo da instrução o
computador está. Ela tem dois CIs:

- **U1, 74LS161**: contador binário síncrono de 4 bits. Conta as bordas de subida do **/CLK** (ou seja, as bordas
  de descida do CLK). Usa só as saídas Q<sub>A</sub>, Q<sub>B</sub>, Q<sub>C</sub> (T0, T1, T2), que vão para as
  EEPROMs como os bits de endereço A0, A1, A2. As entradas de contagem (ENP, ENT) e de carga (/LOAD) estão em +5 V e
  as entradas de dados A–D no GND.
- **U2, 74LS138**: decodificador de 3 para 8. Recebe T2 T1 T0 e coloca **uma** das saídas /Y0…/Y7 em 0. As saídas
  /Y0…/Y4 acendem os LEDs dos passos; /Y5 vai para a placa de Reset.

[[fig docs/imagens/placas-funcionamento/fetch-contador-passos.png | Contador de passos: o 74LS161 conta as descidas do clock, o 74LS138 mostra o passo atual e, ao chegar a 5, zera o contador pela placa de Reset. | 92%]]

### O reinício no passo 5

Depois de T4, a próxima borda de /CLK leva o contador para 5 (101b). O 74LS138 coloca /Y5 em 0, a placa de Reset
coloca /STEPCLR em 0, e o *clear* **assíncrono** do 74LS161 zera o contador imediatamente, sem esperar outra borda.
O estado 5 existe só durante o tempo que esse laço leva para se fechar e reabrir.

<div class="calc" markdown="1">
Cálculo — quanto dura o passo 5

Do estado 5 ao contador em 0 (o laço "fecha"): 74LS138 (A → /Y5) + 74LS132 (porta 1) + 74LS132 (porta 2) +
74LS161 (/CLR → Q):

$$ t_{5} ≈ 22 + 15 + 15 + 22 ≈ 74\ ns\ (típ.) $$

O pulso em /STEPCLR dura o caminho de volta: o contador zera (22 ns), /Y5 volta a 1 (22 ns) e as duas portas
devolvem /STEPCLR a 1 (15 + 15 ns) — também ≈74 ns. O 74LS161 exige no mínimo 20 ns de *clear*: a folga é de mais
de 3 vezes, e o laço se autorregula, porque o pulso dura exatamente o tempo que o contador leva para zerar e ser
"percebido" como zerado.

Esses 74 ns acontecem logo depois da borda de descida do CLK, quando nenhum registrador está copiando nada. As
EEPROMs chegam a "ver" o endereço do passo 5, mas, com tempo de acesso de 150 ns, quase sempre nem mudam a saída; e
mesmo que mudassem, o passo 5 de toda instrução é vazio (todos os sinais inativos). É uma corrida inofensiva.
</div>

Como o reinício é sempre no 5, **toda instrução dura 5 ciclos de clock**, mesmo as que só usam três passos (LDI,
JMP, OUT). Os passos excedentes são vazios. Um contador mais esperto — que zerasse assim que a instrução terminasse —
economizaria até 40 % do tempo; o [[cap expansoes]] mostra como fazer isso usando a saída livre E0_4 do
microcódigo.

### Os LEDs dos passos

Dois conjuntos de LEDs, com lógicas opostas:

| LEDs | Ligação | Acende quando | Corrente |
|---|---|---|---|
| T2 T1 T0 (amarelos) | saída do 74LS161 → LED → 330 Ω → GND | o bit está em 1 | (3,3 − 2,0) / 330 ≈ 4 mA |
| T0…T4 (um por passo) | +5 V → 470 Ω → LED → saída /Yn do 74LS138 | o passo está ativo | (5 − 2,0 − 0,35) / 470 ≈ 5,6 mA |

Os três primeiros mostram o passo em binário, que é o que chega às EEPROMs; os cinco seguintes mostram o mesmo passo
"por extenso", um LED por passo, que é muito mais fácil de ler durante a execução.

{{conectores:FETCH}}

{{bom:FETCH}}
