# Programando pelas chaves: a calculadora {#programando}

<p class="resumo">Neste capítulo: o procedimento completo para gravar um programa na RAM pelas chaves DIP, conferir
e executar; uma "calculadora" de soma e subtração em 4 instruções e 2 dados, em que para fazer outra conta basta
mudar dois bytes; e como ler resultados negativos e estouros.</p>

## O computador não tem teclado

Não existe uma forma de "digitar 28 + 14": o computador só faz o que um programa manda. Mas um programa de **quatro
instruções** transforma o computador numa calculadora de soma e subtração, e depois de gravado uma vez, fazer outra
conta é só mudar os dois números.

| Endereço | Instrução | Byte | Função |
|---|---|---|---|
| 0 | `LDA 14` | 1Eh = 0001 1110 | A ← primeiro número (endereço 14) |
| 1 | `ADD 15` | 4Fh = 0100 1111 | A ← A + segundo número (endereço 15) |
| 2 | `OUT` | E0h = 1110 0000 | mostra A no display |
| 3 | `HLT` | F0h = 1111 0000 | para |
| 14 | dado | 28 = 0001 1100 | primeiro número |
| 15 | dado | 14 = 0000 1110 | segundo número |

[[fig dip-calculadora | As seis posições da calculadora como ficam nas chaves: à esquerda as chaves END (4 3 2 1), à direita as chaves DADO (8 … 1). Azul = chave ligada. | 96%]]

Os endereços 4 a 13 ficam sem uso. Por que os números foram colocados no fim (14 e 15), e não logo depois do HLT?
Porque assim o programa nunca muda de lugar: para qualquer conta, as quatro primeiras posições ficam iguais.

## Gravando, passo a passo

[[fig docs/imagens/guia/10-programar-a-ram.png | Gravação pelas chaves: endereço nas chaves END, byte nas chaves DADO, botão GRAVAR. | 96%]]

1. **Clock em MANUAL** — assim nada roda enquanto você grava.
2. **RAM em PROG** — o LED vermelho acende. Os LEDs amarelos passam a mostrar as chaves END e os verdes, o conteúdo
   da RAM nesse endereço.
3. Para cada linha da tabela:
   1. ajuste as chaves **END** (4 3 2 1 = A3 A2 A1 A0);
   2. ajuste as chaves **DADO** (8 … 1 = D7 … D0);
   3. aperte **GRAVAR** — os LEDs verdes passam a mostrar o byte que você acabou de gravar.
4. **Confira**: volte por todos os endereços usados, só mudando as chaves END (sem apertar GRAVAR), e compare os LEDs
   verdes com a tabela.
5. **RAM em RUN** (LED verde), **RESET** e **clock em AUTO** — ou continue em MANUAL, dando PASSO, para acompanhar.

O display mostra **42** e o clock para. São 17 ciclos de clock: a ≈3 Hz, cerca de 5 segundos.

<div class="calc" markdown="1">
Cálculo — gravando o 28 sem tabela

Pesos dos bits, da chave 8 à chave 1: 128 64 32 16 8 4 2 1.

28 = 16 + 8 + 4 → chaves **5, 4 e 3** ligadas, as outras desligadas: 0001 1100.

14 = 8 + 4 + 2 → chaves **4, 3 e 2** ligadas: 0000 1110.

Para não errar a posição, leia as chaves sempre da esquerda para a direita como se fosse o número escrito:
`0001 1100` — a primeira chave ligada é a quarta da esquerda para a direita, que é a chave 5.
</div>

## Outra conta: mude só os dados

Para calcular 75 + 50, grave 75 (0100 1011) no endereço 14 e 50 (0011 0010) no endereço 15, aperte RESET e rode. As
posições 0 a 3 continuam as mesmas.

## Subtração: mude uma instrução

Trocando `ADD 15` (4Fh) por `SUB 15` (**5Fh** = 0101 1111) no endereço 1, a calculadora subtrai. Só **uma chave**
muda: a chave 5 (bit 4) liga — 0100 1111 vira 0101 1111.

[[fig dip-subtracao | A calculadora de subtração com 5 e 9: só o endereço 1 e os dados mudam. | 96%]]

Com 5 − 9, o display mostra **252** no modo SEM SINAL e **−4** no modo COM SINAL. Os dois estão certos: 252 é o padrão
1111 1100 lido como número de 0 a 255, e −4 é o mesmo padrão lido em complemento de dois ([[cap numeros]]). Quem decide é
a chave do display — o computador não sabe se o número "tem sinal".

## Limites da calculadora

| Situação | O que acontece | Exemplo |
|---|---|---|
| Soma até 255 | resultado correto | 200 + 55 = 255 |
| Soma acima de 255 | o resultado "dá a volta": soma − 256 | 200 + 100 → 44 |
| Subtração com resultado negativo | complemento de dois | 5 − 9 → 252 (−4 com sinal) |
| Números com sinal (−128…127) | a mesma soma serve; ligue COM SINAL | −20 (EC h) + 50 → 30 |
| Resultado com sinal fora de −128…127 | estouro com sinal | 100 + 50 → −106 |

Como ainda não existe a placa de *flags*, o computador não "avisa" o estouro. Ele aparece só como um número
inesperado. (O carry existe na ULA, no pino CARRY, e uma ponta de prova lógica nele mostra se a soma passou de 255.)

<div class="pratica" markdown="1">
Na prática — gravar −20

Em complemento de dois, −20 = 256 − 20 = 236 = 1110 1100. Grave 236 nas chaves; com o display em COM SINAL, a
calculadora trata o número como −20. Uma regra rápida: escreva +20 em binário (0001 0100), inverta todos os bits
(1110 1011) e some 1 (1110 1100).
</div>

## Atalho: números pequenos com LDI

Se os dois números são de 0 a 15, dá para usar `LDI` (carrega imediato) e economizar a posição de memória do primeiro:
`LDI 9` (29h), `ADD 15`, `OUT`, `HLT`, com o segundo número no endereço 15. O operando de LDI tem só 4 bits, por isso
o limite de 15.
