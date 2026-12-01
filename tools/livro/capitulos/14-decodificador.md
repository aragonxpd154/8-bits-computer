# Decodificador de controle e microcódigo {#decodificador}

<p class="resumo">Neste capítulo: as três EEPROMs AT28C16 que formam o controle do computador, como o endereço é
montado com os bits de flags, opcode e passo, como os sinais ativos em nível baixo são tratados no próprio
microcódigo, o conteúdo real das EEPROMs decodificado bit a bit, o gerador em Python, e a placa opcional da Palavra
de Controle com seus 18 LEDs.</p>

## A placa

O Decodificador de Controle é, fisicamente, uma das placas mais simples — três EEPROMs, dois resistores e os
capacitores de desacoplamento — e, logicamente, a mais importante: é o "cérebro" que comanda todas as outras.

As três AT28C16 recebem **o mesmo endereço** e cada uma entrega 8 dos sinais de controle:

| Pino(s) da EEPROM | Função | Ligação |
|---|---|---|
| A0, A1, A2 (8, 7, 6) | passo | T0, T1, T2 do contador de passos |
| A3…A6 (5, 4, 3, 2) | opcode | OP0…OP3 do registrador de instrução |
| A7 (1) | carry | conector FLAGS (CF), pull-down de 10 kΩ |
| A8 (23) | zero | conector FLAGS (ZF), pull-down de 10 kΩ |
| A9, A10 (22, 19) | — | GND |
| /CE, /OE (18, 20) | habilitação | GND (sempre ligadas) |
| /WE (21) | escrita | **+5 V** (nunca escreve no circuito) |
| IO0…IO7 | sinais de controle | conectores CTRL_A…CTRL_E |

$$ endereço = 256·ZF + 128·CF + 8·opcode + passo $$

[[fig docs/imagens/placas-funcionamento/cd-decodificador-controle.png | O Decodificador de Controle: (flags, opcode, passo) → três EEPROMs → 18 sinais. | 90%]]

<div class="atencao" markdown="1">
Atenção — /WE da EEPROM

No projeto anterior, o pino /WE das EEPROMs estava ligado ao **GND**. Na AT28C16, /WE = 0 com /CE = 0 e /OE = 1
inicia uma escrita; com /OE também em 0 o chip fica num estado não especificado. Na prática, as EEPROMs podiam ter o
conteúdo corrompido a cada liga-desliga. Na v3.0, /WE vai ao +5 V: a EEPROM é somente leitura dentro do computador e
só é gravada no gravador.
</div>

## O problema dos sinais ativos em nível baixo

Dos 18 sinais, **11 são ativos em nível baixo**, porque é assim que os CIs que os recebem funcionam: o /OE do
74LS245, as entradas /G do 74LS173 e o /LOAD do 74LS161. Os outros 7 (HLT, PCI, RMI, SUB, AL1, AL0, NOT) são ativos em
nível alto.

| Ativos em 0 (11) | /JMP /PCO /MAI /RMO /IRI · /IRO /ACO /ACI /ALUO · /BRI /ORI |
|---|---|
| **Ativos em 1 (7)** | **HLT PCI RMI · SUB AL1 AL0 NOT** |

Um passo vazio (nenhum sinal ativo) **não** é o byte 00h: é o byte em que todos os sinais ativos em 0 estão em 1.
Esse era o defeito mais grave do projeto anterior: o microcódigo era escrito como se todos os sinais fossem ativos
em 1, e nos passos vazios (T3 e T4 de LDI, por exemplo) os bytes 00h ligavam ao mesmo tempo `/PCO`, `/RMO`, `/IRO`,
`/ACO` e `/ALUO` — cinco 74LS245 brigando pelo barramento.

A v3.0 resolve isso sem nenhum CI a mais: o microcódigo é **escrito em lógica positiva** (1 = ativo, mais fácil de
ler e conferir) e, na hora de gerar os binários, cada byte passa por um **XOR com a máscara dos bits ativos em 0**:

| EEPROM | Máscara ATIVO_BAIXO | Bits invertidos |
|---|---|---|
| EEPROM2 (U1) | 3Bh = 0011 1011 | /JMP /PCO /MAI /RMO /IRI |
| EEPROM1 (U2) | E2h = 1110 0010 | /IRO /ACO /ACI /ALUO |
| EEPROM0 (U3) | C0h = 1100 0000 | /BRI /ORI |

