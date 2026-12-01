# Diagnóstico de defeitos {#diagnostico}

<p class="resumo">Neste capítulo: um método em quatro passos para achar defeitos, a tabela de sintomas e causas
prováveis, e os defeitos típicos de cada placa — muitos deles explicados pelos cálculos da Parte II.</p>

## Método

1. **Isole.** Reproduza o defeito com o menor programa possível — de preferência o programa de teste da instrução
   suspeita (`t01` a `t14`).
2. **Compare com o emulador.** Clock em MANUAL, emulador com `--passos` ao lado. Avance até a primeira divergência.
3. **Leia a Palavra de Controle.** No passo divergente, os sinais ativos dizem quais placas deveriam ter agido. Se os
   sinais estão errados, o problema está no Decodificador, no IR (opcode) ou no contador de passos. Se os sinais estão
   certos mas o efeito não acontece, o problema está na placa de destino, no cabo ou no backplane.
4. **Meça.** Com o computador parado nesse passo, meça o sinal suspeito no conector de origem e no de destino. Um nível
   certo na origem e errado no destino é cabo; um nível errado na origem é a placa.

## Sintomas e causas

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Nada acende; PTC quente | fonte invertida ou curto | desligue; confira a polaridade (centro +); procure curto entre +5 V e GND |
| LED de energia fraco, CIs frios | fonte fraca ou cabo fino | meça 5 V no jack com carga; troque a fonte (≥ 2 A) |
| Clock não pisca | HLT solto (lido como 1 = parado) | ligue o cabo C_CLOCK ao backplane; para testar, aterre HLT |
| Clock pisca mas os passos não andam | /CLK não chega ao contador de passos | cabo C_FETCH; pino 2 do 74LS161 da placa de Passos |
| Passos não voltam a T0 | /Y5 não chega ao Reset, ou /STEPCLR não volta | cabos C_FETCH e C_RESET (pino 1 com pino 1) |
| Clock "pula" passos em MANUAL | toque longo no PASSO | toques curtos (o monoestável dura 120 ms) |
| Reset sempre ativo | botão em curto, C1 invertido, ou 74LS00 no lugar do 74LS132 com ruído | confira C1 e o botão; prefira o 74LS132 |
| Barramento com valor estranho, 74LS245 quentes | dois escrevendo ao mesmo tempo | EEPROMs trocadas (U1/U2/U3) ou com microcódigo de outro projeto; regrave |
| Instruções trocadas (LDA age como outra) | opcode invertido | cabo IR → Decodificador deve ser reto (OP3 no pino 1 dos dois lados) |
| A ULA só faz XOR | AL0/AL1 não chegam (lidos como 1) | cabo C_ALU1 |
| Subtração erra por 1 | o +1 (carry de entrada) não chega | U18 e o pino 7 de U2 (74LS283) |
| RAM grava sozinha ou perde dados | pulso de escrita ruidoso | C13 = 1 nF e R18 = 1 kΩ (nunca 10 kΩ); desacoplamento do 74S189 |
| RAM muda de modo sozinha | THR do 555 da chave PROG/RUN solto (placa antiga) | v3.0: THR no GND |
| Chaves DIP sem efeito | rede resistiva invertida | o pino comum (ponto) vai no pad quadrado |
| Chave DIP ligada lida como 0 | pull-down alto demais | redes de 1 kΩ ([[cap ttl]]) |
| Display apagado | display de ânodo comum; EEPROM do display vazia | use cátodo comum; grave `DISPLAY.bin` |
| Display fraco, "8" mais fraco que "1" | limitação do 74LS139 ([[cap display]]) | display de alto brilho ou drivers de dígito |
| Display tremendo ou com fantasma | varredura fora da faixa | R10/C5 (padrão 100 kΩ/15 nF ≈ 478 Hz) |
| Falhas aleatórias em velocidade alta | ruído de alimentação | cabos curtos; 100 µF extra no J1 das placas pesadas (RAM, ULA) |
| Programa "enlouquece" depois de um tempo | o PC passou do fim e executou dados | termine com HLT ou JMP |

## Defeitos que os cálculos explicam

Muitos defeitos "misteriosos" de computadores TTL feitos em casa são violações dos limites estudados na Parte II:

- **Pull-down alto demais** numa entrada 74LS ([[cap ttl]]): a entrada fica sempre em 1. Foi o defeito do reset do
  projeto anterior.
- **Fan-out excedido** numa saída fraca: o nível 0 sobe, a margem de ruído some e o circuito falha só às vezes —
  geralmente quando muitos LEDs estão acesos (mais ruído na alimentação). Foi o caso de SUB e NOT ligados direto à
  EEPROM.
- **Briga no barramento** ([[cap ttl]]): CIs quentes e valores impossíveis. Foi o microcódigo antigo sem a máscara de
  sinais ativos em 0.
- **Entrada flutuando**: comportamento que muda ao aproximar a mão. Foram o THR do 555 da RAM e as entradas de carga
  do contador de passos.

<div class="pratica" markdown="1">
Na prática — trocar CIs entre placas

As placas de registrador (A, B, IR, OUT) usam os mesmos 74LS173 e 74LS245. Se um registrador falha, trocar o CI com o
de outro registrador que funciona diz em segundos se o defeito é do CI (o defeito muda de placa) ou da placa (o
defeito fica). O mesmo vale para os 74LS157 da RAM e os 74LS153 da ULA.
</div>
