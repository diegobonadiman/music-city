"""
Passo 2 do pipeline: enriquece os scrobbles brutos com

  1. duração de cada faixa  (Last.fm -> MusicBrainz -> sem dado)
  2. tags de gênero de cada artista (Last.fm artist.getTopTags)

Tudo é guardado em cache/ e o script é retomável: se você interromper (Ctrl+C)
ou a rede cair, basta rodar de novo que ele continua de onde parou.
As faixas/artistas mais ouvidos são processados primeiro.

Uso:
    python pipeline/enrich.py --year 2026
    python pipeline/enrich.py --year 2026 --limit 20     # teste rápido
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import requests
from dotenv import load_dotenv

LASTFM_URL = "https://ws.audioscrobbler.com/2.0/"
MB_URL = "https://musicbrainz.org/ws/2/recording/{mbid}"

PAUSE_LASTFM = 0.25      # ~4 req/s
PAUSE_MB = 1.1           # MusicBrainz pede no máximo 1 req/s
MAX_RETRIES = 5
SAVE_EVERY = 50
TOP_TAGS_KEPT = 10

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = ROOT / "cache"
DURATIONS_FILE = CACHE_DIR / "durations.json"
TAGS_FILE = CACHE_DIR / "artist_tags.json"


# ----------------------------------------------------------------- utilidades

def load_json(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def save_json(path: Path, data: dict) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)  # gravação atômica: não corrompe o cache se for interrompido


def track_key(artist: str, track: str) -> str:
    return f"{artist}\t{track}"


def lastfm_call(params: dict) -> dict:
    """Chamada ao Last.fm com retry. Devolve o JSON (que pode conter 'error' definitivo, ex.: 6 = não encontrado)."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(LASTFM_URL, params=params, timeout=30)
            if resp.status_code == 429 or resp.status_code >= 500:
                raise requests.HTTPError(f"HTTP {resp.status_code}")
            resp.raise_for_status()
            data = resp.json()
            if data.get("error") in (8, 11, 16, 29):  # erros temporários / rate limit
                raise requests.HTTPError(f"Last.fm error {data['error']}: {data.get('message')}")
            return data
        except (requests.RequestException, ValueError) as exc:
            wait = 2 ** attempt
            print(f"  ! tentativa {attempt}/{MAX_RETRIES} falhou ({exc}); aguardando {wait}s")
            time.sleep(wait)
    raise RuntimeError("Falha repetida ao acessar o Last.fm.")


# ------------------------------------------------------------------- leitura

def read_scrobbles(year: int) -> tuple[Counter, Counter, dict]:
    """Devolve (plays por faixa, plays por artista, mbid conhecido por faixa)."""
    path = RAW_DIR / f"scrobbles_{year}.jsonl"
    if not path.exists():
        sys.exit(f"Arquivo não encontrado: {path}. Rode antes o fetch_scrobbles.py.")
    track_plays: Counter = Counter()
    artist_plays: Counter = Counter()
    mbids: dict[str, str] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            key = track_key(row["artist"], row["track"])
            track_plays[key] += 1
            artist_plays[row["artist"]] += 1
            if row.get("track_mbid") and key not in mbids:
                mbids[key] = row["track_mbid"]
    return track_plays, artist_plays, mbids


# ----------------------------------------------------------------- durações

def lastfm_duration(api_key: str, artist: str, track: str) -> int | None:
    data = lastfm_call({
        "method": "track.getInfo", "api_key": api_key, "format": "json",
        "artist": artist, "track": track, "autocorrect": 1,
    })
    if "error" in data:
        return None
    try:
        ms = int(data["track"].get("duration") or 0)
    except (KeyError, ValueError, TypeError):
        return None
    return ms if ms > 0 else None


def musicbrainz_duration(mbid: str, user_agent: str) -> int | None:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(
                MB_URL.format(mbid=mbid), params={"fmt": "json"},
                headers={"User-Agent": user_agent}, timeout=30,
            )
            if resp.status_code == 404:
                return None
            if resp.status_code in (429, 503):
                raise requests.HTTPError(f"HTTP {resp.status_code}")
            resp.raise_for_status()
            length = resp.json().get("length")
            return int(length) if length else None
        except (requests.RequestException, ValueError) as exc:
            wait = 2 ** attempt
            print(f"  ! MusicBrainz tentativa {attempt}/{MAX_RETRIES} falhou ({exc}); aguardando {wait}s")
            time.sleep(wait)
    return None


