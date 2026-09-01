#!/usr/bin/env python3
"""Tarayıcıdan tek bir makaleyi çözümleyen basit arayüz.

    .venv/bin/python scripts/arayuz.py
    -> http://localhost:8767

Bağımlılık yok, standart kütüphanenin http.server'ı kullanılıyor. Model
ilk açılışta bir kez yüklenir, sonraki sorgular hızlı gelir.
"""

from __future__ import annotations

import html
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

from topic_resolver.pipeline import Pipeline, Resolution  # noqa: E402
from topic_resolver.topics.openalex_model import OpenAlexModelResolver  # noqa: E402

PORT = 8767

SAYFA = """<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<title>Konu Çözümleyici</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         max-width: 860px; margin: 40px auto; padding: 0 20px; color: #1a1a1a; }}
  h1 {{ font-size: 1.25rem; margin-bottom: 4px; }}
  .alt {{ color: #666; font-size: 0.85rem; margin-top: 0; }}
  label {{ display: block; margin-top: 18px; font-weight: 600; font-size: 0.9rem; }}
  input, textarea {{ width: 100%; box-sizing: border-box; padding: 9px;
                     font-size: 0.95rem; margin-top: 5px; border: 1px solid #ccc;
                     border-radius: 5px; font-family: inherit; }}
  textarea {{ height: 150px; resize: vertical; }}
  button {{ margin-top: 16px; padding: 10px 22px; font-size: 0.95rem; cursor: pointer;
            background: #1a1a1a; color: #fff; border: 0; border-radius: 5px; }}
  h2 {{ font-size: 1rem; margin-top: 34px; border-bottom: 1px solid #e0e0e0;
        padding-bottom: 6px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 8px; }}
  th {{ text-align: left; font-size: 0.75rem; text-transform: uppercase;
        color: #888; padding: 4px 8px; font-weight: 600; }}
  td {{ padding: 7px 8px; border-top: 1px solid #eee; font-size: 0.9rem;
        vertical-align: top; }}
  .skor {{ font-variant-numeric: tabular-nums; color: #444; width: 62px; }}
  .yol {{ color: #888; font-size: 0.78rem; }}
  .bos {{ color: #888; font-style: italic; }}
</style></head><body>
<h1>Konu Çözümleyici</h1>
<p class="alt">başlık + özet &rarr; OpenAlex topic &rarr; incelenmiş UKOD L3 yaprağı &middot; çevrimdışı</p>
<form method="post">
  <label>Başlık<input name="baslik" value="{baslik}"></label>
  <label>Özet<textarea name="ozet">{ozet}</textarea></label>
  <button type="submit">Çözümle</button>
</form>
{sonuc}
</body></html>"""


def _tablo_ukod(sonuc: Resolution) -> str:
    if not sonuc.ukod:
        return '<p class="bos">UKOD karşılığı bulunamadı.</p>'
    satirlar = []
    for hit in sonuc.ukod:
        ust = " › ".join(hit.leaf.path_tr[:-1])
        destek = f" <span class='yol'>({hit.support} tahmin)</span>" if hit.support > 1 else ""
        satirlar.append(
            f"<tr><td class='skor'>{hit.score:.3f}</td>"
            f"<td><strong>{html.escape(hit.leaf.tr)}</strong>{destek}"
            f"<div class='yol'>{html.escape(ust)}</div></td></tr>"
        )
    return "<table><tr><th>skor</th><th>UKOD yaprağı</th></tr>" + "".join(satirlar) + "</table>"


def _tablo_wos(sonuc: Resolution) -> str:
    if not sonuc.wos:
        return '<p class="bos">WoS karşılığı bulunamadı.</p>'
    satirlar = []
    for hit in sonuc.wos:
        destek = f" <span class='yol'>({hit.support} tahmin)</span>" if hit.support > 1 else ""
        isaret = " <span class='yol'>(belirsiz)</span>" if hit.belirsiz else ""
        satirlar.append(
            f"<tr><td class='skor'>{hit.score:.3f}</td>"
            f"<td><strong>{html.escape(hit.category)}</strong>{destek}{isaret}</td></tr>"
        )
    return "<table><tr><th>skor</th><th>WoS kategorisi</th></tr>" + "".join(satirlar) + "</table>"


