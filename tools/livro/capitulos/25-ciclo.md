# Execução ciclo a ciclo {#ciclo}

<p class="resumo">Neste capítulo: a calculadora do capítulo anterior executada passo a passo — a tabela completa do
emulador com sinais, barramento e registradores em cada ciclo, as formas de onda, e o que cada LED do painel mostra
em cada momento. É o capítulo para ler com o computador em MANUAL ao lado.</p>

## Como ler a tabela

A tabela abaixo foi produzida pelo emulador do projeto, que lê os mesmos `EEPROM0/1/2.bin` gravados nos chips e
executa o programa sinal a sinal. Cada linha é um ciclo de clock e mostra o estado **durante** o passo, isto é, logo
antes da borda de subida que o executa:

- **Sinais ativos**: os LEDs acesos da Palavra de Controle;
- **Barramento**: o valor nos LEDs vermelhos do backplane (— = ninguém escreve; LEDs apagados);
- **PC, MAR, IR, A, B, OUT**: o conteúdo dos registradores nesse momento. Os efeitos da transferência aparecem na
  linha seguinte.

Nos passos de busca (T0 e T1) o IR ainda contém a instrução **anterior**; a coluna "Executando" fica em branco até a
nova instrução chegar ao IR, no fim de T1.

{{traco:calculadora}}

## Instrução por instrução

### `LDA 14` (ciclos 1 a 5)

- **Ciclo 1, T0 — `PCO MAI`.** O PC (0) vai para o barramento e o MAR o copia. Painel: barramento 0000 0000 (LEDs
  apagados, mas agora por ser zero, não por flutuar), PC = 0.
- **Ciclo 2, T1 — `RMO IRI PCI`.** A RAM entrega RAM[0] = 1Eh = 30 ao barramento: LEDs `0001 1110`. Na borda, o IR
  copia 1Eh e o PC passa a 1. Repare que o barramento mostra a instrução **inteira** — opcode e operando.
- **Ciclo 3, T2 — `IRO MAI`.** O IR devolve só o operando, 14 (`0000 1110`); o MAR o copia. Agora a RAM aponta para o
  primeiro número: os LEDs verdes da RAM mostram 28.
- **Ciclo 4, T3 — `RMO ACI`.** RAM[14] = 28 vai ao barramento e ao registrador A.
- **Ciclo 5, T4 — vazio.** LDA só precisa de dois passos de execução. Nenhum LED da Palavra de Controle aceso,
  barramento flutuando. O ciclo é desperdiçado, mas o contador de passos sempre vai até o 5.

### `ADD 15` (ciclos 6 a 10)

- **Ciclos 6 e 7 — busca.** Igual à anterior: o MAR recebe 1, o IR recebe 4Fh = 79, o PC vai a 2.
- **Ciclo 8, T2 — `IRO MAI`.** MAR ← 15.
- **Ciclo 9, T3 — `RMO BRI`.** RAM[15] = 14 → registrador B. Assim que B muda (na borda), os LEDs da ULA mudam
  sozinhos para 42 — a ULA calcula continuamente.
- **Ciclo 10, T4 — `ALU ACI`.** O resultado da ULA, 42 (`0010 1010`), vai para o barramento e é copiado em A. Depois
  da borda, os LEDs da ULA mudam de novo, para 42 + 14 = 56, porque A mudou — mas nada mais copia esse valor.

### `OUT` (ciclos 11 a 15)

- **Ciclo 13, T2 — `ACO ORI`.** A escreve 42 no barramento e o registrador de saída o copia: o display mostra **42**.
- **Ciclos 14 e 15 — vazios.**

### `HLT` (ciclos 16 a 18)

- **Ciclo 18, T2 — `HLT`.** O sinal HLT bloqueia o clock (CLK fica em 0). O computador congela com o display em 42 e
  todos os LEDs mostrando o estado final: PC = 4, IR = F0h, A = 42, B = 14.

## As formas de onda

O mesmo programa, desenhado como num analisador lógico: cada linha é um sinal de controle (1 = ativo); no alto
estão o clock e o passo, e embaixo o barramento e os registradores A, B e PC em cada ciclo.

[[fig onda-calculadora | Formas de onda da calculadora (simulação com os binários reais). Os passos de busca (PCO MAI, depois RMO IRI PCI) se repetem no início de cada instrução; nos passos vazios nenhum sinal está ativo. | 100%]]

Algumas observações que a figura deixa evidentes:

1. **Nunca há dois "out" ao mesmo tempo.** Em cada coluna, no máximo um entre PCO, RMO, IRO, ACO e ALU está ativo
   — é a regra do barramento, e o emulador a verifica em todos os ciclos de todos os programas de teste.
2. **MAI aparece em quase toda instrução duas vezes**: uma na busca (endereço da instrução) e outra na execução
   (endereço do dado). O MAR é o registrador mais "ocupado" do computador.
3. **Os passos vazios** (colunas sem nenhum sinal) são 3 dos 17 ciclos executados, e em programas com
muitas instruções curtas (LDI, OUT, JMP) chegam a 40 %.

## O programa 01-soma

O programa de exemplo `01-soma.asm` faz a mesma conta com os dados logo depois do HLT (endereços 4 e 5) em vez de 14
e 15. As formas de onda são idênticas, mudando apenas os endereços que passam pelo barramento:

[[fig onda-soma | Formas de onda do programa 01-soma.asm. Compare com a figura anterior: mesmos sinais, endereços de dados 4 e 5. | 100%]]

## Repetindo no seu computador

Com o computador montado e o programa gravado:

1. Clock em MANUAL, RAM em RUN, RESET.
2. Abra no seu computador a saída do emulador (`emulador.py … --passos`) ou este capítulo.
3. A cada toque de PASSO, compare: passo (LEDs T0…T4), barramento, PC, MAR (LEDs amarelos da RAM), IR, A, B.
4. Na primeira divergência, pare. O sinal ativo naquele passo diz qual placa deveria ter agido, e o [[cap diagnostico]]
   diz o que verificar.