Assim, o passo vazio é gravado como **3B E2 C0** — exatamente o que se lê no [[cap ap-micro]] para os passos sem sinais.

## Decodificando um passo à mão

<div class="calc" markdown="1">
Cálculo — o passo T3 de ADD (`RMO BRI`)

Opcode de ADD = 4, passo = 3, CF = ZF = 0:

$$ endereço = 8 × 4 + 3 = 35 = 023h $$

Conteúdo gravado nesse endereço: EEPROM2 = **39h**, EEPROM1 = **E2h**, EEPROM0 = **40h**.

| EEPROM2 = 39h | HLT | PCI | /JMP | /PCO | /MAI | RMI | /RMO | /IRI |
|---|---|---|---|---|---|---|---|---|
| bit | 0 | 0 | 1 | 1 | 1 | 0 | **0** | 1 |
| ativo? | não | não | não | não | não | não | **sim** | não |

| EEPROM0 = 40h | /BRI | /ORI | E0_5 | E0_4 | — | — | — | — |
|---|---|---|---|---|---|---|---|---|
| bit | **0** | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| ativo? | **sim** | não | — | — | — | — | — | — |

EEPROM1 = E2h é a própria máscara: nenhum sinal ativo. Resultado: **RMO** e **BRI** ativos — a RAM coloca o dado no
barramento e o registrador B o copia. Conferido.
</div>

Os cinco passos de ADD, como gravados:

| Passo | Endereço | E2 | E1 | E0 | Sinais |
|---|---|---|---|---|---|
| T0 | 020h | 23h | E2h | C0h | PCO MAI |
| T1 | 021h | 78h | E2h | C0h | PCI RMO IRI |
| T2 | 022h | 33h | 62h | C0h | MAI IRO |
| T3 | 023h | 39h | E2h | 40h | RMO BRI |
| T4 | 024h | 3Bh | C0h | C0h | ACI ALU |

E os primeiros 128 bytes da EEPROM2 (opcodes 0 a F, oito endereços cada; os passos 5, 6 e 7 nunca são usados):

{{hexdump:firmware/microcodigo/EEPROM2.bin,0,128}}

### Os saltos condicionais

Para JC (opcode B), o endereço do passo T2 com CF = 0 é 5Ah, e com CF = 1 é 128 + 5Ah = DAh. O gerador grava o passo
vazio no primeiro e `IRO JMP` no segundo:

| Endereço | CF | E2 | E1 | E0 | Sinais |
|---|---|---|---|---|---|
| 05Ah | 0 | 3Bh | E2h | C0h | — (não salta) |
| 0DAh | 1 | 1Bh | 62h | C0h | JMP IRO (salta) |

A EEPROM, portanto, já é "condicional": a decisão de saltar é tomada pelo próprio endereço, sem nenhuma porta
lógica. A placa de *flags* só precisa colocar CF e ZF nas entradas A7 e A8.

## O gerador do microcódigo

O microcódigo é descrito em `firmware/microcodigo/microcodigo.py`. Cada sinal é um par (EEPROM, máscara de bit), e
cada instrução é uma lista de passos, cada passo uma lista de sinais:

```python
HLT = (2, 0x80); PCI = (2, 0x40); JMP = (2, 0x20); PCO = (2, 0x10)
MAI = (2, 0x08); RMI = (2, 0x04); RMO = (2, 0x02); IRI = (2, 0x01)
IRO = (1, 0x80); ACO = (1, 0x40); ACI = (1, 0x20); SUB = (1, 0x10)
AL1 = (1, 0x08); AL0 = (1, 0x04); ALU = (1, 0x02); NOT = (1, 0x01)
BRI = (0, 0x80); ORI = (0, 0x40)

BUSCA = [[PCO, MAI], [RMO, IRI, PCI]]
INSTRUCOES = {
    0x4: ('ADD', True, [[IRO, MAI], [RMO, BRI], [ALU, ACI]], 'A <- A + RAM[end]'),
    ...
}
```

Para cada um dos 2048 endereços, o gerador extrai passo, opcode, CF e ZF, monta a lista `BUSCA + passos da
instrução`, junta os bits do passo e aplica a máscara:

```python
for addr in range(2048):
    passo, opcode = addr & 7, (addr >> 3) & 15
    cf, zf = (addr >> 7) & 1, (addr >> 8) & 1
    ...
    rom[e][addr] = palavra[e] ^ ATIVO_BAIXO[e]
```

