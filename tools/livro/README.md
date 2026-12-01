# Livro técnico — código-fonte

Gera `docs/pdf/livro-computador-8-bits.pdf`.

```bash
pip install weasyprint markdown matplotlib numpy     # uma vez
python3 tools/livro/figs.py     # gráficos de cálculo e simulações -> tools/livro/_build/img/
python3 tools/livro/portas.py   # diagramas de portas lógicas e mapas de Karnaugh
python3 tools/livro/historia.py # linha do tempo, Lei de Moore, von Neumann, pipeline, microcontrolador
python3 tools/livro/build.py    # monta o PDF
```

- `capitulos/*.md` — texto (Markdown + HTML). Atalhos: `[[fig arquivo | legenda | largura]]`,
  `[[esquema pasta | título]]`, `[[cap chave]]` (referência a capítulo), `{{gerador:arg}}` (tabelas geradas dos
  dados do projeto: conectores, bom, sinais, cabos, microcodigo, traco, programa, saida, display, hexdump…) e
  `$$ … $$` para equações.
- `estilo.css` — diagramação (A4, frente e verso).
- `figs.py` — todas as figuras calculadas (555, RC, LEDs, consumo, temporização) e as simulações do emulador.

Fontes usadas: Crimson Text, Fira Sans e DejaVu Sans Mono (Google Fonts / pacotes da distribuição).

Autor: Marcos Silva dos Santos (MarcosObel) — GPL-3.0.
