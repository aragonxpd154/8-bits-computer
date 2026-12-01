# Arquitetura: barramento, registradores e microcódigo {#arquitetura}

<p class="resumo">Neste capítulo: como as placas conversam pelo barramento, o que acontece em cada borda do clock, o
conjunto de 16 instruções, o ciclo de busca e execução e a ideia central do projeto — o microcódigo, uma tabela em
EEPROM que diz, para cada instrução e cada passo, quais sinais de controle ligar.</p>

## O barramento como ponto de encontro

Todas as placas que guardam ou produzem dados estão penduradas no mesmo conjunto de 8 fios, o **barramento**. Uma
transferência de dados entre duas placas acontece sempre do mesmo jeito: **uma** placa coloca o valor no barramento
(sinal "out", como `/RMO`, *RAM out*) e **uma ou mais** placas copiam o valor do barramento na próxima borda de subida
do clock (sinal "in", como `/ACI`, *A in*). Uma transferência é escrita como `origem → destino`; por exemplo, o passo
`RMO ACI` é a transferência RAM → A.

| Placa | Pode escrever (out) | Pode ler (in) | Ligações fora do barramento |
|---|---|---|---|
| Contador de Programa | `/PCO` | `/JMP` (nibble baixo) | — |
| MAR | — | `/MAI` (nibble baixo) | endereço → RAM |
| RAM | `/RMO` | `RMI` (escrita) | — |
| Registrador de Instrução | `/IRO` (nibble baixo) | `/IRI` | opcode → Decodificador |
| Registrador A | `/ACO` | `/ACI` | A → ULA |
| Registrador B | — | `/BRI` | B → ULA |
| ULA | `/ALUO` | — | — |
| Registrador de Saída | — | `/ORI` | OUT → Display |

Essa disciplina — um falante, vários ouvintes, tudo comandado pelo controle — é o que permite que um computador
inteiro funcione com um único caminho de dados de 8 bits.

[[fig docs/imagens/placas-funcionamento/backplane-barramento.png | O backplane: alimentação para todos os módulos, as 8 linhas do barramento com seus LEDs e os 18 sinais de controle vindos do Decodificador. | 92%]]

## Duas bordas, duas funções

O clock é uma onda quadrada, e cada período tem duas bordas. O projeto usa as duas, com papéis diferentes:

- **Borda de subida do CLK — os dados se movem.** Todos os registradores (74LS173 de A, B, IR, OUT e MAR; 74LS161
  do PC) copiam o barramento nesse instante, se o seu sinal de carga estiver ativo. A escrita na RAM também é
  disparada nessa borda.
- **Borda de descida do CLK (subida do /CLK) — o controle avança.** O contador de passos soma 1, o endereço das
  EEPROMs muda e, cerca de 150 ns depois, os sinais de controle do próximo passo estão estáveis.

Assim, quando chega a próxima borda de subida, os sinais de controle já tiveram toda a parte baixa do ciclo para se
estabilizar. No clock automático essa é justamente a parte longa: no máximo de 141 Hz, o CLK fica ≈7 ms em 0 e só
≈69 µs em 1 ([[cap clock]]), e os sinais precisam de menos de 0,3 µs para assentar.

[[fig docs/imagens/guia/09-ciclo-de-instrucao.png | O ciclo de uma instrução: dois passos de busca, iguais para todas, e até três de execução. | 96%]]

## O conjunto de instruções

Cada instrução ocupa um byte: o **nibble alto é o opcode** (o que fazer) e o **nibble baixo é o operando** (com quem,
em geral um endereço de 0 a 15). Isso dá 16 instruções possíveis e explica por que a memória tem 16 bytes: o
operando de 4 bits só consegue apontar 16 endereços.

| Op | Binário | Instrução | Operação | Passos de execução (T2 · T3 · T4) |
|---|---|---|---|---|
| 0 | 0000 | `NOP` | nada | — |
| 1 | 0001 | `LDA e` | A ← RAM[e] | IRO MAI · RMO ACI |
| 2 | 0010 | `LDI n` | A ← n (0…15) | IRO ACI |
| 3 | 0011 | `STA e` | RAM[e] ← A | IRO MAI · ACO RMI |
| 4 | 0100 | `ADD e` | A ← A + RAM[e] | IRO MAI · RMO BRI · ALU ACI |
| 5 | 0101 | `SUB e` | A ← A − RAM[e] | IRO MAI · RMO BRI · ALU SUB ACI |
| 6 | 0110 | `AND e` | A ← A AND RAM[e] | IRO MAI · RMO BRI · ALU AL0 ACI |
| 7 | 0111 | `OR e` | A ← A OR RAM[e] | IRO MAI · RMO BRI · ALU AL1 ACI |
| 8 | 1000 | `XOR e` | A ← A XOR RAM[e] | IRO MAI · RMO BRI · ALU AL1 AL0 ACI |
| 9 | 1001 | `NOT` | A ← NOT A | ALU AL1 AL0 NOT ACI |
| A | 1010 | `JMP e` | PC ← e | IRO JMP |
| B | 1011 | `JC e` | se carry: PC ← e | IRO JMP (só com CF = 1) |
| C | 1100 | `JZ e` | se zero: PC ← e | IRO JMP (só com ZF = 1) |
| D | 1101 | — | reservado (age como NOP) | — |
| E | 1110 | `OUT` | display ← A | ACO ORI |
| F | 1111 | `HLT` | para o clock | HLT |

