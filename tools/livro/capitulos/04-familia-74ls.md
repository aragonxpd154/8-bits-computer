# A família 74LS por dentro {#ttl}

<p class="resumo">Neste capítulo: o que significam 0 e 1 em volts, margens de ruído, quanta corrente uma entrada pede e
uma saída entrega, quantas entradas uma saída aguenta (fan-out), saídas três estados e barramento, entradas
flutuando, resistores de pull-up e pull-down, LEDs em saídas lógicas, Schmitt trigger, desacoplamento e os tempos
de propagação. Cada conceito é ligado ao ponto do computador em que ele decide se o circuito funciona.</p>

## TTL e a série 74LS

**TTL** (*Transistor-Transistor Logic*) é uma família de circuitos lógicos construída com transistores bipolares,
lançada nos anos 1960 e padronizada na série **74xx**. A variante **74LS** (*Low-power Schottky*) usa diodos Schottky
para impedir que os transistores saturem profundamente, o que os deixa mais rápidos, e resistores internos maiores,
o que reduz o consumo para cerca de um quinto da TTL original. Uma porta 74LS00 atrasa cerca de 10 ns e consome
cerca de 0,4 mA por porta.

O número depois de "74LS" identifica a função e, junto com o encapsulamento, a pinagem — um 74LS00 de qualquer
fabricante tem quatro portas NAND nos mesmos pinos. Os circuitos deste computador são todos desse catálogo
padronizado, mais dois "estrangeiros": a **AT28C16** (memória EEPROM CMOS com entradas e saídas compatíveis com TTL)
e o **NE555/NE556** (temporizador analógico). A placa opcional da Palavra de Controle usa **74HCT541**, da família
CMOS HCT, cujas entradas aceitam níveis TTL.

## O que é "0" e o que é "1"

Uma porta lógica não produz exatamente 0 V e 5 V, e não precisa receber exatamente 0 V e 5 V. A folha de dados
define **faixas**: o que a saída garante entregar e o que a entrada garante entender.

| Parâmetro | Significado | 74LS (garantido) | Típico |
|---|---|---|---|
| V<sub>OH</sub> | tensão de saída em nível 1 | ≥ 2,7 V (com 0,4 mA) | 3,4 V |
| V<sub>OL</sub> | tensão de saída em nível 0 | ≤ 0,5 V (com 8 mA) · ≤ 0,4 V (com 4 mA) | 0,25–0,35 V |
| V<sub>IH</sub> | menor tensão que a entrada entende como 1 | 2,0 V | — |
| V<sub>IL</sub> | maior tensão que a entrada entende como 0 | 0,8 V | — |
| entre 0,8 e 2,0 V | região proibida: comportamento indefinido | — | limiar real ≈ 1,3–1,4 V |

[[fig niveis-ttl | Níveis lógicos da família 74LS. As faixas garantidas de saída ficam dentro das faixas aceitas pela entrada; a distância entre elas é a margem de ruído. | 82%]]

### Margens de ruído

A diferença entre o pior nível que uma saída produz e o pior nível que uma entrada ainda aceita é a **margem de
ruído**: quanto de interferência (ruído de alimentação, acoplamento entre fios, queda em cabo) o sinal suporta sem
mudar de valor.

$$ NM_H = V_{OH,mín} − V_{IH,mín} = 2,7 − 2,0 = 0,7\ V $$

$$ NM_L = V_{IL,máx} − V_{OL,máx} = 0,8 − 0,5 = 0,3\ V $$

A margem em nível baixo, 0,3 V, é pequena — e é ela que limita o comprimento dos cabos de sinal e exige atenção ao
terra. Quando uma saída em nível 0 drena corrente através de um cabo de terra comprido, a queda nesse terra se soma
ao V<sub>OL</sub>. É por isso que **cada placa recebe dois fios de GND** no seu conector de alimentação e que os
cabos de 4 vias foram mantidos curtos (30 a 80 cm). O [[cap backplane]] calcula essas quedas.

## Correntes de entrada e saída

Uma entrada 74LS não é uma "chave ideal" que não consome nada. Internamente, ela é o emissor de um transistor (ou um
diodo Schottky) ligado ao +5 V por um resistor de cerca de 20 kΩ. Quando a entrada está em 0, **essa corrente sai
da entrada** e precisa ser absorvida por quem a está puxando para baixo:

