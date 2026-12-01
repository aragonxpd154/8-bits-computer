# Conteúdo da EEPROM do display {#ap-display}

Endereço = 1024 × modo + 256 × dígito + valor. Dados: bit 7 = ponto, bit 6 = a, bit 5 = b … bit 0 = g.

| Algarismo | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | − | apagado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Byte | 7E | 30 | 6D | 79 | 33 | 5B | 5F | 70 | 7F | 7B | 01 | 00 |

## Primeiros 256 bytes: unidades, modo sem sinal {.sem-num}

O endereço *v* contém o desenho do algarismo das unidades de *v*. A sequência 7E 30 6D 79 33 5B 5F 70 7F 7B se repete
a cada 10 valores.

{{hexdump:firmware/display/DISPLAY.bin,0,256}}

## Dezenas, modo sem sinal (256…511) {.sem-num}

Os valores 0 a 9 têm a dezena apagada (00); de 10 a 99 aparece o algarismo das dezenas; a partir de 100, a dezena
volta a ser desenhada mesmo quando é zero (100 → "1 0 0").

{{hexdump:firmware/display/DISPLAY.bin,0x100,128}}
