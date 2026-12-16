#!/usr/bin/env python3
"""Descarga histórico de menciones en Reddit (posts y comentarios) vía Arctic Shift
y las agrega por hora. Uso:
  python historico_reddit.py --tickers BYND --nombres "beyond meat" --desde 2026-11-01 --hasta 2026-12-17
Salida: datos/historico/<TICKER>_raw.csv y <TICKER>_hora.csv"""
import argparse, csv, re, time, datetime as dt, sys
from pathlib import Path
import requests

API = "https://arctic-shift.photon-reddit.com/api/{tipo}/search"
SUBS = "wallstreetbets,stocks,pennystocks,Shortsqueeze,StockMarket,investing,wallstreetbetsELITE,smallstreetbets,Daytrading,options"
OUT = Path(__file__).resolve().parent / "datos" / "historico"


def ts(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


def _buscar(sesion, tipo, sub, campo, texto, desde, hasta, max_pag=300):
    after, n, reintentos = desde, 0, 0
    while n < max_pag:
        params = {"subreddit": sub, campo: texto, "after": after, "before": hasta,
                  "limit": 100, "sort": "asc"}
        try:
            r = sesion.get(API.format(tipo=tipo), params=params, timeout=60)
        except Exception as e:
            print(f"  error red {tipo} {sub} {texto}: {e}", flush=True); time.sleep(5); n += 1; continue
        if r.status_code in (429, 422) and reintentos < 2:
            reintentos += 1; time.sleep(10 * reintentos); continue
        reintentos = 0
        if r.status_code != 200:
            print(f"  HTTP {r.status_code} {tipo} {sub} {texto}: {r.text[:200]}", flush=True)
            return
        data = r.json().get("data") or []
        if not data:
            return
        for d in data:
            yield d
        nuevo = int(data[-1]["created_utc"])
        if len(data) < 100 or nuevo <= after:
            return
        after, n = nuevo, n + 1
        time.sleep(0.4)


def buscar(sesion, tipo, sub, campo, texto, desde, hasta):
    """Ventanas de 1 día: la búsqueda de texto de Arctic Shift da timeout con rangos largos."""
    t = desde
    while t < hasta:
        yield from _buscar(sesion, tipo, sub, campo, texto, t, min(t + 86400, hasta))
        t += 86400


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickers", required=True)
    ap.add_argument("--nombres", default="", help="nombres separados por ; en el mismo orden (opcional)")
    ap.add_argument("--desde", required=True)
    ap.add_argument("--hasta", required=True)
    ap.add_argument("--subs", default=SUBS)
    ap.add_argument("--subs_comentarios", default="Shortsqueeze,pennystocks,smallstreetbets,wallstreetbetsELITE",
                    help="la búsqueda en comentarios de subs grandes da timeout en Arctic Shift; solo en estos")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session(); s.headers["User-Agent"] = "menciones-meme-historico/1.0"
    nombres = [x.strip() for x in a.nombres.split(";")] if a.nombres else []
    for i, t in enumerate([x.strip().upper() for x in a.tickers.split(",") if x.strip()]):
        terminos = [t] + ([nombres[i]] if i < len(nombres) and nombres[i] else [])
        pat = re.compile(r"(?<![A-Za-z0-9])\$?(" + "|".join(re.escape(x) for x in terminos) + r")(?![A-Za-z0-9])", re.I)
        vistos, filas = set(), []
        for sub in a.subs.split(","):
            pares = [("posts", ("title", "selftext"))]
            if sub in a.subs_comentarios.split(","):
                pares.append(("comments", ("body",)))
            for tipo, campos in pares:
                for campo in campos:
                    for term in terminos:
                        for d in buscar(s, tipo, sub, campo, term, ts(a.desde), ts(a.hasta)):
                            if d.get("id") in vistos:
                                continue
                            texto = (d.get("title") or "") + " " + (d.get("selftext") or "") + (d.get("body") or "")
                            if not pat.search(texto):
                                continue
                            vistos.add(d["id"])
                            filas.append({"tipo": tipo[:-1], "sub": sub, "id": d["id"],
                                          "created_utc": int(d["created_utc"]),
                                          "fecha_utc": dt.datetime.fromtimestamp(int(d["created_utc"]), dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                                          "autor": d.get("author", ""), "score": d.get("score", "")})
            print(f"{t} {sub}: acumulado {len(filas)}", flush=True)
        filas.sort(key=lambda r: r["created_utc"])
        with open(OUT / f"{t}_raw.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["tipo", "sub", "id", "created_utc", "fecha_utc", "autor", "score"])
            w.writeheader(); w.writerows(filas)
        horas = {}
        for r in filas:
            h = r["fecha_utc"][:13] + ":00"
            c = horas.setdefault(h, {"menciones": 0, "posts": 0, "autores": set()})
            c["menciones"] += 1; c["posts"] += r["tipo"] == "post"; c["autores"].add(r["autor"])
        with open(OUT / f"{t}_hora.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["hora_utc", "menciones", "posts", "autores"])
            for h in sorted(horas):
                w.writerow([h, horas[h]["menciones"], horas[h]["posts"], len(horas[h]["autores"])])
        print(f"{t}: {len(filas)} menciones guardadas", flush=True)


if __name__ == "__main__":
    main()
