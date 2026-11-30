# Arte: como as ilustrações são feitas

O visual segue um **kit modular**: cada gênero tem um pódio ("Outros"), andares (um por artista) e um topo.

- **Projeção 2D:** isométrica 2:1, tijolo de 120×60. Quadra de 216 de largura, rua entre quadras = 55% da quadra.
- **Andar:** `pé → corpo → cabeça`. O corpo tem altura variável (esticar ou repetir a cada 24 px); pé e cabeça são fixos.
- **Altura:** `h = 8 + 28·√(min / min_máx_global)`, de 8 a 36; artista #1 no topo.
- **Pódio:** `hp = 16 + 30·√(Outros / maior_Outros)`, com os minutos do item "Outros (N artistas)".
- **Estilos:** o `style` de cada gênero no JSON define paleta, fachadas, topo e pódio (ver `ESTILOS` em `tools/gen_music_city.py` e `ST`/`PD` em `web/js/app.js`).

## Regenerar o kit 2D (SVG)
```
python tools/gen_music_city.py
```
Gera `art/svg-kit/` (peças por gênero, `manifest.json`, `preview.html`).

## Fluxo Revit → Affinity (opcional)
1. Modelar cada módulo no Revit com a vista 3D ortográfica travada (mesma projeção).
2. Exportar em PDF vetorial e refinar no Affinity (três tons por volume, oclusão nas juntas, detalhes de escala humana).
3. Exportar SVG por prancheta e referenciar no `manifest.json`.