<div class="nota" markdown="1">
Nota — JC e JZ

As instruções de salto condicional já estão no microcódigo e o Decodificador já tem o conector FLAGS com as
entradas CF (carry) e ZF (zero) ligadas aos bits de endereço A7 e A8 das EEPROMs. Enquanto a placa de *flags* não
existir, resistores de 10 kΩ mantêm CF = ZF = 0 e as duas instruções se comportam como NOP. O [[cap expansoes]]
mostra como construir essa placa.
</div>

## Busca e execução

Toda instrução começa com os mesmos dois passos, a **busca** (*fetch*):

| Passo | Sinais | Transferência | Efeito |
|---|---|---|---|
| T0 | `PCO MAI` | PC → MAR | o endereço da próxima instrução vai para o MAR |
| T1 | `RMO IRI PCI` | RAM → IR, PC + 1 | a instrução sai da RAM e entra no IR; o PC passa a apontar a seguinte |

Ao fim de T1, o opcode está no IR e chega ao Decodificador de Controle, que passa a gerar os sinais específicos
daquela instrução nos passos T2, T3 e T4 — a **execução**. Depois de T4, o contador de passos é zerado e a próxima
busca começa.

Repare no truque de T1: `PCI` (incrementar o PC) acontece **na mesma borda** em que o IR copia a instrução. Isso é
possível porque o PC não está escrevendo no barramento nesse passo; ele só conta. Economiza-se um passo por
instrução.

### Exemplo completo: `ADD 15`

Suponha A = 28, RAM[15] = 14 e a instrução `ADD 15` (4Fh) no endereço 1. A tabela abaixo mostra o que cada passo
faz e o valor no barramento.

| Passo | Sinais ativos | Barramento | Na borda de subida do CLK |
|---|---|---|---|
| T0 | `PCO MAI` | 1 (PC) | MAR ← 1 |
| T1 | `RMO IRI PCI` | 4Fh (RAM[1]) | IR ← 4Fh; PC ← 2 |
| T2 | `IRO MAI` | 15 (operando do IR) | MAR ← 15 |
| T3 | `RMO BRI` | 14 (RAM[15]) | B ← 14 |
| T4 | `ALU ACI` | 42 (A + B) | A ← 42 |

O último passo mostra uma sutileza: durante T4, a ULA está calculando A + B **o tempo todo** a partir das saídas dos
registradores A e B, e o resultado 42 está no barramento. Na borda de subida, A copia 42. Logo depois, a saída de A
muda para 42 e a ULA passa a calcular 42 + 14 = 56 — mas isso já não importa, porque `ACI` deixa de estar ativo na
borda de descida seguinte, antes da próxima borda de subida. O registrador **amostra** o valor num instante preciso;
o que acontece depois não o afeta.

## Microcódigo: o controle como tabela

Os sinais de cada passo de cada instrução poderiam ser gerados com portas lógicas — um decodificador de opcode e
uma rede de AND/OR para cada sinal. Em vez disso, o projeto usa uma ideia mais flexível: **o controle é uma
memória**. O endereço é formado pelos bits do opcode e do passo; o conteúdo, pelos sinais de controle.

$$ endereço = ZF·2^8 + CF·2^7 + opcode·2^3 + passo $$

Com 4 bits de opcode, 3 de passo e 2 de *flags*, são 2<sup>9</sup> = 512 combinações. Cada posição precisa de 18
bits (um por sinal), mas uma AT28C16 só tem 8 saídas. Por isso são **três EEPROMs em paralelo**, com o mesmo endereço,
cada uma fornecendo 8 dos sinais:

| EEPROM (chip) | IO7 | IO6 | IO5 | IO4 | IO3 | IO2 | IO1 | IO0 |
|---|---|---|---|---|---|---|---|---|
| EEPROM2 (U1) | HLT | PCI | /JMP | /PCO | /MAI | RMI | /RMO | /IRI |
| EEPROM1 (U2) | /IRO | /ACO | /ACI | SUB | AL1 | AL0 | /ALUO | NOT |
| EEPROM0 (U3) | /BRI | /ORI | livre | livre | — | — | — | — |

Mudar o comportamento de uma instrução, ou criar uma nova, é só regravar as EEPROMs — nenhum fio muda. O
[[cap decodificador]] mostra o conteúdo real, byte a byte, e o [[cap ap-micro]] traz a tabela completa.

## Resumo

- Uma placa escreve, uma ou mais leem; a leitura acontece na borda de subida do CLK.
- O controle avança na borda de descida, dando meio período para os sinais se estabilizarem.
- Toda instrução: T0 = PC → MAR, T1 = RAM → IR e PC + 1; T2…T4 dependem do opcode.
- O microcódigo é uma tabela de 512 posições × 18 bits, em três EEPROMs endereçadas por (flags, opcode, passo).