def enrich_durations(api_key, track_plays, mbids, user_agent, limit) -> dict:
    cache = load_json(DURATIONS_FILE)
    todo = [k for k, _ in track_plays.most_common() if k not in cache]
    if limit:
        todo = todo[:limit]
    print(f"\n[durações] {len(track_plays)} faixas únicas; {len(todo)} ainda sem consulta.")

    done = 0
    try:
        for key in todo:
            artist, track = key.split("\t", 1)
            ms, src = lastfm_duration(api_key, artist, track), "lastfm"
            time.sleep(PAUSE_LASTFM)
            if ms is None and key in mbids:
                ms, src = musicbrainz_duration(mbids[key], user_agent), "musicbrainz"
                time.sleep(PAUSE_MB)
            cache[key] = {"ms": ms, "src": src if ms else None}
            done += 1
            if done % SAVE_EVERY == 0:
                save_json(DURATIONS_FILE, cache)
                print(f"  {done}/{len(todo)} faixas consultadas")
    except KeyboardInterrupt:
        print("\nInterrompido; salvando o progresso...")
    finally:
        save_json(DURATIONS_FILE, cache)
    return cache


# -------------------------------------------------------------------- tags

def lastfm_artist_tags(api_key: str, artist: str) -> list[list]:
    data = lastfm_call({
        "method": "artist.getTopTags", "api_key": api_key, "format": "json",
        "artist": artist, "autocorrect": 1,
    })
    if "error" in data:
        return []
    tags = data.get("toptags", {}).get("tag", [])
    if isinstance(tags, dict):
        tags = [tags]
    return [[t["name"].lower(), int(t.get("count", 0))] for t in tags[:TOP_TAGS_KEPT]]


def enrich_tags(api_key, artist_plays, limit) -> dict:
    cache = load_json(TAGS_FILE)
    todo = [a for a, _ in artist_plays.most_common() if a not in cache]
    if limit:
        todo = todo[:limit]
    print(f"\n[tags] {len(artist_plays)} artistas únicos; {len(todo)} ainda sem consulta.")

    done = 0
    try:
        for artist in todo:
            cache[artist] = lastfm_artist_tags(api_key, artist)
            time.sleep(PAUSE_LASTFM)
            done += 1
            if done % SAVE_EVERY == 0:
                save_json(TAGS_FILE, cache)
                print(f"  {done}/{len(todo)} artistas consultados")
    except KeyboardInterrupt:
        print("\nInterrompido; salvando o progresso...")
    finally:
        save_json(TAGS_FILE, cache)
    return cache


# ---------------------------------------------------------------- relatório

def report(track_plays, artist_plays, durations, tags) -> None:
    total = sum(track_plays.values())
    known_plays = sum(n for k, n in track_plays.items() if durations.get(k, {}).get("ms"))
    by_src = Counter(v["src"] for v in durations.values() if v.get("ms"))
    print("\n" + "=" * 60)
    print(f"Scrobbles: {total} | faixas únicas: {len(track_plays)} | artistas: {len(artist_plays)}")
    print(f"Plays com duração conhecida: {known_plays}/{total} ({100 * known_plays / total:.0f}%)")
    print(f"Fonte das durações (faixas): {dict(by_src)}")

    print("\nTop 15 artistas por plays:")
    for artist, n in artist_plays.most_common(15):
        top = ", ".join(t for t, _ in tags.get(artist, [])[:3]) or "sem tags"
        print(f"  {n:4d}  {artist}  [{top}]")

    weighted: Counter = Counter()
    for artist, n in artist_plays.items():
        for tag, _ in tags.get(artist, [])[:5]:
            weighted[tag] += n
    print("\nTags mais frequentes (ponderadas pelos seus plays) - serão a base do mapa de gêneros:")
    for tag, w in weighted.most_common(40):
        print(f"  {w:5d}  {tag}")
    print("=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(description="Enriquece os scrobbles com durações e tags de gênero.")
    parser.add_argument("--year", type=int, default=time.localtime().tm_year)
    parser.add_argument("--limit", type=int, default=0, help="processa só N itens (para teste)")
    parser.add_argument("--skip-durations", action="store_true")
    parser.add_argument("--skip-tags", action="store_true")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    api_key = os.getenv("LASTFM_API_KEY")
    if not api_key:
        sys.exit("Defina LASTFM_API_KEY no arquivo .env.")
    contact = os.getenv("MUSICBRAINZ_CONTACT", "projeto pessoal")
    user_agent = f"lastfm-city/0.1 ({contact})"

    track_plays, artist_plays, mbids = read_scrobbles(args.year)

    durations = load_json(DURATIONS_FILE)
    tags = load_json(TAGS_FILE)
    if not args.skip_durations:
        durations = enrich_durations(api_key, track_plays, mbids, user_agent, args.limit)
    if not args.skip_tags:
        tags = enrich_tags(api_key, artist_plays, args.limit)

    report(track_plays, artist_plays, durations, tags)


if __name__ == "__main__":
    main()
