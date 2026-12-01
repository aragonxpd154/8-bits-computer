# Montador, emulador e testes {#ferramentas}

<p class="resumo">Neste capítulo: a linguagem de montagem aceita pelo montador do projeto, a listagem que ele produz
para as chaves, o emulador que executa programas com os binários reais das EEPROMs e verifica o barramento, e o
script que testa o microcódigo inteiro.</p>

As três ferramentas são programas em Python 3 sem dependências externas, em `firmware/ferramentas/`. Rodam em
Linux, Windows ou macOS.

## A linguagem de montagem

Cada linha do programa fonte (`.asm`) ocupa um byte da RAM e tem a forma:

```asm
rotulo:  INSTRUCAO operando   ; comentário
```

| Elemento | Regras |
|---|---|
| Instruções | `NOP LDA LDI STA ADD SUB AND OR XOR NOT JMP JC JZ OUT HLT` (maiúsculas ou minúsculas); `ORL` = `OR` |
| Dado | `DB valor` grava um byte de 0 a 255 |
| Operando | decimal (`14`), hexadecimal (`0x0E` ou `0Eh`), binário (`0b1110` ou `1110b`) ou rótulo |
| Rótulo | `nome:` no início da linha; vale o endereço daquela linha |
| Diretivas | `.org N` (o próximo byte vai para o endereço N) · `.end` (fim do programa) |
| Comentário | tudo depois de `;` |

O montador recusa operandos fora de 0…15 e programas que passem do endereço 15, avisando a linha.

## Montando

```bash
cd firmware
python3 ferramentas/montador.py programas/01-soma.asm
```

```
End  Chaves-END  Chaves-DADO   Hex  Binario    Instrucao
     (4 3 2 1)   (8 7 6 5 4 3 2 1)
 0   ····        ···█·█··     14   00010100   LDA x
 1   ···█        ·█···█·█     45   01000101   ADD y
 2   ··█·        ███·····     E0   11100000   OUT
 3   ··██        ████····     F0   11110000   HLT
 4   ·█··        ···███··     1C   00011100   DB 28
 5   ·█·█        ····███·     0E   00001110   DB 14
█ = chave LIGADA (1)   · = chave DESLIGADA (0).  Chave 1 = bit 0 (direita).

programas/01-soma.bin gravado (16 bytes)
```

A listagem é a "receita" para as chaves: cada linha é uma gravação. O arquivo `.bin` de 16 bytes serve para o
emulador e para quem montar um carregador automático no futuro.

## Emulando

```bash
python3 ferramentas/emulador.py programas/01-soma.asm --passos
```

```
  T0 PC= 0 MAR= 0 IR=00 A=  0 B=  0 bus=  0  MAI PCO
  T1 PC= 0 MAR= 0 IR=00 A=  0 B=  0 bus= 20  IRI PCI RMO
  T2 PC= 1 MAR= 0 IR=14 A=  0 B=  0 bus=  4  IRO MAI
  T3 PC= 1 MAR= 4 IR=14 A=  0 B=  0 bus= 28  ACI RMO
  T4 PC= 1 MAR= 4 IR=14 A= 28 B=  0 bus=--
  ...
  T2 PC= 4 MAR= 3 IR=F0 A= 42 B= 14 bus=--  HLT
Saidas no display: [42]
Parou (HLT) - ciclos: 17
```

O emulador não "simula instruções": ele lê, a cada ciclo, os três bytes das EEPROMs no endereço formado por
(flags, opcode, passo), decodifica os sinais com a mesma máscara do hardware e aplica as transferências na ordem em
que o hardware as faz (subida do clock, depois descida). Duas verificações são feitas em todo ciclo:

- **conflito no barramento**: se mais de um sinal "out" estiver ativo, o emulador para com erro;
- **barramento flutuando**: se algum registrador tentar ler o barramento num passo em que ninguém escreve, também.

Sem `--passos`, ele mostra só os valores enviados ao display. A opção `--max N` limita o número de ciclos, para
programas com laço infinito.

## Testando o microcódigo

```bash
python3 ferramentas/testar.py
```

```
Testes das instrucoes
  OK   t01-lda              esperado [77]  obtido [77]
  ...
  OK   t14-nop              esperado [5]  obtido [5]
Exemplos do projeto
  OK    01-soma.asm                  saida [42] (HLT)
  ...
TODOS OS TESTES OK
```

Rode o teste depois de **qualquer** mudança em `microcodigo.py`. Ele monta os 14 programas de teste e os 6 exemplos,
executa no emulador com os binários recém-gerados e compara a saída com a esperada (`testes/esperado.json`). Se uma
instrução nova quebrou outra, ou se dois sinais "out" ficaram ativos juntos em algum passo, o teste aponta onde.

## Gerando este livro

O próprio livro é gerado a partir do repositório:

```bash
python3 tools/livro/figs.py     # gráficos de cálculo e simulações (matplotlib)
python3 tools/livro/build.py    # monta o PDF (WeasyPrint)
```

As tabelas de conectores, sinais, cabos, microcódigo e materiais são lidas da descrição das placas e dos binários
no momento da geração; os traços de execução vêm do emulador. Uma mudança no projeto reflete no livro na próxima
geração.
