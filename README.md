# topic_resolver_v4

Akademik makale başlığı + özetinden OpenAlex topic'ini bulup, oradan dört
ayrı sınıflandırma sistemine ("köprü") eşleyen bir araç:

```
başlık + özet -> [OpenAlex modeli] -> OpenAlex topic (4516) -> dört paralel köprü
```

Köprüler:

- **UKOD** — ANZSRC çevirisi 3 seviyeli Türkçe taksonomi (23 L1 / 230 L2 / 2857 L3)
- **WoS** — Web of Science Core Collection Subject Category (254, düz liste)
- **Scopus** — ASJC / All Science Journal Classification (334, düz liste)
- **YÖK** — Ulusal Tez Merkezi konu tasnifi (194, düz liste)

Detaylı mimari ve güncel çalışma durumu için bkz. [`docs/MIMARI.md`](docs/MIMARI.md)
ve [`docs/STATUS.md`](docs/STATUS.md).

## Kurulum

```bash
python -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

Modeller Hugging Face önbelleğinden çevrimdışı yüklenir (`intfloat/multilingual-e5-base`
gibi gömlem modelleri ve OpenAlex'in kendi topic modeli).

## Kullanım

### Tarayıcı arayüzü

```bash
scripts/arayuz.sh ac      # http://localhost:8767 açar
scripts/arayuz.sh kapat   # kapatır
```

### Komut satırı

```bash
.venv/bin/python scripts/resolve.py --baslik "..." --ozet "..."
.venv/bin/python scripts/resolve.py --ozet-dosya makale.txt
```

## Test

```bash
.venv/bin/pytest
```

## Proje yapısı

```
src/topic_resolver/
  catalog/     OpenAlex, UKOD, WoS, Scopus, YÖK okuyucuları
  topics/      TopicResolver arayüzü + OpenAlex modeli
  bridge/      dört köprü modülü (lookup)
  embed/       gömlem modeli sarmalayıcıları (e5, gemma)
  pipeline.py  hepsini birleştiren boru hattı
scripts/
  arayuz.py    tarayıcı arayüzü
  arayuz.sh    arayüzü aç/kapat
  resolve.py   komut satırı arayüzü
ukod_koprusu/  UKOD L3 köprüsü inceleme/derleme scriptleri ve ara veriler
docs/          mimari ve durum dosyaları
tests/         test paketi
```

## Lisans

Bu proje, OpenAlex'in topic sınıflandırma verisini/etiketlerini kullanır.
OpenAlex'in verileri ve sınıflandırmaları (topic, keyword, CWTS/Leiden
sınıfları) **CC0** (kamu malı, telif hakkı iddiasız) lisansla yayınlanır —
bkz. [OpenAlex — About](https://openalex.org/about) ve
[docs/kaynaklar/chatgpt-deep-research-report.md](docs/kaynaklar/chatgpt-deep-research-report.md).
