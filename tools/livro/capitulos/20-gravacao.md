# Gravação das EEPROMs {#gravacao}

<p class="resumo">Neste capítulo: os quatro arquivos binários e em qual chip cada um vai, como regerá-los, a
gravação com TL866II Plus ou XGecu T48 usando o programa livre minipro no Linux, a conferência e a alternativa sem
gravador.</p>

## Os quatro chips

O computador usa quatro AT28C16 (ou equivalentes: CAT28C16A, XLS2816, 2 KB, DIP-24 largo). Cada arquivo tem
exatamente 2048 bytes.

| Arquivo | Chip | Placa | Conteúdo |
|---|---|---|---|
| `firmware/microcodigo/EEPROM2.bin` | U1 | Decodificador de Controle | HLT PCI /JMP /PCO /MAI RMI /RMO /IRI |
| `firmware/microcodigo/EEPROM1.bin` | U2 | Decodificador de Controle | /IRO /ACO /ACI SUB AL1 AL0 /ALUO NOT |
| `firmware/microcodigo/EEPROM0.bin` | U3 | Decodificador de Controle | /BRI /ORI + 6 bits livres |
| `firmware/display/DISPLAY.bin` | U1 | Display Decimal | tabela binário → 7 segmentos |

[[fig docs/imagens/guia/08-eeproms.png | Os quatro chips e seus arquivos. Etiquete cada EEPROM depois de gravar. | 96%]]

<div class="atencao" markdown="1">
Atenção — use só os binários deste projeto

Os 11 sinais ativos em nível baixo já estão gravados invertidos ([[cap decodificador]]). Microcódigos de outros projetos,
feitos para placas com inversores entre a EEPROM e os módulos, ligariam os sinais ao contrário — e vários 74LS245
escreveriam ao mesmo tempo no barramento. E **etiquete os chips**: trocar U1, U2 e U3 de lugar não danifica nada,
mas faz o computador executar instruções absurdas e é muito difícil de diagnosticar.
</div>

## Regerando os binários

Os binários já vêm prontos no repositório. Depois de qualquer mudança no microcódigo ou na tabela do display:

```bash
cd firmware/microcodigo && python3 microcodigo.py   # EEPROM0/1/2.bin e .hex + tabela de instruções
cd ../display && python3 display.py                 # DISPLAY.bin e DISPLAY-com-zeros.bin
cd .. && python3 ferramentas/testar.py              # confere tudo com os 14 programas de teste
```

## Gravando com minipro (Linux)

O `minipro` é o programa livre para os gravadores TL866II Plus e XGecu T48. No Zorin OS, Ubuntu 23.04+ ou Debian 12+:

```bash
sudo apt install minipro
minipro -l | grep -i 28C16                           # nome exato do chip na lista
minipro -p "AT28C16" -w firmware/microcodigo/EEPROM2.bin    # chip U1 do Controle
minipro -p "AT28C16" -w firmware/microcodigo/EEPROM1.bin    # chip U2 do Controle
minipro -p "AT28C16" -w firmware/microcodigo/EEPROM0.bin    # chip U3 do Controle
minipro -p "AT28C16" -w firmware/display/DISPLAY.bin        # chip U1 do Display
```

O `minipro` grava e confere automaticamente. Para conferir de novo mais tarde, troque `-w` por `-m`. Como a 28C16 não
tem identificação eletrônica, se aparecer erro de ID acrescente `-y`. Se o pacote não existir na sua distribuição,
compile a partir do código-fonte (`gitlab.com/DavidGriffith/minipro`), instale as regras udev e reconecte o
gravador.

Coloque o chip no soquete ZIF com o **pino 1 do lado da alavanca**, alinhado com o fundo do soquete.

## Sem gravador

Uma 28C16 pode ser gravada por um Arduino com dois registradores de deslocamento 74HC595 (para os 11 bits de
endereço) e 8 pinos de dados, um circuito bastante difundido em projetos de computadores didáticos. Basta usar os
`.bin` deste projeto como dados. O Arduino é só a ferramenta de gravação: o computador continua sem nenhum
microcontrolador.

## Conferindo antes de montar

O emulador lê os mesmos `.bin` e executa qualquer programa sinal a sinal:

```bash
cd firmware
python3 ferramentas/emulador.py programas/01-soma.asm            # Saidas no display: [42]
python3 ferramentas/emulador.py programas/01-soma.asm --passos   # cada passo, sinais e barramento
```

Se o emulador dá o resultado certo com os arquivos que você gravou, qualquer diferença no hardware está na montagem,
não no microcódigo.