Os bits A9 e A10 não participam, de modo que a tabela se repete quatro vezes na EEPROM — o que não faz diferença, já
que esses pinos estão no GND. O script grava `EEPROM0/1/2.bin` (para o gravador) e `.hex` (Intel HEX). Existe também
uma versão em C, em `firmware/microcodigo/c/`, que produz os mesmos bytes (`make bins` e uma comparação com `cmp` confirmam que os arquivos são idênticos).

## Cargas e tempos

Cada saída de EEPROM garante 2,1 mA em nível 0, o suficiente para 5 entradas 74LS. A distribuição real:

| Sinal | Entradas acionadas | Corrente em 0 |
|---|---|---|
| /ACI, /BRI, /IRI, /ORI | 4 (dois 74LS173, pinos 9 e 10) | 1,6 mA |
| AL0, AL1 | 4 (os quatro 74LS153) | 1,6 mA |
| /MAI | 2 | 0,8 mA |
| /JMP, PCI, /PCO, /RMO, /IRO, /ACO, /ALUO, RMI, HLT, SUB, NOT | 1 (ou 2, no caso de PCI) | ≤ 0,8 mA |

O tempo de acesso da AT28C16 é de 150 ns (versão -15) a 250 ns (-25). Os sinais de controle mudam até 250 ns depois
de o contador de passos mudar — o que, como o [[cap tempo]] vai mostrar, é o atraso que mais pesa no clock máximo
teórico.

{{conectores:CD}}

{{bom:CD}}

## A Palavra de Controle (placa opcional)

A placa da **Palavra de Controle** (CW, *control word*) fica entre o Decodificador e o backplane e mostra os 18
sinais de controle em LEDs. Ela foi desenhada sem nenhuma mudança no backplane: os cabos que iriam do Decodificador
direto aos conectores CD_A…CD_E passam por ela, e ela também repassa a alimentação (recebe do conector P_CD e entrega
ao Decodificador pelo seu conector J12).

[[fig docs/imagens/placas-funcionamento/cw-palavra-de-controle.png | A Palavra de Controle: três 74HCT541 repetem os 20 sinais das EEPROMs e acendem um LED azul por sinal de controle. | 92%]]

### Por que 74HCT541

O 74HCT541 é um buffer de 8 bits da família CMOS HCT. Três motivos o tornam a escolha certa aqui:

1. **Entradas compatíveis com TTL e quase sem corrente** (≈1 µA). A EEPROM, que já estava perto do limite com 4
   cargas 74LS, passa a ver uma carga desprezível. A placa **alivia** o Decodificador.
2. **Saídas fortes e com excursão completa**: ±6 mA garantidos, com nível 1 a quase 5 V. Cada saída aciona o seu LED
   (≈1,9 mA) e as até 4 cargas 74LS do destino (1,6 mA) com folga.
3. **LED azul visível.** Com a saída a ≈4,9 V, sobra tensão para o LED azul (V<sub>F</sub> ≈ 3 V) e o resistor de
   1 kΩ.

### LED aceso = sinal ativo

Os 541 **não invertem** nada: os sinais já saem das EEPROMs com a polaridade correta para os CIs de destino. A
inversão é feita na ligação de cada LED:

| Tipo de sinal | Ligação do LED | Acende quando | Corrente |
|---|---|---|---|
| ativo em 1 (HLT, PCI, RMI, SUB, AL1, AL0, NOT) | saída → LED → 1 kΩ → GND | saída = 1 | (4,9 − 3,0) / 1 kΩ ≈ 1,9 mA |
| ativo em 0 (os 11 com barra) | +5 V → 1 kΩ → LED → saída | saída = 0 | (5 − 3,0 − 0,1) / 1 kΩ ≈ 1,9 mA |

O resultado é que **todo LED aceso significa "sinal ativo"**, independentemente da polaridade elétrica. Num passo
vazio, todos os 18 LEDs ficam apagados; em T0, acendem exatamente PCO e MAI. O painel lê como a tabela de
microcódigo.

<div class="nota" markdown="1">
Nota — atraso acrescentado

O 74HCT541 atrasa cerca de 15 ns (máximo ≈30 ns a 4,5 V). Somado aos 150–250 ns da EEPROM, é irrelevante para o
clock de até 141 Hz e acrescenta menos de 15 % ao caminho de controle calculado no [[cap tempo]].
</div>

{{conectores:CW}}

{{bom:CW}}
