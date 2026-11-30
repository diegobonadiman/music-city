# Cidade da Música · Last.fm Wrapped

Um "wrapped" do Last.fm como **cidade 3D interativa**: cada prédio é um gênero, cada andar é um artista (o mais ouvido no topo) e o pódio é o "Outros". A altura vem dos minutos ouvidos no ano.

> Demo: `https://SEU_USUARIO.github.io/NOME_DO_REPO/` (depois de ativar o GitHub Pages)

## Como usar a visualização
Arraste para orbitar, role ou pince para dar zoom, passe o cursor num andar para ver o artista e **clique** para abrir os detalhes (minutos, reproduções, % do gênero e as músicas mais ouvidas). O botão "Vista isométrica" volta ao ângulo inicial.

## Rodar localmente
Na raiz do projeto (o site lê `../data/processed/AAAA.json`, então o servidor precisa estar na raiz):
```powershell
python -m http.server
# abra http://localhost:8000/web/        (outro ano: ?ano=2025)
```

## Estrutura
```
web/            site (three.js): index.html, css/, js/app.js
data/processed/ JSON final por ano (vai para o GitHub)
data/raw/       scrobbles brutos (ignorado pelo git)
cache/          caches da API (ignorado pelo git)
scripts/        pipeline de dados (extração, enriquecimento, build)
tools/          gerador do kit de ilustrações 2D (SVG)
art/svg-kit/    peças 2D geradas + preview
docs/           notas de arte e fluxo Revit/Affinity
```

## Pipeline de dados
`fetch_scrobbles.py` → `enrich.py` → `build_year.py` (com `genres.yml`) → `data/processed/AAAA.json`. Veja `scripts/README.md`. Copie `.env.example` para `.env` e preencha com a sua chave do Last.fm.

## Publicar no GitHub Pages
1. Crie o repositório e envie o projeto.
2. Em **Settings → Pages**, escolha *Deploy from a branch*, branch `main`, pasta `/ (root)`.
3. O `index.html` da raiz redireciona para `web/`.

## Privacidade
Só o resultado agregado (`data/processed/`) é publicado. O histórico bruto de scrobbles e os caches ficam fora do git (`.gitignore`). Nunca envie a chave da API.

## Licença
MIT (ver `LICENSE`). Bibliotecas: [three.js](https://threejs.org) via jsDelivr.