| Parâmetro | Significado | 74LS típico |
|---|---|---|
| I<sub>IL</sub> | corrente que **sai** da entrada em nível 0 | −0,4 mA (máx.) |
| I<sub>IH</sub> | corrente que **entra** na entrada em nível 1 | 20 µA (máx.) |
| I<sub>OL</sub> | corrente que uma saída em 0 consegue absorver mantendo V<sub>OL</sub> ≤ 0,5 V | 8 mA (portas) · 24 mA (74LS245) |
| I<sub>OH</sub> | corrente que uma saída em 1 garante fornecer mantendo V<sub>OH</sub> ≥ 2,7 V | 0,4 mA (portas) · 2,6 mA (74LS173) · 3 mA (74LS245) |

Repare na assimetria: a entrada pede **20 vezes mais corrente em nível 0** do que em nível 1. O nível 0 é o "caro"
da família TTL, e é ele que define quantas entradas uma saída consegue comandar.

### Fan-out

O **fan-out** é o número de entradas que uma saída consegue acionar respeitando os níveis garantidos. Ele é calculado
nos dois níveis, e vale o menor:

$$ FO_L = \frac{I_{OL}}{|I_{IL}|} = \frac{8\ mA}{0,4\ mA} = 20 \qquad FO_H = \frac{I_{OH}}{I_{IH}} = \frac{0,4\ mA}{20\ µA} = 20 $$

Uma porta 74LS comanda até 20 entradas 74LS. Parece muito, e para portas é. O problema aparece quando a saída não é
uma porta 74LS, e sim a saída de uma **EEPROM**:

<div class="calc" markdown="1">
Cálculo — quantas entradas a EEPROM do microcódigo consegue comandar

A AT28C16 garante V<sub>OL</sub> ≤ 0,45 V absorvendo **I<sub>OL</sub> = 2,1 mA**. Cada entrada 74LS em nível 0
entrega até 0,4 mA. Então:

$$ FO_L = \frac{2,1\ mA}{0,4\ mA} = 5,25 \ \Rightarrow\ \text{no máximo 5 entradas 74LS} $$

O sinal `/ACI` vai aos pinos 9 e 10 dos dois 74LS173 do registrador A: 4 entradas, 1,6 mA — dentro do limite.
Já o sinal **SUB**, no projeto anterior, ia direto às 8 portas XOR que invertem B e ao carry de entrada do somador:
9 entradas, até 3,6 mA, **71 % acima** do que a EEPROM garante. O nível 0 subiria acima de 0,45 V e a margem de
ruído baixa, que já é de 0,3 V, praticamente desapareceria. A v3.0 resolveu isso com o 74LS04 (U18) na ULA: SUB e
NOT entram numa única porta (0,4 mA) e a saída do 74LS04, que aguenta 8 mA, aciona as 9 entradas.
</div>

A tabela de sinais do [[cap ap-sinais]] lista, para cada sinal de controle, quantas entradas ele aciona. Nenhum sinal
vindo das EEPROMs passa de 4 cargas 74LS.

## Saídas totem-pole, três estados e o barramento

A saída comum de uma porta 74LS é do tipo **totem-pole**: dois transistores empilhados, um que puxa para +5 V e um
que puxa para GND. Um deles está sempre conduzindo. Ligar duas saídas totem-pole no mesmo fio é um curto-circuito
quando elas discordam — uma tentando subir, a outra tentando descer.

Um barramento, porém, é exatamente isso: vários circuitos que precisam escrever no mesmo fio, em momentos
diferentes. A solução é a saída **três estados** (*tri-state*): além de 0 e 1, ela tem um terceiro estado, **alta
impedância** (Z), em que os dois transistores ficam desligados e a saída "se desconecta" do fio. No computador, todo
circuito que escreve no barramento passa por um **74LS245**, um transceptor de 8 bits cuja entrada `/OE` (pino 19)
liga as saídas quando está em 0 e as deixa em Z quando está em 1.

| Placa | Quem escreve | Sinal que habilita | Valor no barramento |
|---|---|---|---|
| Contador de Programa | 74LS245 (U2) | `/PCO` = 0 | 0000 PPPP (nibble alto em 0) |
| RAM | 74LS245 (U5) | `/RMO` = 0 | conteúdo de RAM[MAR] |
| Registrador de Instrução | 74LS245 (U3) | `/IRO` = 0 | 0000 + operando (nibble baixo do IR) |
| Registrador A | 74LS245 (U3) | `/ACO` = 0 | valor de A |
| ULA | 74LS245 (U17) | `/ALUO` = 0 | resultado da operação |
| Registrador B | 74LS245 (U3) | `/BRO`, fixo em 1 no backplane | nunca escreve |

