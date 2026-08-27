"""Hata atıfı: 60 DergiPark makalesinin elle yargısı.

`hata_atifi_dokum.py -n 60 --seed 2026` çıktısı okunarak her makale için
iki ayrı soru cevaplandı:

  A) modelin verdiği top-1 topic, makaleyi doğru anlatıyor mu?
  B) köprünün o TOPIC'e verdiği UKOD yaprağı, TOPIC için doğru mu?

Nihai sonuç ancak ikisi de doğruysa doğru sayılır. Bu ayrım, hatanın hangi
adımda doğduğunu göstermek için yapıldı: köprü makaleyi hiç görmez, sadece
bir T-id görür; dolayısıyla topic yanlışsa köprünün düzeltme imkânı yoktur.

Etiketler:
  DOGRU  : ikisi de doğru
  TOPIC  : topic yanlış, köprü o yanlış topic'i sadakatle taşımış
  KOPRU  : topic doğru, yaprak yanlış
  YOK    : modele verilebilecek metin çıkmadı
  METIN  : girdi araştırma makalesi değil (editöryel vb.)

Her satırda iki etiket var: ÖNCE (ilk ölçüm) ve SONRA (köprüdeki 22 satır
düzeltildikten sonraki yeniden yargı). İki sütunu da tutuyoruz ki düzeltmenin
etkisi -- kazandırdığı ve kaybettirdiği vakalar birlikte -- görünür kalsın.

ÖNCE sütununda KOPRU işaretli iki satır (44, 54) yeniden incelenince topic
hatası çıktı: T12556'nın program değerlendirmeye, T13210'un TC Tarihi'ne
bağlanması küme içeriği açısından savunulabilir; hata modelin makaleye o
kümeyi vermesinde. SONRA sütununda TOPIC'e alındılar.
"""

from __future__ import annotations

from collections import Counter