def _tablo_scopus(sonuc: Resolution) -> str:
    if not sonuc.scopus:
        return '<p class="bos">Scopus karşılığı bulunamadı.</p>'
    satirlar = []
    for hit in sonuc.scopus:
        destek = f" <span class='yol'>({hit.support} tahmin)</span>" if hit.support > 1 else ""
        isaret = " <span class='yol'>(belirsiz)</span>" if hit.belirsiz else ""
        satirlar.append(
            f"<tr><td class='skor'>{hit.score:.3f}</td>"
            f"<td><strong>{html.escape(hit.category)}</strong>{destek}{isaret}"
            f"<div class='yol'>ASJC {hit.asjc_code}</div></td></tr>"
        )
    return "<table><tr><th>skor</th><th>Scopus ASJC</th></tr>" + "".join(satirlar) + "</table>"


def _tablo_yok(sonuc: Resolution) -> str:
    if not sonuc.yok:
        return '<p class="bos">YÖK karşılığı bulunamadı.</p>'
    satirlar = []
    for hit in sonuc.yok:
        destek = f" <span class='yol'>({hit.support} tahmin)</span>" if hit.support > 1 else ""
        isaret = " <span class='yol'>(belirsiz)</span>" if hit.belirsiz else ""
        satirlar.append(
            f"<tr><td class='skor'>{hit.score:.3f}</td>"
            f"<td><strong>{html.escape(hit.tr)}</strong>{destek}{isaret}"
            f"<div class='yol'>{html.escape(hit.en)}</div></td></tr>"
        )
    return "<table><tr><th>skor</th><th>YÖK konusu</th></tr>" + "".join(satirlar) + "</table>"


def _tablo_topic(sonuc: Resolution) -> str:
    satirlar = []
    for hit in sonuc.topics:
        alt = f"{hit.topic.subfield.display_name} › {hit.topic.field.display_name}"
        satirlar.append(
            f"<tr><td class='skor'>{hit.score:.3f}</td>"
            f"<td><strong>{html.escape(hit.topic.display_name)}</strong>"
            f"<div class='yol'>{html.escape(alt)} &middot; {hit.topic.topic_id}</div></td></tr>"
        )
    return "<table><tr><th>skor</th><th>OpenAlex topic</th></tr>" + "".join(satirlar) + "</table>"


def sonuc_html(sonuc: Resolution | None) -> str:
    if sonuc is None:
        return ""
    if not sonuc.topics:
        return '<h2>Sonuç</h2><p class="bos">Girdi modele verilebilecek bir metin taşımıyor.</p>'
    return (
        "<h2>OpenAlex</h2>" + _tablo_topic(sonuc)
        + "<h2>UKOD L3 (incelenmiş)</h2>" + _tablo_ukod(sonuc)
        + "<h2>WoS (beta)</h2>" + _tablo_wos(sonuc)
        + "<h2>Scopus (beta)</h2>" + _tablo_scopus(sonuc)
        + "<h2>YÖK (beta)</h2>" + _tablo_yok(sonuc)
    )


class Handler(BaseHTTPRequestHandler):
    pipeline: Pipeline

    def log_message(self, format, *args):  # noqa: A002 - gürültüyü kes
        pass

    def _yaz(self, baslik: str = "", ozet: str = "", sonuc: Resolution | None = None) -> None:
        sayfa = SAYFA.format(
            baslik=html.escape(baslik, quote=True),
            ozet=html.escape(ozet),
            sonuc=sonuc_html(sonuc),
        )
        govde = sayfa.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self) -> None:
        self._yaz()

    def do_POST(self) -> None:
        uzunluk = int(self.headers.get("Content-Length", 0))
        alanlar = parse_qs(self.rfile.read(uzunluk).decode("utf-8"))
        baslik = (alanlar.get("baslik") or [""])[0].strip()
        ozet = (alanlar.get("ozet") or [""])[0].strip()
        sonuc = self.pipeline.resolve(baslik or None, ozet or None) if (baslik or ozet) else None
        self._yaz(baslik, ozet, sonuc)


def main() -> int:
    print("Model yükleniyor (ilk açılışta birkaç saniye)...")
    Handler.pipeline = Pipeline(resolver=OpenAlexModelResolver())
    Handler.pipeline.resolve("ısınma", "Bu bir ısınma sorgusudur, model önbelleğe alınıyor." * 2)
    print(f"Hazır: http://localhost:{PORT}   (durdurmak için Ctrl+C)")
    try:
        HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