A regra de ouro do barramento é: **no máximo um `/xxO` ativo por vez**. O microcódigo garante isso, e o emulador
verifica em cada ciclo de cada programa de teste.

<div class="atencao" markdown="1">
Atenção — o que acontece quando dois escrevem ao mesmo tempo

Se a RAM coloca 1 num bit e o registrador A coloca 0 no mesmo bit, a saída do 74LS245 em 1 entra em curto com a
outra em 0. A corrente fica limitada só pela resistência interna dos transistores — a folha de dados do 74LS245
especifica corrente de curto de 40 a 225 mA por saída. Com vários bits discordando, são centenas de miliampères: os
CIs esquentam, a tensão da placa cai e o valor lido no barramento vira lixo. Esse era exatamente o defeito do
microcódigo antigo, que deixava os sinais ativos em 0 em 0 nos passos vazios (veja o [[cap decodificador]]).
</div>

### Carga do barramento

Cada linha do barramento tem, ao mesmo tempo, os leitores (entradas de 74LS173, 74LS161 e 74LS157) e os 74LS245
desligados de quem não está escrevendo, além do LED do backplane.

<div class="calc" markdown="1">
Cálculo — corrente na linha D0 do barramento

Leitores de D0: MAR, RAM (74LS157), IR, A, B, OUT e PC — 7 entradas 74LS. Transceptores desligados: 5 dos 6
74LS245 ligados ao barramento (o sexto é quem está escrevendo; o do registrador B nunca escreve), cada um com fuga de até 0,2 mA em nível 0 e 20 µA em nível 1. LED
vermelho do backplane com 1 kΩ ao GND.

Nível 0: 7 × 0,4 + 5 × 0,2 = **3,8 mA** que o 74LS245 escritor precisa absorver. Ele aguenta 24 mA.

Nível 1: 7 × 0,02 + 5 × 0,02 ≈ 0,24 mA nas entradas + (3,4 − 1,8) V / 1 kΩ ≈ 1,6 mA no LED ≈ **1,8 mA**. O
74LS245 garante 3 mA com V<sub>OH</sub> ≥ 2,4 V.

Folga de 6,3 × no nível 0 e de 1,7 × no nível 1 — o barramento tem margem para mais leitores.
</div>

## Entradas desligadas, pull-up e pull-down

Uma entrada 74LS **desconectada é lida como nível 1**: a corrente interna não tem para onde ir e a entrada sobe
para cerca de 1,5 V, acima do limiar. Mas "lida como 1" não é "é 1": um fio solto é uma antena, e um pulso de ruído
pode levá-la a 0 por alguns nanossegundos — o suficiente para disparar um contador. Por isso **toda entrada não usada
deve ser ligada a +5 V ou a GND**. Na v3.0, as entradas de carga paralela do 74LS161 do contador de passos, as
metades não usadas do 74LS139 do display e do 74LS157 da RAM foram aterradas pelo mesmo motivo.

Quando uma entrada precisa ser levada a um nível por uma chave, usa-se um resistor. O cálculo é diferente para
cada caso, por causa da assimetria das correntes:

<div class="calc" markdown="1">
Cálculo — o resistor de pull-down das chaves DIP

Com a chave aberta, o resistor ao GND precisa manter a entrada abaixo de V<sub>IL</sub> = 0,8 V, mesmo com a entrada
empurrando 0,4 mA para fora:

$$ R_{máx} = \frac{V_{IL}}{|I_{IL}|} = \frac{0,8\ V}{0,4\ mA} = 2\ kΩ $$

As redes resistivas RN1 e RN2 da RAM são de **1 kΩ**: a entrada fica em no máximo 0,4 × 1 = 0,4 V, com 0,4 V de
margem. Com a chave fechada, a entrada vai a 5 V e cada chave consome 5 V / 1 kΩ = 5 mA — com as 12 chaves ligadas,
60 mA, um custo aceitável.

O projeto anterior usava **10 kΩ** ao GND no botão de reset: 0,4 mA × 10 kΩ = 4 V, muito acima de 2,0 V. A entrada
ficava permanentemente em nível 1 e o reset, permanentemente ativo. A v3.0 inverteu a lógica: o botão liga a
entrada ao GND e o resistor de 10 kΩ vai ao +5 V (pull-up), caso em que a corrente da entrada é só 20 µA e a queda
no resistor é de 0,2 V.
</div>

