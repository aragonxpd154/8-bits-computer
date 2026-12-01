# Documentação — Computador 8 Bits v3.0

> Projeto, esquemas, placas e documentação de **Marcos Silva dos Santos** (MarcosObel) — GPL-3.0.

🖼️ **[Guia visual passo a passo](GUIA-VISUAL-PASSO-A-PASSO.md)** — o caminho completo em diagramas.
PDFs: [guia visual](pdf/guia-visual-passo-a-passo.pdf) · [manual completo](pdf/manual-completo.pdf) ·
[esquema elétrico completo](../hardware/esquema-eletrico-completo.pdf) ·
[guia das placas (PDF)](pdf/guia-das-placas.pdf)

📗 **[Livro técnico (PDF)](pdf/livro-computador-8-bits.pdf)** — fundamentos, cálculos de projeto placa a placa, construção e operação com simulações.

| # | Documento | Conteúdo |
|---|---|---|
| 1 | [Arquitetura](01-arquitetura.md) | diagrama de blocos, módulos, ciclo de instrução, conjunto de instruções, tabela completa de sinais |
| 2 | [Revisão e correções](02-revisao-e-correcoes.md) | erros encontrados no projeto original e o que mudou na v3.0 |
| 3 | [Fabricação das placas](03-fabricacao-das-placas.md) | pedido no JLCPCB/PCBWay, o que a serigrafia mostra, conferência; apêndice para fazer em casa |
| 4 | [Montagem das placas](04-montagem-das-placas.md) | ordem de soldagem, polaridades e teste de cada placa |
| 5 | [Interligação e backplane](05-interligacao-e-backplane.md) | arranjo físico, alimentação e a tabela dos 58 cabos |
| 6 | [Gravação das EEPROMs](06-gravacao-das-eeproms.md) | microcódigo e display com `minipro` no Zorin OS |
| 7 | [Programação e uso](07-programacao-e-uso.md) | painel, montador, emulador, gravação manual da RAM, exemplos |
| 8 | [Testes e diagnóstico](08-testes-e-diagnostico.md) | subida do sistema por etapas e problemas comuns |
| — | [**Guia das placas**](placas/README.md) | uma página por placa: função, diagrama de funcionamento, esquema, 3D, conectores, componentes e teste |
| — | [Placas em 3D](3d/README.md) | visualizador interativo, modelos `.stl` (abrem no GitHub), `.glb` e `.step` |
| — | [Lista de materiais completa](lista-de-materiais-completa.md) | todos os componentes das 14 placas |
| — | [**Livro técnico (PDF)**](pdf/livro-computador-8-bits.pdf) | ≈200 páginas: história, portas lógicas e Karnaugh, TTL, cálculos de cada placa, temporização, construção, operação e simulações (fonte em `tools/livro/`) |
| — | [Esquema elétrico completo (PDF)](../hardware/esquema-eletrico-completo.pdf) | capa, diagrama de blocos e os 13 esquemáticos num único PDF |
