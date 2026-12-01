# Programas de exemplo {#programas}

<p class="resumo">Neste capítulo: os seis programas de exemplo do projeto, com a listagem montada (endereço, chaves,
byte e instrução), o resultado no display obtido pelo emulador, e a explicação de cada técnica — laço infinito,
variáveis na memória, troca de valores, máscaras e multiplicação por soma. No fim, os 14 programas de teste, um por
instrução.</p>

Em todas as listagens, as colunas **Chaves END** e **Chaves DADO** mostram as chaves DIP como ficam no painel
(azul = ligada), da esquerda para a direita. Os programas estão em `firmware/programas/`.

## 01 — Soma

```asm
; Soma 28 + 14 = 42 e mostra no display.
        LDA x       ; A <- 28
        ADD y       ; A <- A + 14
        OUT         ; display = 42
        HLT
x:      DB 28
y:      DB 14
```

{{programa:01-soma}}

{{saida:01-soma}}

O programa básico, executado ciclo a ciclo no [[cap ciclo]]. Os **rótulos** `x` e `y` viram endereços (4 e 5) na
montagem: quem escreve o programa não precisa contar posições.

## 02 — Subtração

{{programa:02-subtracao}}

{{saida:02-subtracao}}

Igual ao anterior com `SUB` no lugar de `ADD`. Para ver um resultado negativo, troque os valores (58 − 100) e ligue
o display em COM SINAL: aparece −42.

## 03 — Contador

{{programa:03-contador}}

{{saida:03-contador,400}}

O primeiro **laço**: `JMP laco` volta para o OUT, e o programa nunca termina. `LDI 0` zera A sem precisar de um dado
na memória. Depois de 255 vem 0, porque 255 + 1 = 256 não cabe em 8 bits: o contador "dá a volta" — é o círculo do
[[cap numeros]] andando na prática. Cada volta dura 3 instruções = 15 ciclos; a 141 Hz o display conta ≈9 números por
segundo, e a volta completa de 0 a 255 leva ≈27 s.

## 04 — Fibonacci

{{programa:04-fibonacci}}

{{saida:04-fibonacci,700}}

O programa usa as **16 posições** da memória: 13 de instruções e 3 de variáveis (x, y, z). A cada volta ele mostra x,
calcula z = x + y e "anda" a sequência: x ← y, y ← z. Como não há registrador livre para guardar valores
intermediários, tudo passa pela RAM com `STA` e `LDA`. Depois de 233, a soma 144 + 233 = 377 passa de 255 e vira
121: a sequência continua, mas "errada" — é o estouro em ação. Com a placa de *flags*, um `JC inicio` depois do
`ADD y` reiniciaria a sequência no estouro.

[[fig dip-04-fibonacci | O Fibonacci nas chaves: as 16 posições da RAM. | 72%]]

## 05 — Operações lógicas

{{programa:05-logica}}

{{saida:05-logica}}

Quatro operações lógicas com os mesmos operandos (F0h e 3Ch), como calculado no [[cap ula]]. O `LDA a` antes de cada
operação recarrega A, porque cada operação destrói o valor anterior. O programa ocupa 15 dos 16 bytes.

## 06 — Multiplicação por soma

{{programa:06-multiplica-por-soma}}

{{saida:06-multiplica-por-soma,400}}

Sem instrução de multiplicação, 7 × n é obtido somando 7 repetidamente: o display mostra a tabuada do 7. Sem *flags*,
o laço não sabe parar — depois de 252 (7 × 36) vem 259 − 256 = 3. Com o `JZ` ou `JC` habilitado pela placa de
*flags*, seria possível contar as voltas e multiplicar dois números quaisquer (um laço com um contador decrescente,
parando quando ele chega a zero).

## Os programas de teste

Cada instrução tem um programa curto em `firmware/programas/testes/` que exercita só ela. Com o computador montado,
eles são a forma mais rápida de achar um defeito: se `t08-and` falha e `t09-or` funciona, o problema está nas portas
AND da ULA (U5/U6) ou no sinal AL0.

{{testes}}

O script `firmware/ferramentas/testar.py` monta e executa todos eles no emulador e compara com o esperado (ver o
[[cap ferramentas]]).
