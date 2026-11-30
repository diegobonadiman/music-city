# scripts/

Coloque aqui o pipeline de dados, na ordem de execução:

1. `fetch_scrobbles.py`: baixa os scrobbles do ano para `data/raw/scrobbles_AAAA.jsonl`
2. `enrich.py`: durações e tags de gênero (usa `cache/`)
3. `genres.yml` + `build_year.py`: agrupa em gêneros e gera `data/processed/AAAA.json`

Antes do primeiro commit, confira que nenhum script tem a chave da API escrita no código (use o `.env`).