Regra prática: **pull-up de 1 kΩ a 10 kΩ** é seguro para 74LS; **pull-down precisa ser ≤ 2 kΩ** (na prática 1 kΩ ou
menos). Entradas CMOS, como as da EEPROM e do 74HCT541, pedem só alguns microampères nos dois níveis e aceitam
resistores de 10 kΩ para qualquer lado — é por isso que os pull-downs de CF e ZF no Decodificador de Controle
(entradas A7 e A8 da EEPROM) são de 10 kΩ.

## LEDs em saídas lógicas

O computador tem 95 LEDs (mais os 32 segmentos do display), quase todos ligados diretamente em saídas lógicas com um resistor em série até o
GND: o LED acende quando a saída vai a 1. A corrente não é fácil de calcular "de cabeça", porque a tensão de saída de
um 74LS em nível 1 **cai à medida que a corrente aumenta** — a saída se comporta como uma fonte de cerca de 3,6 V com
uma resistência interna de algumas dezenas de ohms. O ponto de operação é o cruzamento entre a curva da saída e a
reta de carga do LED:

$$ V_{saída}(I) = V_F + I · R $$

[[fig led-saida-ls | Reta de carga de um LED numa saída 74LS em nível 1. Com LED verde e 470 Ω, a corrente fica em ≈2,5 mA e a saída em ≈3,2 V; com LED vermelho e 1 kΩ, ≈1,5 mA e ≈3,4 V. | 86%]]

Duas conclusões importantes:

1. **O nível lógico continua válido.** A saída a 3,2 V está 1,2 V acima do mínimo de 2,0 V que as outras entradas
   precisam. O LED "rouba" corrente, mas não estraga o sinal.
2. **Passa do valor garantido, mas não do real.** A folha de dados de uma porta 74LS garante apenas 0,4 mA em
   nível 1; 2,5 mA é uma corrente que todas as saídas 74LS fornecem na prática (a corrente de curto-circuito é de 20 a
   100 mA), mas sem garantia de V<sub>OH</sub> ≥ 2,7 V. Para quem quiser projetar dentro da folha de dados, basta
   usar LEDs de alto brilho com resistores de 2,2 kΩ a 4,7 kΩ (≈0,3–0,6 mA, ainda bem visíveis).

O 74LS173 dos registradores e o 74LS245 têm saídas mais fortes (2,6 mA e 3 mA garantidos), e neles o LED com 470 Ω
está dentro da especificação.

### LED que acende em nível 0

Quando o sinal é ativo em 0 — os passos T0…T4 na saída do 74LS138, ou os sinais com barra na Palavra de Controle —,
o LED é ligado ao contrário: do +5 V, por um resistor, até a saída. Ele acende quando a saída vai a 0, que é quando
o sinal está ativo. Nesse sentido a saída 74LS é forte (8 mA garantidos):

$$ I = \frac{5\ V − V_F − V_{OL}}{R} = \frac{5 − 2,0 − 0,35}{470\ Ω} ≈ 5,6\ mA $$

### LED azul em saída 74LS

O LED azul (ou branco) tem V<sub>F</sub> ≈ 2,9–3,2 V. Numa saída 74LS que entrega ≈3,4 V, sobra muito pouca tensão
para o resistor, e o LED fica fraco ou nem acende. Por isso os 18 LEDs azuis da Palavra de Controle são acionados
por 74HCT541, cuja saída CMOS vai a quase 5 V. No Clock, o LED1 que pisca com o CLK é especificado como azul na
lista de materiais e está ligado ao 74LS04: ele funciona, mas com brilho reduzido. **Recomenda-se montar ali um LED
verde ou vermelho**, que acende normalmente com o mesmo resistor de 470 Ω.

## Schmitt trigger

Uma entrada comum decide entre 0 e 1 num único limiar (≈1,4 V). Se o sinal sobe devagar — como a tensão de um
capacitor carregando — ou tem ruído, ele cruza o limiar várias vezes e a saída oscila. Uma entrada **Schmitt
trigger** tem **dois limiares**: só muda para 1 quando a tensão passa de V<sub>T+</sub> (≈1,7 V no 74LS132) e só
volta a 0 quando cai abaixo de V<sub>T−</sub> (≈0,9 V). A diferença, ≈0,8 V, é a **histerese**, e qualquer ruído
menor do que ela é ignorado.

