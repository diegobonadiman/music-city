"""
Extrai os scrobbles de um ano do Last.fm e salva em data/raw/scrobbles_<ano>.jsonl.

- Incremental: se o arquivo já existe, busca só o que veio depois do último scrobble.
- Limites do ano calculados no fuso America/Sao_Paulo (configurável).
- Ignora "now playing" e deduplica por (timestamp, artista, faixa).

Uso:
    python pipeline/fetch_scrobbles.py --year 2026
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv

API_URL = "https://ws.audioscrobbler.com/2.0/"
PAGE_SIZE = 200          # máximo permitido pelo Last.fm
PAUSE = 0.25             # ~4 req/s, abaixo do limite informal de 5 req/s
MAX_RETRIES = 5

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"


def year_bounds(year: int, tz_name: str) -> tuple[int, int]:
    """Retorna (from, to) em timestamp UNIX para o ano inteiro no fuso informado."""
    tz = ZoneInfo(tz_name)
    start = datetime(year, 1, 1, 0, 0, 0, tzinfo=tz)
    end = datetime(year, 12, 31, 23, 59, 59, tzinfo=tz)
    return int(start.timestamp()), int(end.timestamp())


def api_get(params: dict) -> dict:
    """GET com retry e backoff exponencial."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(API_URL, params=params, timeout=30)
            if resp.status_code == 429 or resp.status_code >= 500:
                raise requests.HTTPError(f"HTTP {resp.status_code}")
            resp.raise_for_status()
            data = resp.json()
            if "error" in data:
                # 29 = rate limit; 8/11/16 = erros temporários do serviço
                if data["error"] in (8, 11, 16, 29):
                    raise requests.HTTPError(f"Last.fm error {data['error']}: {data.get('message')}")
                sys.exit(f"Erro da API Last.fm {data['error']}: {data.get('message')}")
            return data
        except (requests.RequestException, ValueError) as exc:
            wait = 2 ** attempt
            print(f"  ! tentativa {attempt}/{MAX_RETRIES} falhou ({exc}); aguardando {wait}s")
            time.sleep(wait)
    sys.exit("Falha repetida ao acessar a API do Last.fm.")


def parse_track(t: dict) -> dict | None:
    """Converte um item do Last.fm no formato enxuto do projeto. Retorna None para now playing."""
    if t.get("@attr", {}).get("nowplaying") == "true":
        return None
    date = t.get("date")
    if not date:
        return None
    return {
        "ts": int(date["uts"]),
        "artist": t["artist"]["#text"],
        "artist_mbid": t["artist"].get("mbid") or None,
        "track": t["name"],
        "track_mbid": t.get("mbid") or None,
        "album": t.get("album", {}).get("#text") or None,
    }


def load_existing(path: Path) -> tuple[set[tuple], int]:
    """Lê o arquivo bruto existente: devolve chaves de dedup e o maior timestamp."""
    keys: set[tuple] = set()
    max_ts = 0
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                keys.add((row["ts"], row["artist"], row["track"]))
                max_ts = max(max_ts, row["ts"])
    return keys, max_ts


def main() -> None:
    parser = argparse.ArgumentParser(description="Extrai scrobbles do Last.fm para um ano.")
    parser.add_argument("--year", type=int, default=datetime.now().year)
    parser.add_argument("--tz", default="America/Sao_Paulo")
    parser.add_argument("--full", action="store_true", help="ignora o cache e busca o ano inteiro")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    api_key = os.getenv("LASTFM_API_KEY")
    user = os.getenv("LASTFM_USER")
    if not api_key or not user:
        sys.exit("Defina LASTFM_API_KEY e LASTFM_USER no arquivo .env (veja .env.example).")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RAW_DIR / f"scrobbles_{args.year}.jsonl"

    ts_from, ts_to = year_bounds(args.year, args.tz)
    seen, max_ts = (set(), 0) if args.full else load_existing(out_path)
    if max_ts:
        ts_from = max(ts_from, max_ts + 1)
        print(f"Cache encontrado: {len(seen)} scrobbles; continuando a partir de ts={ts_from}.")
    if args.full and out_path.exists():
        out_path.unlink()

    params = {
        "method": "user.getrecenttracks",
        "user": user,
        "api_key": api_key,
        "format": "json",
        "limit": PAGE_SIZE,
        "from": ts_from,
        "to": ts_to,
        "page": 1,
    }

    first = api_get(params)["recenttracks"]
    total_pages = int(first["@attr"]["totalPages"])
    total = int(first["@attr"]["total"])
    print(f"Ano {args.year}: {total} scrobbles novos em {total_pages} página(s).")
    if total == 0:
        print("Nada novo para baixar.")
        return

    added = 0
    with out_path.open("a", encoding="utf-8") as f:
        for page in range(1, total_pages + 1):
            data = first if page == 1 else api_get({**params, "page": page})["recenttracks"]
            tracks = data.get("track", [])
            if isinstance(tracks, dict):  # página com um único item vem como dict
                tracks = [tracks]
            for t in tracks:
                row = parse_track(t)
                if row is None:
                    continue
                key = (row["ts"], row["artist"], row["track"])
                if key in seen:
                    continue
                seen.add(key)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                added += 1
            print(f"  página {page}/{total_pages} ok ({added} adicionados)")
            time.sleep(PAUSE)

    print(f"Concluído: {added} scrobbles gravados em {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