# (no, kısa ad, ÖNCE, SONRA, not)
KARARLAR: list[tuple[int, str, str, str, str]] = [
    (1, "Niksar Kalesi", "TOPIC", "TOPIC", "kale/yerleşim tarihi -> 'History and Cultural Heritage' fazla genel"),
    (2, "Sokağa çıkma yasağı", "TOPIC", "TOPIC", "idare hukuku -> 'Ombudsman and Human Rights'"),
    (3, "Aydın efsaneleri", "TOPIC", "DOGRU", "halk bilimi -> 'Cultural and Sociopolitical Studies'"),
    (4, "Fârâbî ve Kant", "DOGRU", "DOGRU", "Ortaçağ Felsefesi kabul edilebilir"),
    (5, "Arapça estetik", "YOK", "YOK", "Latin karakter eşiği"),
    (6, "Türkçede kanıtsallık", "TOPIC", "TOPIC", "dilbilim -> 'Educational Methods'"),
    (7, "Kırkbudak şamdanlar", "TOPIC", "TOPIC", "Bektaşî sembolizmi -> 'Linguistics and Cultural Studies'"),
    (8, "Çağdaş sanatta doğa", "TOPIC", "TOPIC", "sanat -> 'Environmental Philosophy', Çevre Felsefesi'ne düştü"),
    (9, "1935 müzik yarışması", "TOPIC", "TOPIC", "müzik tarihi -> 'Music Education'"),
    (10, "COVID trakeobronşiyal açı", "DOGRU", "DOGRU", "Bulaşıcı Hastalıklar kabul edilebilir"),
    (11, "Yunanistan vergi sistemi", "DOGRU", "DOGRU", ""),
    (12, "Pallas sözlüğü", "DOGRU", "DOGRU", ""),
    (13, "Kompozit kiriş frekansı", "DOGRU", "DOGRU", ""),
    (14, "Çankırı karbon ayak izi", "DOGRU", "DOGRU", ""),
    (15, "Boşluğun imkânsızlığı", "DOGRU", "DOGRU", ""),
    (16, "Hilbert/topoloji", "DOGRU", "DOGRU", "yaprak yaklaşık ama dal doğru"),
    (17, "Osmanlı sınır boyları", "DOGRU", "DOGRU", ""),
    (18, "Örtük program", "KOPRU", "DOGRU", "T12164 -> Eğitim Politikası; program/öğretim olmalı"),
    (19, "Nepotizm ve iş tatmini", "TOPIC", "TOPIC", "örgütsel davranış -> 'Family Business'"),
    (20, "Medreselerde fıkıh eğitimi", "TOPIC", "TOPIC", "din eğitimi -> 'Ottoman Empire History'"),
    (21, "6331 sayılı İSG kanunu", "TOPIC", "TOPIC", "iş güvenliği -> 'Gender Studies'"),
    (22, "Galata cami-kilise çekişmesi", "TOPIC", "TOPIC", "1693-1713 -> 'Medieval History and Crusades'"),
    (23, "Yönetici güçlendirme", "TOPIC", "TOPIC", "işletme -> 'Educational Leadership'"),
    (24, "Berji Kristin çeviri", "DOGRU", "DOGRU", ""),
    (25, "Menzil defteri", "DOGRU", "DOGRU", ""),
    (26, "Rusya-Ermenistan", "KOPRU", "DOGRU", "T13086 -> Türk Dünyası Çalışmaları; ham daha iyiydi"),
    (27, "IoT kapı kilidi", "DOGRU", "DOGRU", "düzeltme kazandırdı"),
    (28, "Alabalık protein diyeti", "DOGRU", "DOGRU", ""),
    (29, "Coğrafya öğretmeni sorunları", "KOPRU", "KOPRU", "T12164 artık Öğrenme Bilimleri; öğretmen mesleki sorunları için hâlâ yanlış"),
    (30, "Harf-i cerler", "TOPIC", "TOPIC", "tefsir/dilbilim -> 'Families in Therapy' (0.826)"),
    (31, "EDİTÖRDEN", "METIN", "METIN", "araştırma makalesi değil"),
    (32, "Bilim metaforları", "KOPRU", "DOGRU", "T12164 artık Öğrenme Bilimleri; öğretmen mesleki sorunları için hâlâ yanlış"),
    (33, "Ontoloji tasarımı", "DOGRU", "DOGRU", "düzeltme kazandırdı"),
    (34, "Siber zorbalık", "DOGRU", "DOGRU", ""),
    (35, "Posthümanizm", "TOPIC", "TOPIC", "edebiyat kuramı -> 'Media Discourse'"),
    (36, "Çörek otu verimi", "TOPIC", "TOPIC", "agronomi -> 'Nigella sativa pharmacology'; ham daha iyiydi"),
    (37, "Sünni-Alevi iddialar", "KOPRU", "DOGRU", "T13815 -> Tasavvuf; mezhepler/din sosyolojisi olmalı"),
    (38, "Müzikte biyokültür", "DOGRU", "DOGRU", ""),
    (39, "Hasta sevk ağları", "DOGRU", "DOGRU", "yaprak yaklaşık"),
    (40, "Âşık Veysel prozodi", "DOGRU", "DOGRU", ""),
    (41, "Çeviri kuruluşları üyeliği", "DOGRU", "DOGRU", ""),
    (42, "Suriyelilerin ekonomik etkisi", "TOPIC", "TOPIC", "göç ekonomisi -> 'Education of refugees' (0.927)"),
    (43, "Kemal Karpat tarihçiliği", "TOPIC", "TOPIC", "tarihyazımı -> 'Turkey's Politics'"),
    (44, "Litvanyalı öğrenciler", "KOPRU", "TOPIC", "T12556 -> Program Değerlendirme; yabancı dil eğitimi olmalı"),
    (45, "Sporda liderlik", "TOPIC", "TOPIC", "spor yönetimi -> 'Educational Leadership'"),
    (46, "Gaziantep işgali", "DOGRU", "DOGRU", ""),
    (47, "Eski Köye Yeni Roman", "TOPIC", "TOPIC", "edebiyat eleştirisi -> 'Ottoman Empire History'"),
    (48, "Ürdün şiiri", "DOGRU", "DOGRU", "Edebi Teori kabul edilebilir"),
    (49, "PhonoBot", "TOPIC", "TOPIC", "sesbilim/NLP -> 'AI in Service Interactions' (0.956)"),
    (50, "Marcuse'den Foucault'ya", "TOPIC", "TOPIC", "felsefe -> 'Digital Economy'"),
    (51, "Arap şiirinde zaruret", "TOPIC", "TOPIC", "Arap dili -> 'Families in Therapy'"),
    (52, "Ad hoc mahkemeler", "DOGRU", "DOGRU", "Siyaset Felsefesi kabul edilebilir"),
    (53, "Proto-Hassuna çanak çömlek", "DOGRU", "DOGRU", "düzeltme kazandırdı"),
    (54, "Osmanlı sinema sansürü", "KOPRU", "TOPIC", "T13210 -> TC Tarihi; Osmanlı dönemi"),
    (55, "Turizm ve büyüme", "DOGRU", "DOGRU", ""),
    (56, "Gelin kıyafeti konservasyonu", "KOPRU", "KOPRU", "T14004 kümesi küreselleşme/göç içerikli; adı ise miras. Köprü içeriği izliyor, bu makale adı izliyordu"),
    (57, "Piston pimi analizi", "TOPIC", "TOPIC", "makine -> 'Structural Health Monitoring', İnşaat'a düştü"),
    (58, "Mevlânâ'da insan", "TOPIC", "TOPIC", "tasavvuf/ahlak -> 'Qur'anic Interpretation'"),
    (59, "Kestirimci bakım", "KOPRU", "DOGRU", "T10763 -> Teknoloji Yönetimi; üretim/ML olmalı"),
    (60, "İştirak dergisi hikâyeleri", "TOPIC", "TOPIC", "edebiyat -> 'Historical Turkish Studies'"),
]