A placa de Reset usa um 74LS132 (quatro NAND com Schmitt trigger) exatamente para ler o capacitor do reset
automático, que sobe lentamente ao ligar. O 74LS00 tem a mesma pinagem e funciona no lugar, mas sem essa proteção.

## Desacoplamento: o capacitor de 100 nF ao lado de cada CI

Quando uma saída TTL muda de nível, ela precisa carregar ou descarregar, em poucos nanossegundos, a capacitância do
fio e das entradas ligadas a ela. Essa corrente vem da alimentação — e a alimentação está longe, no fim de um cabo
que tem indutância.

<div class="calc" markdown="1">
Cálculo — por que o 100 nF precisa estar ao lado do CI

Um 74LS245 colocando um novo valor no barramento muda até 8 linhas. Cada linha (trilhas, cabo e entradas) tem
cerca de 50 pF. Para subir 3,4 V em 5 ns:

$$ I = C\frac{ΔV}{Δt} = 8 × 50\ pF × \frac{3,4\ V}{5\ ns} ≈ 270\ mA $$

Um cabo de alimentação de 60 cm tem indutância da ordem de 0,5 µH. A queda que essa corrente provocaria nele seria:

$$ V = L\frac{ΔI}{Δt} = 0,5\ µH × \frac{0,27\ A}{5\ ns} ≈ 27\ V $$

Um valor absurdo — na prática, significa que a tensão no CI despencaria durante a transição e o sinal sairia
deformado. O capacitor de 100 nF ao lado do CI fornece essa carga localmente:

$$ Q = 8 × 50\ pF × 3,4\ V = 1,36\ nC \qquad ΔV = \frac{Q}{C} = \frac{1,36\ nC}{100\ nF} ≈ 14\ mV $$

Uma queda de 14 mV é desprezível. Depois da transição, o capacitor é recarregado devagar pelo cabo.
</div>

Por isso **todo CI do computador tem um capacitor de 100 nF** entre o seu +5 V e o GND, o mais perto possível dos
pinos. No backplane, o capacitor eletrolítico de 470 µF faz o mesmo papel em escala maior: segura degraus de consumo
que duram microssegundos ou milissegundos (vários LEDs acendendo, a varredura do display), em que a fonte não
responde instantaneamente.

$$ ΔV = \frac{I · Δt}{C} = \frac{0,2\ A × 100\ µs}{470\ µF} ≈ 43\ mV $$

## Tempo: propagação, setup e hold

Nenhuma porta responde instantaneamente. Os três tempos que importam neste computador são:

- **Atraso de propagação** (t<sub>PD</sub>): tempo entre a mudança na entrada e a mudança na saída. ≈10 ns numa
  porta 74LS, ≈25 ns num 74LS283 (somador de 4 bits), 150 ns na EEPROM (t<sub>ACC</sub>, do endereço ao dado).
- **Tempo de *setup*** (t<sub>SU</sub>): quanto tempo **antes** da borda do clock o dado precisa estar estável na
  entrada de um registrador. ≈20 ns no 74LS173.
- **Tempo de *hold*** (t<sub>H</sub>): quanto tempo **depois** da borda o dado precisa continuar estável. ≈0–3 ns
  no 74LS173.

O computador funciona se, em todo ciclo de clock, o caminho mais lento — da borda do clock, passando pelos
registradores, pela ULA e pelo barramento, até a entrada do próximo registrador — termina antes da borda seguinte,
com o setup respeitado. O [[cap tempo]] soma esses tempos e mostra que o caminho mais lento leva cerca de 170 ns no
pior caso. O clock máximo do 555, 141 Hz, dá ciclos de 7 ms: **mais de 40 000 vezes** o necessário. O computador é
lento por escolha didática, não por limitação dos circuitos.

## Resumo

- Nível 1 garantido ≥ 2,7 V, nível 0 garantido ≤ 0,5 V; a entrada aceita ≥ 2,0 V e ≤ 0,8 V. Margens: 0,7 V e 0,3 V.
- Entrada 74LS em 0 **fornece** 0,4 mA; isso limita o fan-out a 20 entradas por porta e a 5 por saída de EEPROM.
- Pull-down para 74LS: no máximo 2 kΩ. Pull-up: 1–10 kΩ.
- Só um 74LS245 pode estar habilitado por vez no barramento.
- 100 nF por CI, junto aos pinos de alimentação, sempre.
