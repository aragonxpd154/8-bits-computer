# Backplane e alimentação {#backplane}

<p class="resumo">Neste capítulo: a entrada de 5 V e suas proteções (fusível rearmável e diodo contra inversão), o
consumo de cada placa e do conjunto, a queda de tensão nos cabos, o barramento com seus LEDs e a organização dos 45
conectores do backplane.</p>

## Função

O backplane é a "placa-mãe" do computador, mas não tem nenhum circuito lógico. Ele faz três coisas:

1. recebe a fonte de 5 V, protege e distribui a alimentação para os módulos;
2. interliga as 8 linhas do **barramento** de todos os módulos que leem ou escrevem nele, com um LED por linha;
3. leva cada um dos 18 sinais de controle do Decodificador até as placas que os usam.

Cada módulo se liga ao backplane por cabos de 4 vias **retos** (pino 1 com pino 1), e cada conector do backplane tem
exatamente a mesma pinagem impressa que o conector correspondente no módulo. Não existe cabo cruzado no projeto.

[[fig docs/imagens/3d/backplane-barramento.png | O backplane montado (modelo 3D). À esquerda, a entrada de energia; ao centro, os LEDs do barramento; em volta, os conectores de alimentação (P_), barramento (BL_, BH_) e controle (C_, CD_). | 88%]]

## A entrada de energia

O caminho da energia é: jack J1 (ou borne J2) → chave SW1 → fusível rearmável F1 → trilha de +5 V, com o diodo D1,
o capacitor C1 e o LED1 entre +5 V e GND.

| Componente | Valor | Função |
|---|---|---|
| J1 | jack 5,5 × 2,1 mm, centro positivo | entrada da fonte |
| J2 | borne de 2 vias | entrada alternativa (fonte de bancada) |
| SW1 | chave deslizante | liga/desliga |
| F1 | PTC MF-RG300 (3 A de manutenção, 5,1 A de disparo) | proteção contra sobrecorrente e curto |
| D1 | 1N5822 (Schottky 3 A / 40 V), ligado ao contrário | proteção contra inversão de polaridade |
| C1 | 470 µF / 10 V eletrolítico | reserva para picos de consumo |
| C2 | 100 nF | filtro de alta frequência |
| LED1 + R1 | verde + 470 Ω | indicador de 5 V presente |

### O fusível rearmável (PTC)

Um PTC (*positive temperature coefficient*) é um resistor de polímero com partículas de carbono. Em temperatura
normal ele tem resistência baixa (dezenas de miliohms). Se a corrente passa do limite, o aquecimento faz o polímero
se expandir, as partículas se separam e a resistência sobe milhares de vezes, cortando a corrente. Quando a causa é
removida e ele esfria, volta ao estado normal — por isso "rearmável".

O MF-RG300 é especificado para **conduzir 3 A indefinidamente** (corrente de manutenção) e **abrir com certeza a
partir de 5,1 A** (corrente de disparo). Com o computador consumindo ≈1,1 A, ele fica muito abaixo do limite e a
queda de tensão sobre ele é pequena:

$$ V_{F1} = I · R_{F1} ≈ 1,1\ A × 0,05\ a\ 0,08\ Ω ≈ 55\ a\ 90\ mV $$

### O diodo contra inversão de polaridade

D1 fica ligado com o **cátodo no +5 V e o ânodo no GND**. Com a fonte ligada corretamente ele está reversamente
polarizado e não conduz (a fuga de um Schottky a 5 V é de microampères). Se a fonte for ligada invertida, o "+5 V"
fica negativo em relação ao GND, D1 conduz e grampeia a tensão nos CIs em cerca de −0,5 V. Daí em diante, uma de duas
coisas acontece: se a fonte consegue entregar mais de 5,1 A, o PTC dispara e corta a corrente; se a fonte é menor
(2 A, por exemplo), ela própria entra em limitação de corrente. Nos dois casos, os CIs veem no máximo ≈0,5 V
invertidos, o que eles toleram.

<div class="calc" markdown="1">
Cálculo — D1 aguenta a fonte invertida?

Fonte de 2 A em limitação, por exemplo 2,5 A de curto. Queda num 1N5822 a 2,5 A: ≈0,5 V.

$$ P_{D1} = 0,5\ V × 2,5\ A = 1,25\ W $$

O 1N5822 é especificado para 3 A contínuos e suporta 80 A de surto. 1,25 W é muito para um diodo axial durante
minutos (ele esquenta bastante), mas perfeitamente suportável pelos segundos que se leva para perceber que o LED de
energia não acendeu. O diodo é o componente que "se sacrifica" — e é barato.
</div>

<div class="atencao" markdown="1">
Atenção

O diodo protege contra **inversão**, não contra **sobretensão**. Uma fonte de 9 ou 12 V ligada por engano destrói
os CIs 74LS (máximo absoluto: 7 V). Use sempre uma fonte **regulada de 5 V** e confira com o multímetro antes da
primeira ligação. Fontes de celular de 5 V / 2 A ou mais funcionam bem.
</div>

## Quanto o computador consome

A corrente total é a soma da corrente quiescente de cada CI (valor típico de folha de dados) com a corrente dos LEDs
acesos. Os LEDs variam com o que está sendo mostrado; a estimativa abaixo considera, em média, metade deles acesos.

