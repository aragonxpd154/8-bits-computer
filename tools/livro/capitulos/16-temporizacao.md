# Temporização do sistema e limites {#tempo}

<p class="resumo">Neste capítulo: a sequência de eventos dentro de um ciclo de clock, os três caminhos de tempo que
precisam caber no ciclo (dados, controle e escrita da RAM), o clock máximo teórico do computador e o que limita cada
um, e a velocidade real de execução de programas.</p>

## Um ciclo de clock em câmera lenta

Tomemos o passo T4 de `ADD` (`ALU ACI`) e o passo seguinte, T0 da próxima instrução (`PCO MAI`), e vejamos o que
acontece em escala de nanossegundos a partir da borda de descida que inicia T4.

| Tempo | Evento |
|---|---|
| 0 | borda de descida do CLK (subida do /CLK) |
| ≈ 20 ns | o 74LS161 do contador de passos muda de 3 para 4 |
| ≈ 30 ns | o 74LS138 acende o LED de T4; o endereço das EEPROMs muda |
| 30 a 180 ns | as saídas das EEPROMs transitam (/RMO e /BRI vão a 1; /ACI e /ALUO vão a 0) |
| ≈ 200 ns | o 74LS245 da RAM se desliga; o da ULA se liga e coloca A + B no barramento |
| ≈ 230 ns | barramento estável com 42; entradas do registrador A estáveis |
| … | (milissegundos de espera — o resto da fase baixa do CLK) |
| T<sub>baixo</sub> | borda de subida: A ← 42 |
| T<sub>baixo</sub> + 30 ns | a saída de A muda para 42; a ULA começa a calcular 42 + 14 |
| T<sub>baixo</sub> + 140 ns | a ULA mostra 56 — mas ninguém está copiando |
| T<sub>baixo</sub> + T<sub>alto</sub> | borda de descida: o contador vai a 5, é zerado, começa T0 |

O computador passa quase todo o tempo **esperando**. Em 141 Hz, o ciclo dura 7,07 ms, e todo o trabalho elétrico
acontece no primeiro quarto de microssegundo depois de cada borda.

## Os três caminhos que limitam o clock

### 1. Caminho de dados (de uma subida à seguinte)

Calculado no [[cap ula]]: o registrador A muda na borda de subida, o valor atravessa a ULA e o barramento e precisa
estar na entrada do A, respeitando o setup, antes da próxima subida.

$$ T_{clock} \geq t_{dados} = 169\ ns\ (máx.) $$

### 2. Caminho de controle (da descida até a subida)

Depois da borda de descida, o contador de passos muda, as EEPROMs respondem e os novos sinais de controle precisam
estar estáveis — e os seus efeitos propagados — antes da próxima borda de subida.

<div class="calc" markdown="1">
Cálculo — pior caso do caminho de controle

| Etapa | Máximo |
|---|---|
| 74LS161 (passos): /CLK → Q | 27 ns |
| AT28C16: endereço → dado (versão -15 / -25) | 150 / 250 ns |
| 74HCT541 (Palavra de Controle, se montada) | 30 ns |
| 74LS153: seleção (AL0/AL1) → saída | 38 ns |
| 74LS245: habilitação /OE → saída válida | 40 ns |
| 74LS173: setup das entradas | 20 ns |
| **Total** | **305 / 405 ns** |

$$ T_{baixo} \geq t_{controle} ≈ 0,3\ a\ 0,4\ µs $$
</div>

### 3. A escrita da RAM (da subida até a descida)

O [[cap ram]] mostrou que o pulso de escrita dura ≈0,89 µs a partir da borda de subida. Ele precisa terminar antes
da borda de descida, porque depois dela o microcódigo muda: `/ACO` se desliga, o barramento flutua e a RAM gravaria
lixo.

$$ T_{alto} \geq t_W + margem ≈ 1\ µs $$

### O clock máximo teórico

Com um oscilador de ciclo de trabalho de 50 % (como um oscilador a cristal dividido por 2), as duas fases são iguais e
precisam atender ao maior dos requisitos:

$$ \frac{T}{2} \geq 1\ µs \quad \Rightarrow \quad f_{máx} ≈ 500\ kHz $$

Reduzindo C13 de 1 nF para 100 pF, o pulso de escrita cai para ≈89 ns (ainda mais que o dobro dos 35 ns que o 74S189
exige), e o limite passa a ser o caminho de controle:

$$ \frac{T}{2} \geq 0,4\ µs \quad \Rightarrow \quad f_{máx} ≈ 1,2\ MHz $$

<div class="nota" markdown="1">
Nota — o que mais limita na prática

Acima de algumas centenas de quilohertz, entram em jogo efeitos que os cálculos de atraso não mostram: reflexões e
diafonia nos cabos de 4 vias de até 80 cm (que se comportam como linhas de transmissão para bordas de poucos
nanossegundos), ruído de terra quando vários 74LS245 chaveiam juntos e a capacitância do barramento. Computadores
didáticos construídos com cabos e conectores costumam funcionar de forma confiável até a faixa de centenas de kHz.
Para este projeto, que privilegia ver o que acontece, isso é irrelevante: o 555 entrega no máximo 141 Hz, com margem
de **mais de três mil vezes** sobre o limite teórico.
</div>

## Velocidade real de execução

Toda instrução dura 5 ciclos de clock (o contador de passos sempre vai até o 5).

| Clock | Duração de um ciclo | Instruções por segundo | Uma volta do Fibonacci (9 instruções) |
|---|---|---|---|
| 0,72 Hz (RV1 no máximo) | 1,39 s | 0,14 | 62 s |
| 3,2 Hz (RV1 em 22 kΩ) | 0,31 s | 0,64 | 14 s |
| 141 Hz (RV1 no mínimo) | 7,1 ms | 28 | 0,32 s |
| 500 kHz (cristal, teórico) | 2 µs | 100 000 | 90 µs |

Na velocidade máxima do 555, o programa Fibonacci mostra um número novo a cada ≈0,32 s — rápido o bastante para ver a
sequência inteira (0 a 233) em pouco mais de 4 segundos, e devagar o bastante para ler cada valor.

## Resumo

- Cada ciclo tem três restrições: dados (período ≥ 169 ns), controle (fase baixa ≥ 0,3–0,4 µs) e escrita da RAM
  (fase alta ≥ ≈1 µs).
- O clock máximo teórico fica entre 0,5 e 1,2 MHz, conforme C13; o 555 opera a no máximo 141 Hz.
- Toda instrução dura 5 ciclos: a 141 Hz, 28 instruções por segundo.
