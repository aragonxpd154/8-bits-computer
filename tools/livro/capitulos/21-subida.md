# Subida do sistema e testes elétricos {#subida}

<p class="resumo">Neste capítulo: ligar o computador em sete etapas, com o que deve acontecer e o que medir em cada
uma, a corrente esperada à medida que as placas entram, as medidas de referência com multímetro e ponta de prova
lógica, e o primeiro programa executado passo a passo.</p>

## Ferramentas

- **Multímetro** (tensão e continuidade).
- **Ponta de prova lógica improvisada**: um LED com um resistor de 1 kΩ em série num jumper. Encostada num sinal,
  acende em 1. (Como visto no [[cap ttl]], ela consome ≈1,5 mA — não use em sinais que vêm direto da EEPROM.)
- **Jumpers macho-fêmea** para forçar níveis nas barras de pinos.
- **Fonte com limite de corrente**, se possível. Ajuste o limite um pouco acima da corrente esperada da etapa.
- O **emulador**, que mostra o que cada LED deveria mostrar em cada passo.

[[fig docs/imagens/guia/11-subida-do-sistema.png | A subida do sistema em etapas: cada etapa acrescenta placas e tem um teste que precisa passar antes da seguinte. | 96%]]

## As sete etapas

| Etapa | Placas ligadas | O que deve acontecer | Corrente esperada (≈) |
|---|---|---|---|
| 1 | Backplane | LED de energia aceso; 4,75–5,25 V em todos os conectores P_ | 10 mA |
| 2 | + Clock | LED do clock pisca em AUTO e responde a RV1; com o Decodificador ainda fora, HLT fica solto (= 1) e o clock **para** — aterre HLT com um jumper no C_CLOCK para testar | 20 mA |
| 3 | + Reset, Passos | os LEDs T0…T4 andam e voltam a T0; RESET leva a T0; ao ligar, o LED de reset pisca ≈40 ms | 70 mA |
| 4 | + PC | o PC só conta com PCI = 1: force PCI com jumper ao +5 V no C_PC1 | 150 mA |
| 5 | + RAM/MAR | grave e leia valores em PROG ([[cap programando]]) | 450 mA |
| 6 | + IR, Decodificador (+ Palavra de Controle) | em T0 acendem PCO MAI; em T1, PCI RMO IRI; o IR recebe o byte da RAM | 620 mA |
| 7 | + A, B, ULA, OUT, Display | rode `01-soma.asm` passo a passo e compare com o emulador | 1,1 A |

<div class="calc" markdown="1">
Cálculo — a corrente como diagnóstico

As correntes da tabela vêm da estimativa por placa do [[cap backplane]], somadas etapa a etapa. Uma placa que
consome **muito mais** que o esperado tem um CI invertido, um curto ou dois 74LS245 brigando no barramento. Uma
placa que consome **muito menos** provavelmente não está recebendo alimentação — cabo invertido ou mal encaixado.
Com uma fonte de bancada, a corrente é o primeiro instrumento de diagnóstico.
</div>

## Medidas de referência

| Ponto | Valor esperado | Fora disso |
|---|---|---|
| +5 V no conector de cada placa | 4,75–5,25 V (ideal ≥ 4,85 V) | cabo longo ou mal encaixado; fonte fraca |
| Saída 74LS em 1, sem LED | 3,3–3,6 V | CI danificado ou saída em curto |
| Saída 74LS em 1, com LED (470 Ω) | 3,0–3,3 V | normal |
| Saída 74LS em 0 | 0,1–0,4 V | sobrecarga (muitas entradas, ou briga no barramento) |
| Entrada TTL desligada | ≈1,4–1,6 V | normal — mas não deixe assim |
| Barramento sem escritor | ≈1,4 V, LEDs apagados | normal nos passos vazios |
| C1 do Reset, botão solto | ≈4,8–5 V | botão em curto |
| CV dos 555 (pino 5 / 3 e 11 no 556) | ≈3,3 V (⅔ de V<sub>CC</sub>) | 555 danificado |

## Testando o Clock com o multímetro

Com RV1 no máximo (≈0,72 Hz), o multímetro em tensão contínua acompanha o capacitor C1 subindo de 1,7 V a 3,3 V e
descendo de volta, em ≈0,7 s cada fase — a curva do [[cap clock]], ao vivo. No CLK, a tensão alterna entre ≈0,2 V e
≈3,4 V. Em velocidade alta, o multímetro mostra a média: com o ciclo de trabalho de ≈1 % do CLK no modo AUTO máximo,
a média cai para perto de 0,2 V.

## O primeiro programa

Na etapa 7, grave o programa `01-soma.asm` (o [[cap programando]] mostra como), ponha o clock em MANUAL, aperte
RESET e vá dando PASSO. Em paralelo, rode no computador:

```bash
python3 ferramentas/emulador.py programas/01-soma.asm --passos
```

A saída do emulador lista, para cada passo, o PC, o MAR, o IR, A, B, o barramento e os sinais ativos — exatamente o
que os LEDs devem mostrar. O primeiro passo em que a placa e o emulador discordam aponta a placa com defeito, e o
sinal que difere aponta o fio. O [[cap ciclo]] traz essa tabela completa e o [[cap diagnostico]] reúne os defeitos
mais comuns.
