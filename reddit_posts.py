#!/usr/bin/env python3
"""Descarga TODOS los posts de un subreddit en un rango de fechas (Arctic Shift, sin búsqueda de texto,
que es lo que daba timeout). Guarda datos/reddit/<sub>_<año>.csv.gz con id, fecha, título, texto (500 car.), score.
Uso: python reddit_posts.py Shortsqueeze 2020-01-01 2026-12-17"""
import sys, time, csv, gzip, datetime as dt
from pathlib import Path
import requests

API = "https://arctic-shift.photon-reddit.com/api/posts/search"
OUT = Path(__file__).resolve().parent / "datos" / "reddit"


def ts(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


def main():
    sub, desde, hasta = sys.argv[1], ts(sys.argv[2]), ts(sys.argv[3])
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session(); s.headers["User-Agent"] = "menciones-meme-historico/1.0"
    after, filas, err, t0 = desde, {}, 0, time.time()
    while after < hasta:
        try:
            r = s.get(API, params={"subreddit": sub, "after": after, "before": hasta, "limit": 100, "sort": "asc",
                                   "fields": "id,created_utc,title,selftext,score,num_comments,author"}, timeout=60)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:150]}")
            data = r.json().get("data") or []
            err = 0
        except Exception as e:
            err += 1
            print("error", e, flush=True)
            if err > 30:
                break
            time.sleep(min(60, 5 * err)); continue
        if not data:
            break
        for d in data:
            y = dt.datetime.fromtimestamp(int(d["created_utc"]), dt.timezone.utc).year
            filas.setdefault(y, []).append([d.get("id"), int(d["created_utc"]), (d.get("title") or "").replace("\n", " "),
                                            (d.get("selftext") or "")[:500].replace("\n", " "), d.get("score"),
                                            d.get("num_comments"), d.get("author")])
        nuevo = int(data[-1]["created_utc"])
        if nuevo <= after:
            nuevo = after + 1
        after = nuevo
        n = sum(len(v) for v in filas.values())
        if n % 20000 < 100:
            guardar(sub, filas)  # guardado parcial por si se corta por tiempo
        if n % 5000 < 100:
            print(dt.datetime.fromtimestamp(after, dt.timezone.utc).date(), n, f"{time.time() - t0:.0f}s", flush=True)
        time.sleep(0.3)
    guardar(sub, filas)


def guardar(sub, filas):
    for y, f in filas.items():
        with gzip.open(OUT / f"{sub}_{y}.csv.gz", "wt", newline="", encoding="utf-8") as g:
            w = csv.writer(g); w.writerow(["id", "created_utc", "title", "selftext", "score", "num_comments", "author"])
            w.writerows(f)
        print("guardado", sub, y, len(f), flush=True)


if __name__ == "__main__":
    main()
