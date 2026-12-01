# Tabela completa do microcódigo {#ap-micro}

Para cada instrução (linha) e passo (coluna): os sinais ativos e os três bytes gravados — **EEPROM2 EEPROM1 EEPROM0**
—, lidos diretamente dos arquivos `firmware/microcodigo/EEPROM*.bin` no endereço 8 × opcode + passo, com CF = ZF = 0.
O passo vazio é **3B E2 C0**. Para JC (B) e JZ (C) com a flag em 1, o passo T2 vale **1B 62 C0** (`JMP IRO`) nos
endereços 0DAh (JC, CF = 1) e 162h (JZ, ZF = 1).

{{microcodigo}}

## Mapa de bits {.sem-num}

| EEPROM | IO7 | IO6 | IO5 | IO4 | IO3 | IO2 | IO1 | IO0 | Máscara |
|---|---|---|---|---|---|---|---|---|---|
| EEPROM2 (U1) | HLT | PCI | /JMP | /PCO | /MAI | RMI | /RMO | /IRI | 3Bh |
| EEPROM1 (U2) | /IRO | /ACO | /ACI | SUB | AL1 | AL0 | /ALUO | NOT | E2h |
| EEPROM0 (U3) | /BRI | /ORI | E0_5 | E0_4 | — | — | — | — | C0h |