def main() -> None:
    def ozet(baslik: str, sutun: int) -> None:
        say = Counter(k[sutun] for k in KARARLAR)
        n = say["DOGRU"] + say["TOPIC"] + say["KOPRU"]
        hata = say["TOPIC"] + say["KOPRU"]
        print(f"\n--- {baslik} (yargılanan {n}) ---")
        print(f"DOĞRU                : {say['DOGRU']:2d}  ({say['DOGRU']/n:.0%})")
        print(f"  topic adımı hatası : {say['TOPIC']:2d}  (hataların {say['TOPIC']/hata:.0%}'i)")
        print(f"  köprü adımı hatası : {say['KOPRU']:2d}  (hataların {say['KOPRU']/hata:.0%}'i)")
        print(f"köprü kusursuz olsa tavan : {(say['DOGRU']+say['KOPRU'])/n:.0%}")
        print(f"topic kusursuz olsa tavan : {(say['DOGRU']+say['TOPIC'])/n:.0%}")

    print(f"toplam örneklem {len(KARARLAR)} | metin çıkmadı "
          f"{sum(1 for k in KARARLAR if k[2] == 'YOK')} | makale değil "
          f"{sum(1 for k in KARARLAR if k[2] == 'METIN')}")
    ozet("ÖNCE: 60 makalelik ilk ölçüm", 2)
    ozet("SONRA: 22 köprü satırı düzeltildikten sonra", 3)

    print("\nDüzeltmenin kurtardığı vakalar:")
    for no, ad, once, sonra, _ in KARARLAR:
        if once != sonra and sonra == "DOGRU":
            print(f"  {no:2d} {ad}")
    print("Hâlâ köprü kaynaklı kalan vakalar:")
    for no, ad, _, sonra, notu in KARARLAR:
        if sonra == "KOPRU":
            print(f"  {no:2d} {ad}: {notu}")


if __name__ == "__main__":
    main()
