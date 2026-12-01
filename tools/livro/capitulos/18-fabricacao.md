# Fabricação e soldagem {#fabricacao}

<p class="resumo">Neste capítulo: os arquivos de fabricação de cada placa, como encomendar, o que conferir quando elas
chegam, a orientação de cada componente polarizado, a ordem de soldagem e o teste de alimentação sem CIs que evita
a maioria dos estragos.</p>

## As placas e seus arquivos

As 14 placas foram desenhadas no KiCad para fabricação profissional em **2 camadas com furo metalizado**, dentro das
regras mais baratas dos fabricantes: trilhas de 0,5 mm (0,9 mm na alimentação), isolação de 0,4 mm, vias de
0,8 mm e 4 furos M3 de fixação por placa. A serigrafia foi pensada para estudo: cada conector tem o nome e a
pinagem impressos, cada CI o código, cada resistor o valor e cada LED o sinal que mostra.

Cada placa tem uma pasta em `hardware/fabricacao/<placa>/`:

| Arquivo | Para quê |
|---|---|
| `<placa>-gerber.zip` | **o arquivo que vai para a fábrica** (Gerber RS-274X + furação Excellon) |
| `0-esquematico.pdf` | esquema elétrico (reproduzido no [[cap ap-esquemas]]) |
| `3-mascara-montagem-componentes.pdf` | guia de montagem em tamanho real — imprima e use na bancada |
| `7-mapa-de-furacao.pdf` | diâmetros e posições dos furos |
| `lista-de-materiais.csv` | componentes da placa |
| `relatorio-drc.txt` | verificação de regras do KiCad (zero erros) |
| `<placa>.step` | modelo 3D para encaixe mecânico |
| `1-`, `2-`, `4-`, `5-`, `6-…pdf` | camadas 1:1 e fotolitos, para conferência ou fabricação caseira |

[[fig docs/imagens/guia/02-pedido-das-placas.png | O pedido: um Gerber por placa, 2 camadas, FR-4 de 1,6 mm, cobre de 1 oz, sem montagem. | 96%]]

## Encomendando

Em qualquer fabricante (JLCPCB, PCBWay e similares), o procedimento é: enviar o `.zip` do Gerber, conferir o
tamanho detectado e escolher **2 camadas, FR-4, 1,6 mm, HASL, 1 oz, sem montagem**. A quantidade mínima costuma ser 5
placas de cada tipo. Fazer **um único pedido com as 14 placas** reduz o frete. O backplane (≈205 × 150 mm) e a ULA
(≈220 × 130 mm) passam de 100 × 100 mm e custam mais que as outras.

Quando as placas chegarem, confira antes de soldar qualquer coisa:

1. trilhas íntegras, furos abertos, serigrafia legível;
2. com o multímetro em continuidade, **+5 V e GND do conector de alimentação não podem apitar**.

## Orientação dos componentes

[[fig docs/imagens/guia/03-polaridade.png | Como identificar a orientação de cada componente polarizado. Em todas as placas, o pad quadrado marca o pino 1, o cátodo ou o positivo. | 96%]]

| Componente | Na placa | No componente |
|---|---|---|
| CI e soquete | pad quadrado = pino 1; chanfro no desenho | chanfro ou ponto = pino 1 |
| LED | pad quadrado = cátodo (K) | perna curta / lado chato = cátodo |
| Eletrolítico | pad quadrado = + | faixa "−" = negativo |
| Tântalo (C1 do Clock) | pad quadrado = + | **a marca indica o positivo** |
| Diodo 1N5822 | pad quadrado = cátodo | faixa = cátodo |
| Rede resistiva SIP | pad quadrado = pino 1 (comum) | ponto = pino 1 |
| Barra de pinos | pad quadrado = pino 1 | — |

## Ordem de soldagem

Solde do componente mais baixo para o mais alto, para que a placa fique apoiada na bancada enquanto você trabalha:

[[fig docs/imagens/guia/04-ordem-de-soldagem.png | Ordem de soldagem, do mais baixo ao mais alto. Os CIs só entram nos soquetes depois do teste de alimentação. | 96%]]

1. resistores e redes resistivas;
2. diodo (só no backplane);
3. **soquetes** em todos os CIs — principalmente nas EEPROMs, que serão regravadas;
4. capacitores cerâmicos de 100 nF;
5. LEDs (solde uma perna, alinhe a altura, solde a outra);
6. eletrolíticos e tântalo;
7. barras de pinos;
8. chaves, botões, potenciômetro e display.

As soldas são feitas pela face de baixo. Ferro a 330–360 °C; encoste a ponta no pad **e** no terminal por 1–2 s,
aplique o estanho, retire o estanho e depois o ferro. A solda boa é brilhante e côncava, como um pequeno vulcão.
Nos soquetes, solde primeiro dois cantos opostos, confira o assentamento e só então o resto. Limpe o fluxo com
álcool isopropílico ao terminar cada placa.

## O teste de alimentação sem CIs

Este teste leva um minuto por placa e evita o estrago mais caro da montagem: um CI ligado com curto ou polaridade
invertida.

[[fig docs/imagens/guia/05-teste-de-alimentacao.png | Teste de alimentação: com a placa sem CIs, 5 V no conector de alimentação e o multímetro em cada soquete. | 96%]]

1. Sem nenhum CI, ligue 5 V no conector de alimentação (J1: pinos 1–2 = +5 V, 3–4 = GND), de preferência por uma
   fonte com limite de corrente (≈100 mA).
2. Meça 5 V entre os pinos de alimentação de cada soquete:

| Encapsulamento | V<sub>CC</sub> | GND | CIs |
|---|---|---|---|
| DIP-8 | 8 | 1 | NE555 |
| DIP-14 | 14 | 7 | 74LS00, 04, 08, 32, 86, 132; NE556 |
| DIP-16 | 16 | 8 | 74LS138, 139, 153, 157, 161, 173, 283; 74S189 |
| DIP-20 | 20 | 10 | 74LS245, 74HCT541 |
| DIP-24 | 24 | 12 | AT28C16 |

3. Desligue, encaixe os CIs na orientação certa e ligue de novo, agora com limite de ≈500 mA. Toque cada CI: nenhum
   deve esquentar além de morno (os 74S189 e os 74LS245 são naturalmente mais quentes). Se algum esquentar, desligue
   na hora e procure CI invertido ou curto.

<div class="pratica" markdown="1">
Na prática — testando uma placa sozinha

Com jumpers macho-fêmea nas barras de pinos, cada placa pode ser testada antes de ir para a base: leve as entradas a
+5 V ou GND e observe os LEDs. Lembre que uma entrada TTL **desligada é lida como 1**; para testar o efeito de um
sinal ativo em 0 (como `/ACI`), ligue-o explicitamente ao GND. O [[cap subida]] descreve o teste de cada placa no
conjunto.
</div>