[[fig consumo | Consumo estimado por placa. A RAM é a mais cara (os dois 74S189 da série Schottky consomem ≈75 mA cada) e a ULA vem em seguida, com 18 CIs. | 92%]]

{{consumo}}

<div class="calc" markdown="1">
Cálculo — dimensionando a fonte

Consumo típico estimado: ≈1,13 A. Os valores máximos de folha de dados são cerca de 1,5 a 2 vezes os típicos, e com
todas as chaves DIP ligadas soma-se até 60 mA. Um pior caso realista fica em torno de 1,6 a 1,8 A.

$$ P = V · I = 5\ V × 1,13\ A ≈ 5,6\ W \quad \text{(típico)} $$

Recomendação: **fonte de 5 V com 2 A no mínimo; 3 A é o ideal** (e coincide com a corrente de manutenção do PTC).
</div>

## Queda de tensão nos cabos de alimentação

Cada módulo recebe alimentação por um cabo de 4 vias: **dois fios de +5 V e dois de GND** em paralelo (pinos 1–2 e
3–4). Um cabo do tipo *jumper* Dupont usa fio de 26 a 28 AWG; para 28 AWG, a resistência é de ≈0,213 Ω/m.

$$ R_{laço} = 2 × \frac{0,213\ Ω/m × L}{2} + R_{contatos} $$

O fator 2 de fora conta ida (+5 V) e volta (GND); o 2 de dentro conta os dois fios em paralelo em cada polo. Cada
contato Dupont tem da ordem de 10 a 20 mΩ, e há 4 contatos por polo (dois por fio em paralelo, dos dois lados) —
≈80 mΩ no total, com folga.

<div class="calc" markdown="1">
Cálculo — a placa da RAM, a que mais consome

I = 295 mA, cabo de 60 cm:

$$ R_{laço} = 0,213 × 0,6 + 0,08 ≈ 0,21\ Ω \qquad ΔV = 0,295 × 0,21 ≈ 62\ mV $$

A tensão na RAM fica em ≈4,94 V se o backplane estiver em 5,00 V. A família 74LS aceita de 4,75 V a 5,25 V, então
ainda sobram ≈190 mV para a queda no PTC (≈90 mV), na trilha do backplane e na tolerância da fonte.
</div>

[[fig queda-cabos | Queda de tensão no cabo de alimentação em função do comprimento e da corrente da placa. Até 80 cm, mesmo a placa mais pesada fica bem abaixo do limite de 250 mV. | 86%]]

Na prática: mantenha os cabos de alimentação **curtos** (a montagem final usa 30 a 80 cm), meça os 5 V **no conector
de cada placa** durante a subida do sistema e, se alguma placa ficar abaixo de 4,85 V, use fio mais grosso para ela
ou alimente-a por um ponto mais próximo da entrada.

## O barramento e seus LEDs

As 8 linhas D0…D7 passam por todos os conectores BL_ (D0…D3) e BH_ (D4…D7). Cada linha tem um LED vermelho com
1 kΩ ao GND, que acende quando a linha está em 1.

$$ I_{LED} ≈ \frac{V_{OH} − V_F}{R} ≈ \frac{3,4 − 1,8}{1\ kΩ} ≈ 1,6\ mA $$

O resistor de 1 kΩ, e não 470 Ω, é proposital: o barramento já tem 7 leitores e 6 transceptores pendurados em cada
linha, e corrente pequena no LED preserva a margem em nível 1 (o [[cap ttl]] calculou a carga total: ≈1,8 mA de
3 mA disponíveis).

<div class="pratica" markdown="1">
Na prática — o barramento "apagado"

Nos passos em que ninguém escreve (passos vazios de NOP, o passo de HLT), todos os 74LS245 estão em alta impedância
e o barramento fica **flutuando**. As entradas 74LS puxam as linhas para ≈1,4 V, abaixo da tensão necessária para
acender o LED vermelho (≈1,7 V): os 8 LEDs ficam apagados. Isso é normal e não causa problema, porque o microcódigo
nunca lê o barramento num passo em que ninguém escreve — o emulador acusa erro se isso acontecer.
</div>

## Os conectores

Os conectores seguem uma convenção de nomes impressa na serigrafia:

| Prefixo | Quantidade | Conteúdo (pinos 1 → 4) |
|---|---|---|
| `P_xxx` | 12 | alimentação de cada módulo: +5V +5V GND GND |
| `BL_xxx` | 7 | barramento baixo: D0 D1 D2 D3 |
| `BH_xxx` | 7 | barramento alto: D4 D5 D6 D7 |
| `C_xxx` | 13 | sinais de controle para cada módulo, na ordem do conector do módulo |
| `CD_A…CD_E` | 5 | entrada dos 18 sinais vindos do Decodificador (ou da Palavra de Controle) |
| `EXPANSAO` | 1 | E0_5, E0_4 (saídas livres do microcódigo), CLK, RST — para placas futuras |

O conector `C_B` tem uma particularidade: o pino 4 (`/BRO`, "B out") vem fixo em +5 V do próprio backplane, porque o
registrador B nunca escreve no barramento. A placa do B é idêntica às dos outros registradores, inclusive com o
74LS245, que assim fica permanentemente desligado — a mesma placa pode virar um registrador que escreve, bastando
trocar esse pino por um sinal do microcódigo.

{{conectores:BACKPLANE}}

## Lista de componentes

{{bom:BACKPLANE}}
