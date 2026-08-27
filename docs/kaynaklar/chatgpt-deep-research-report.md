# Yönetici Özeti 
OpenAlex, CWTS/Leiden işbirliği ile geliştirilmiş makine öğrenmesi temelli bir bilimsel sınıflandırma sistemidir. Bu sistemde yaklaşık **4,516 konu (topic)**, **252 alt-alan (subfield)**, **26 alan (field)** ve **4 düzey (domain)** altında toplanmıştır. Bu konular, yayınların atıf ağları üzerine yapılan kümeleme ile ortaya çıkmış ve her küme bir **LLM (Büyük Dil Modeli)** kullanılarak adlandırılmıştır. Sonuçta her çalışma, başlık, özet, atıf ve dergi bilgisi ışığında derin öğrenme sınıflandırıcısı ile en uygun *3 konuya* kadar etiketlenir; bunların en yüksek skorlu olanı “birincil konu” (primary_topic) olarak kaydedilir. Ayrıca her konunun, Scopus ASJC sınıflandırmasına dayanarak bir alt-alan, alan ve düzey bağlamında hiyerarşik bir yeri vardır. 

Anahtar kelime (keyword) sistemi ise bu konuların içinde öne çıkan terimleri daha da detaylandırır. Her konuda özenle seçilmiş yaklaşık 10 adet anahtar kelime bulunur; bir çalışmaya ait anahtar kelimeler de bu konulardan aday olarak derlenir. Ardından her aday, BGE M3 gömme modeli (embedding) ile çalışmanın başlık ve özeti üzerinde benzerlik puanı ile değerlendirilir. Belirlenen eşik değerini aşan en yüksek puanlı beş anahtar kelime çalışmaya atanır. 

Bu sınıflandırma hem açık API (özellikle `/topics` ve `/keywords` uçları) ile erişilebilir, hem de CWTS tarafından düzenlenen veri tabanları ve Google BigQuery ortamında kullanılabilir. Çalışmaların bir **alt-alan**, **alan** ve **düzey** bağlamında normalleştirilmiş atıf performansı ölçümleri yapılmasını sağlar. Systemin güçlü yanı, yüksek hassasiyetli (precision) sınıflandırma sunmasıdır; zayıf yanı ise kavram odaklı (concept) yaklaşımlara göre biraz düşük kapsamlı (recall) kalabilmesidir. Sistemdeki sınıflandırmalar ve anahtar kelimeler CC0 lisanslıdır ve veriler (OpenAlex snapshot’ları, Zenodo kayıtları vb.) açık olarak paylaşılmaktadır. Bu raporda veri modeli, algoritmalar, pratik kullanım örnekleri, CWTS/Leiden sınıflarıyla eşlemeler, uygulama rehberi ve sınırlamalar ayrıntılı olarak incelenmiştir.

## Veri Şeması ve Öznitelikler 
OpenAlex sınıflandırmasında **`Topic`**, **`Keyword`** ve **`Work`** ana varlıkları vardır. 

- **`Topic`** nesnesi: Her konu bir başlık, özet, anahtar kelime listesi vb. içerir. Örneğin bir konu nesnesinin JSON yapısı şu alanları barındırır: 
  - `id`: Örn. `"https://openalex.org/T10001"` (T ile başlayan benzersiz konu kimliği).  
  - `display_name`: Konu adı (örn. “Geological and Geochemical Analysis”).  
  - `description`: Konunun açılımlı açıklaması (LLM tarafından üretilmiş paragraf).  
  - `keywords`: Konuya özgü kısa kelime listesi (örn. `["Zircon", "Geochronology", ...]`). (Bu, konuya özel etiketlerdir; çalışmaya özel anahtar kelimelerden farklıdır.)  
  - `subfield`, `field`, `domain`: Konunun ait olduğu hiyerarşi seviyesi objeleri, örn. `{id:2740, display_name:"Geophysics"}`, `{id:19, display_name:"Earth and Planetary Sciences"}`, `{id:3, display_name:"Physical Sciences"}` gibi.  
  - `works_count`, `cited_by_count`: Bu konuya atanan çalışmaların sayısı ve bu çalışmaların toplam atıf sayısı.  
  - `works_api_url`: Konuya ait tüm çalışmaların sorgulanması için hazır bir OpenAlex API adresi (örn. `/works?filter=topics.id:T10001`).  
  - `created_date`, `updated_date`: Konunun veri tabanına eklendiği tarih ve en son güncellendiği zaman damgası.  

- **`Keyword`** nesnesi: Her anahtar kelime bir kısa ifade olarak tutulur. JSON örneği:
  - `id`: Örn. `"https://openalex.org/keywords/machine-learning"` (anlaşılır "slug" kimliği).  
  - `display_name`: Görünen adı, örn. `"Machine learning"`.  
  - `works_count`, `cited_by_count`: Bu anahtar kelimeyle etiketlenen çalışmaların sayısı ve aldıkları toplam atıf.  
  - `works_api_url`: Bu kelimeyi içeren çalışmaları döndüren hazır API sorgusu (örn. `filter=keywords.id:machine-learning`).  
  - `created_date`, `updated_date`: Ekleme ve son güncelleme tarihleri.  

- **`Work`** (Çalışma) nesnesi: Her yayına ait kayıt, `topics` ve `keywords` listeleri içerir. Örneğin:
  ```json
  {
    "id": "https://openalex.org/W1234567890",
    "display_name": "Some Research Title",
    "primary_topic": {
        "id": "https://openalex.org/T12419",
        "display_name": "Analysis of Cardiac and Respiratory Sounds",
        "score": 0.99,
        "subfield": {"id":2740,"display_name":"Pulmonary and Respiratory Medicine"},
        "field": {"id":27,"display_name":"Medicine"},
        "domain": {"id":4,"display_name":"Health Sciences"}
    },
    "topics": [
       {
         "id": "https://openalex.org/T12419",
         "display_name": "Analysis of Cardiac and Respiratory Sounds",
         "score": 0.99,
         "subfield": {"id":2740,"display_name":"Pulmonary and Respiratory Medicine"},
         "field": {"id":27,"display_name":"Medicine"},
         "domain": {"id":4,"display_name":"Health Sciences"}
       }
       /* en fazla 3 konu */
    ],
    "keywords": [
      {"id": "https://openalex.org/keywords/machine-learning", 
       "display_name": "Machine Learning", 
       "score": 0.85},
      {"id": "https://openalex.org/keywords/diabetes", 
       "display_name": "Diabetes", 
       "score": 0.78}
      /* en fazla 5 anahtar kelime */
    ],
    /* ... */
  }
  ```  
  Burada `primary_topic` çalışma için en yüksek skorlu konudur. `topics` listesi, en fazla 3 konu ve her birinin `score` değerini içerir. `keywords` listesi ise o çalışmayla ilişkili, skorlanmış en fazla 5 anahtar kelimeyi gösterir. OpenAlex verisinde güncel durumda ~4,500 konu ve on binlerce anahtar kelime bulunmaktadır. 

## Algoritma ve İşleyiş 
**Konu (Topic) Sınıflandırması:** OpenAlex konuları, CWTS-Leiden tarafından geliştirilen atıf tabanlı kümeleme yöntemleriyle oluşturulmuştur. Öncelikle 71 milyondan fazla yayın, atıf ilişkilerine göre üç seviyeli hiyerarşik kümelere ayrılmıştır (en alt düzeyde 4.521 küme, OpenAlex’te 4.516 konu olarak kullanılmaktadır). Bu kümeler, bilimsel alanlardaki topluluklara tekabül eder. Her küme içindeki en çok atıf alan yayın başlıklarından yola çıkarak **GPT-3.5 Turbo** gibi bir LLM’e kısa etiketler, detaylı özet ve anahtar kelimeler ürettirilmiştir. (Örneğin “Bibliometric Analysis” gibi başlık ve ilgili alt etiketler, konunun neyle ilgili olduğunu anlatır.) Her konuya Wikipedia sayfası (mevcutsa) otomatik olarak iliştirilmiştir. 

Konu listesi hazırlandıktan sonra, OpenAlex ekibi başlık/özet/citations gibi metinsel ve yapısal özellikleri girdi olarak alan bir **derin öğrenme sınıflandırıcısı** eğitmiştir. Bu model, bir eseri girdi olarak alıp 4.516 aday konuya her birinin özgü skorunu tahsis eder. En yüksek skorlu konu, eserin `primary_topic`u olur; diğer üst skorlu konular da `topics` dizisinde tutulur. Model, eksik bilgiyle de çalışabilir (adımdan belirtebilir: “boş verimli çalışmaları başlık/özetten ya da atıf bilgisi olmadan sınıflandırabilmektedir”). Başlık, özet ve dergi adı gibiden türetilen özellikler, modelin girdisini oluşturur. Her çalışmada kayda değer metin veya atıf yoksa (yaklaşık **%12**), sınıflandırma yapılmaz ve konu atanmaz. 

Eğitim süreci ve araçları: Açık kaynak kodlu `openalex-topic-classification` deposunda eğitim ve test için Spark ve Jupyter not defterleri yer alır. Eğitilen model, Zenodo’da yayınlanmış olup (yaklaşık 3.1 GB eğitim-verisi), depo altındaki “002_Modeling_and_Testing” dizininde kullanılabilir. Modeli kendiniz de çalıştırmak isterseniz, Zenodo’dan indirilen ağırlıkları kullanarak `predictor.py` betiği veya Docker konteynerı ile yükleyebilirsiniz. Temel veri, CWTS tarafından etiketlenmiş veri setidir (Zenodo’da “Classification of research publications based on OpenAlex data” olarak bulunur). 

**Anahtar Kelime (Keyword) Çıkarımı:** OpenAlex’te her konu için başlangıçta 10 adet anahtar kelime (prompt sonuçlarından çıkartılan) seçilmiştir. Bir çalışmanın anahtar kelimeleri, atandığı konuların bu ön-tanımlı anahtar kelime listelerinden türetilir. İşlem dört adımdır: 
1. **Aday toplama:** Çalışmaya atanan en fazla 3 konu için her birinin 10 anahtar kelimesi (toplamda 30’a kadar) aday havuzuna alınır.  
2. **Benzerlik skoru:** Her aday anahtar kelime, BAE (BGE) M3 çokdilli gömme modeli ile çalışmanın başlık+özetine gömülerek semantik benzerlik skoru hesaplanır. (Bu model, kelimenin ifadeden farklı biçimde yazılmasına veya farklı dillerde oluşuna rağmen benzerlik bulabilir.)  
3. **Eşik filtresi:** Skorlar üzerinde belirlenen eşiğin altındaki adaylar elenir. Böylece konuyla genel ilişkili fakat çalışmayla alakasız anahtarlar filtre edilir.  
4. **En iyi beş:** Kalan adaylardan en yüksek beş skorlu anahtar kelime esere atanır. Her atanan kelime bir `score` değeri taşır. 

Bu anahtar kelime çıkarım iş akışı, `openalex-keywords` adlı GitHub deposunda (v2) tamamen açıklanmıştır. V2 sürümünde şu anda 26.000’den fazla anahtar kelime vardır ve zamanla büyümesi beklenmektedir. Ancak her konu başına sadece 10 anahtar kelime bulunduğundan, yoğun yayınlı konularda aday havuzu kısıtlı kalabilir; ileride daha fazla kelime ekleme veya otomatik çıkarım yöntemleri planlanmaktadır. 

## Örnek Kayıtlar ve JSON Alanları 
Aşağıda OpenAlex API’sinden dönen bazı örnek JSON alanlarını görebilirsiniz: 

- **Konu (Topic) örneği:**  
  ```json
  {
    "id": "https://openalex.org/T10001",
    "display_name": "Geological and Geochemical Analysis",
    "description": "This cluster of papers focuses on geochemical methods...",
    "keywords": ["Zircon", "Geochronology", "Tectonics", "..."],
    "subfield": {"id": 1908, "display_name": "Geophysics"},
    "field": {"id": 19, "display_name": "Earth and Planetary Sciences"},
    "domain": {"id": 3, "display_name": "Physical Sciences"},
    "works_count": 12345,
    "cited_by_count": 67890,
    "works_api_url": "https://api.openalex.org/works?filter=topics.id:T10001"
  }
  ```  
- **Anahtar Kelime (Keyword) örneği:**  
  ```json
  {
    "id": "https://openalex.org/keywords/machine-learning",
    "display_name": "Machine Learning",
    "works_count": 23456,
    "cited_by_count": 345678,
    "works_api_url": "https://api.openalex.org/works?filter=keywords.id:machine-learning"
  }
  ```  
- **Çalışma (Work) örneği:**  
  ```json
  {
    "id": "https://openalex.org/W1234567890",
    "display_name": "Understanding X in Science",
    "title": "Understanding X in Science",
    "topics": [
      {
        "id": "https://openalex.org/T12419",
        "display_name": "Analysis of Cardiac and Respiratory Sounds",
        "score": 0.992,
        "subfield": {"id": 2740, "display_name": "Pulmonary and Respiratory Medicine"},
        "field": {"id": 27, "display_name": "Medicine"},
        "domain": {"id": 4, "display_name": "Health Sciences"}
      }
    ],
    "primary_topic": {
      "id": "https://openalex.org/T12419",
      "display_name": "Analysis of Cardiac and Respiratory Sounds",
      "score": 0.992,
      "subfield": {"id": 2740, "display_name": "Pulmonary and Respiratory Medicine"},
      "field": {"id": 27, "display_name": "Medicine"},
      "domain": {"id": 4, "display_name": "Health Sciences"}
    },
    "keywords": [
      {"id": "https://openalex.org/keywords/diabetes", 
       "display_name": "Diabetes", 
       "score": 0.81},
      {"id": "https://openalex.org/keywords/deep-learning", 
       "display_name": "Deep Learning", 
       "score": 0.76}
    ]
  }
  ```  
Bu alanlar, OpenAlex API dökümantasyonunda detaylıca açıklanmıştır. 

## Sorgulama (Query) ve Filtreleme 
OpenAlex API, **/topics**, **/keywords** ve **/works** uçları üzerinden erişilir. Konu veya anahtar kelime ile filtreleme yapmak kolaydır:

- Bir konuyla ilgili çalışmaları bulmak için `/works?filter=topics.id:Txxxxxx` kullanılır (konu listeye *herhangi* pozisyonda atanmış çalışmaları getirir). Birincil konuya göre filtreleme için `primary_topic.id:Txxxxxx` de kullanılabilir. Ayrıca `topics.subfield.id`, `topics.field.id`, `topics.domain.id` parametreleriyle alt-alan, alan veya düzey bazında süzme yapılabilir.
- Bir anahtar kelimeyle etiketlenmiş çalışmaları almak için `/works?filter=keywords.id:slug` sorgusu kullanılır. Örneğin `filter=keywords.id:machine-learning` tüm “machine learning” anahtar kelimeli çalışmaları döndürür. 
- Konu veya anahtar kelime nesneleri ayrıca direkt API’den alınabilir: `/topics/T10001` veya `/keywords/machine-learning` gibi.  

Örnek Python kodu (pseudo-code) ile bir sorgu:  
```python
import requests
res = requests.get("https://api.openalex.org/works", params={
    "filter": "topics.id:T10001", "per_page": 5
})
data = res.json()
for work in data['results']:
    print(work['display_name'], "-", work['primary_topic']['display_name'])
```  
Benzer şekilde, anahtar kelimeye göre:  
```bash
curl "https://api.openalex.org/works?filter=keywords.id:machine-learning&per_page=3"
```  
Bu çıktılar JSON şeklinde gelecektir; örneğin her `work` nesnesinde başlık, `topics`, `primary_topic`, `keywords` gibi öznitelikler yer alır.

## Alan Eşleştirmeleri (CWTS/Leiden) 

OpenAlex konuları, Scopus ASJC sınıflandırmasına dayalı olarak 4 düzey alan altında toplanmıştır. CWTS/Leiden tarafında ise yayınlar beş geniş ana bilim alanına (kümesine) ayrılmaktadır. Bu iki sınıflandırmayı kabaca şu şekilde eşleyebiliriz:

| **OpenAlex Alanı (Domain)**     | **Leiden/CWTS Geniş Alanı**               | **Notlar (Uyumsuzluklar/Gaps)**                                   |
|-------------------------------|--------------------------------------|-------------------------------------------------------------|
| **Health Sciences** (Alan 4)     | Biyomedikal ve Sağlık Bilimleri             | OpenAlex “Health Sciences” genel anlamda tıp, sağlık vs. Leiden’in “Biyomedikal/Sağlık” grubuna karşılık gelir. |
| **Life Sciences** (Alan 1)       | Yaşam ve Dünya Bilimleri                  | Yaşam bilimleri ile yer bilimleri Leiden’de birlikte gruplanır. |
| **Physical Sciences** (Alan 3)   | Fiziksel Bilimler ve Mühendislik; Matematik ve Bilgisayar Bilimleri | AçıkAlex’in Fiziksel Bilimler kümesi hem fizik-çeşitli mühendislik disiplinlerini hem de matematik/bilgisayar bilimlerini içerir. Leiden bu iki altgrubu ayrı ana alana ayırır. |
| **Social Sciences** (Alan 2)     | Sosyal Bilimler ve Beşeri Bilimler         | OpenAlex Sosyal Bilimler alanı, Leiden’in Sosyal+Bişeri bilimler grubu ile örtüşür; açıkça “beşeri bilimler” ayrımı yapılmamıştır. |

Yani kısaca: *Health Sciences* → *Biyomedikal/Sağlık*, *Life Sciences* → *Yaşam/Dünya*, *Physical Sciences* hem *Fiziksel/Mühendislik* hem *Mat.*/*CS* (Matematik ve Bilgisayar) gruplarına, *Social Sciences* → *Sosyal/Beşeri* gruba denk gelir. Bu eşleştirme kuramsaldır; ayrıntıda bazı alt alanlar tam örtüşmeyebilir. Örneğin, OpenAlex’te “Mathematics” ve “Computer Science” bir arada Fiziksel Bilimler altında iken, Leiden’de Matematik/Bilgisayar ayrı bir alan sayılmıştır. Benzer şekilde Beşeri bilimler ayrı bir düzey yok, sosyal bilimler içinde. Anahtar kelimeler ise doğrudan Leiden sınıfları ile eşlenmez; onlar konuların alt detayları olarak çalışmanın içeriksel yönünü vurgular. 

## Uygulama Rehberi ve Entegrasyon 

OpenAlex konuları ve anahtar kelimeleri, araştırmacılar ve bilgi yöneticileri için birer araçtır. İşte uygulamada dikkat edilecek bazı öneriler:

- **API Kullanımı:** Yukarıda örneklendiği gibi `requests` veya `curl` ile OpenAlex API’sine ulaşılabilir. Büyük veri setlerinde ise CWTS tarafından sağlanan Google BigQuery tablolarından da yararlanılabilir. CWTS, OpenAlex verilerini 5 adet ilişkisel veri tabanına dönüştürmüştür; bunlardan *(4)* numaralı tablo, yayınların konu sınıflandırmasını içerir. Bu tablolar BigQuery’de `cwts_openalex` gibi projelerde mevcuttur ve SQL ile sorgulanabilir. Örneğin: 
  ```sql
  SELECT w.title, w.primary_topic_display_name, w.keywords
  FROM `cwts_openalex.works` w
  WHERE w.publication_year=2025 AND w.primary_topic_id = 'https://openalex.org/T10001';
  ``` 
- **Konsept ve Konu Çıkarımı:** Mevcut çalışmaların başlığı/özeti üzerinden konu veya anahtar kelime ataması yapmak isterseniz, OpenAlex’in “metin hakkındalık” (text-aboutness) uç noktasını kullanabilirsiniz. Buna çalışma metni veya özet göndererek sistemin size aynı modelle etiket atamasını sağlayabilirsiniz. Ayrıca, `openalex-topic-classification` veya `openalex-keywords` gibi depolardaki kodları indirip kendiniz çalıştırmak da mümkündür (ör. Zenodo’dan indirilen model ağırlıkları ile çalıştırma).
- **Kod Örnekleri:** Basit bir Python örneğiyle bir DOI veya Work ID’sine karşılık gelen konuları çekebilirsiniz: 
  ```python
  import requests
  work_id = "W1234567890"
  res = requests.get(f"https://api.openalex.org/works/{work_id}")
  data = res.json()
  print("Birincil konu:", data['primary_topic']['display_name'])
  print("Tüm konular:")
  for topic in data['topics']:
      print("-", topic['display_name'], "(score=", topic['score'], ")")
  ```
- **Çalışma Akışı:** Sistemden tutarlı sonuç almak için sabit bir çalışma akışı kurgulayın. Örneğin, araştırma projeniz boyunca belirli bir OpenAlex veri sürümü (snapshot) kullandığınızdan emin olun. API’da `/timestamp` parametresi ile belirli bir snapshot tarihi belirtebilirsiniz. Kodlarınızı ve sorgularınızı versiyonlayın, çıktıları kaydedin. CWTS BigQuery ortamını kullanıyorsanız proje ve dataset isimlerine dikkat edin. 

- **Dokümantasyon ve Kaynaklar:** OpenAlex’ın resmi belgeleri ve GitHub repolarındaki README’ler (örn. `openalex-topic-classification`, `openalex-keywords`) uygulamaya rehberlik eder. CWTS/Leiden blogları da sınıflandırma yaklaşımı hakkında değerli bilgileri (algoritma parametreleri, LLM istemleri, vb.) içerir. Bu kaynaklar akış şemaları, örnek çıktılar ve kullandıkları araçları açıklar. Ayrıca CWTS’nin Leiden Açık Sürüm veritabanı Zenodo üzerinde CC0 lisanslıdır; oradan CSV/Parquet olarak indirip kendi analizlerinize entegre edebilirsiniz. 

Aşağıdaki **iş akışı diyagramı** OpenAlex konu sınıflandırmasının genel sürecini özetlemektedir:  

```mermaid
flowchart LR
    A[Atıf Ağ Verisi] --> B[Citation-Based Kümeleme]
    B --> C[LLM ile Etiketleme]
    C --> D[Konular (Topics) Listesi]
    D --> E[Subfield/Field/Domain Ataması]
    F[Çalışma Metadata (başlık/özet/dergi)] --> G[Sınıflandırıcı (ML Model)]
    D --> G
    G --> H[Çalışmaya Konu Atanması (primary & diğer)]
    D --> I[Konulara Özel Anahtar Kelime Listesi]
    H --> I
    I --> J[Anahtar Kelime Aday Havuzu (max 30)]
    J --> K[Embedding ile Skorlama]
    K --> L[Eşik Filtresi]
    L --> M[En İyi 5 Kelime atama]
```  

## Sınırlamalar, Önyargılar ve Doğrulama 

OpenAlex konu/anahtar kelime sistemi güçlü bir otomatik etiketleme sağlar, ancak sınırlamaları da vardır:

- **Kapsam (Recall) vs Kesinlik (Precision):** Sistem yüksek kesinlikli konular atar ancak kavramsal etiketlere göre daha dar bir kapsama sahiptir. Yani, bir çalışma konular hiyerarşisinin sadece **bir köşesinde** sınıflandırılır. Örneğin istatistiğe değinen bir biyomedikal makale yalnızca “Biyomedikal İstatistikler” alt dalında etiketlenir, başka dallar göz ardı edilir (varyans düşüklüğü olur). Yayın kavramları (concepts) geri alınabilirdi ama OpenAlex daha özlü konular tercih ediyor.

- **Eksik Veri ve Önyargı:** Yaklaşık %12 oranında (2026 itibarıyla) çalışma ne başlık ne özet ne atıf içermediğinden konu atanmamıştır. Daha düşük atıflı veya altkültür alanlardaki çalışmaların kümelenmesi zayıf olabilir. Kümeleme yöntemi, büyük atıf gruplarını önceler; yeni veya az atıf almış konular zayıf temsil edilir. Ayrıca LLM etiketleme sürecinde (GPT-3.5) dil/alan önyargıları olabilir. Örneğin Michele Pasin’in incelemesinde bazı çalışmaların beklenmedik yerlere sınıflandırıldığı görüldü (tarih makalesi yanlışlıkla coğrafyayla etiketlenmiş). Dolayısıyla hatalı atamalar elenene kadar insan doğrulaması gerekebilir. 

- **Anahtar Kelime Kısıtları:** Her konuda sadece 10 ön-tanımlı kelime vardır. Büyük konularda bu sayı yetersiz kalabilir; ilgi alanına özgü daha fazla terim eksik kalabilir. Ayrıca embedding skoru eşiği, bazen ilgili bir kelimeyi atabilir. Öte yandan, BGE-M3 çokdilli olduğu için farklı dillerdeki çalışmalar da az çok kapsanabiliyor, bu bir avantajdır.

- **Güncelleme Sıklığı ve Verinin Kaynağı:** Konular, büyük atıf ağının kümeleme sonucu olarak elde edildiği için çok ağır hesaplama gerektirir. Bu nedenle OpenAlex konuları, her yenilemede (snapshot) yeniden oluşturulmaz. Resmî yardım metinleri “Son güncelleme: Ağustos 11, 2026” gibi bir tarih gösterir. Yani şu anki konular muhtemelen 2023 civarı bir ağa dayanıyor. Güncelleme sıklığı açıkça belirtilmemiştir. Araştırmacılar, tutarlılık için kullandıkları veri sürümünü (örneğin 2023 sonu snapshot) sabitlemelidir. 

- **Doğrulama (Validation):** Sınıflandırmanın doğruluğu resmi olarak tam ölçülmemiştir; Leiden ekibi “sistematik bir değerlendirme yapmadık, ancak LLM’li etiketler iyi görünüyor” demiştir. Bazı uygulamalarda (örneğin deneysel veri kümeleri) konu sınıflandırma kesinliği %50–60 civarında rapor edilmiştir. Çapraz doğrulama için Web of Science veya Scopus sınıflandırmasıyla kıyaslama, bağımsız uzman etiketlemesi veya bilimsel topluluklar arası tutarlılık analizleri yapılabilir. Ayrıca, OpenAlex’te kavramlar (concepts) hâlâ tutuluyor; ihtiyaç halinde konulara ek olarak kavram bazlı aramalarla kapsam artırılabilir. Sistematik hata incelemesi için kendi kurumunuzdan tanıdık yayınları filtreleyip konu atamalarını kontrol etmek iyi bir yöntemdir. 

Özetle, OpenAlex konu ve anahtar kelime sınıflandırması **yüksek kapsayıcılıkta ve sürekli güncellenen bir açık kaynak sistemi** sunar, ancak çıktılarından tam güvenilir sonuçlar alabilmek için yukarıdaki sınırlamaları göz önünde bulundurmak gerekir. Sonuçları çapraz kontrol ederek veya manuel örnekleme ile doğrulayarak güven düzeyinizi artırabilirsiniz. 

## Sonuç ve Öneriler 

OpenAlex konu/anahtar kelime sistemini projelerinize entegre etmek için:

- API dokümantasyonundaki rehberleri takip edin. Örneğin `/works` uç noktasına filtre eklemek, 1000’lerce başlığı tek tek indirmek yerine hızlı veri çekmeyi sağlar.
- CWTS/Leiden’in önerdiği **birincil alt-alan normalizasyonu**ndan yararlanın. Her çalışmanın birincil alt-alan/alanı üzerinden FWCI vb. metrikleri karşılaştırabilirsiniz.
- Mümkünse OpenAlex’ın sağladığı özgür sorgu ortamlarını (BigQuery, Zenodo verileri) tercih edin. Tüm veriler açık olduğu için kodunuz tekrarlanabilir ve paylaşılabilir. 
- Daha da derin analizler için açık kaynak kodlu paketlere (örneğin `openalex-topic-classification` Python paketine) bakabilirsiniz. Başlangıç için bellek ve işlem gereksinimleri az ise resmi API, yoksa Zenodo’dan indirilen paraketler veya CWTS veritabanları kullanılabilir. 
- Kaynak kod ve verilerin atıfları hem OpenAlex hem CWTS tarafından sağlanmıştır. Daha ayrıntılı bilgi için OpenAlex’ın yardım sayfaları ve CWTS Leiden blogları ile GitHub depolarına göz atabilirsiniz. Son olarak, sistem dinamik olduğundan her kullanımdan önce güncel belgelere başvurmak önemlidir. 

**Daha fazla okuma için:** OpenAlex konularını anlatan yardım sayfaları, `openalex-topic-classification` ve `openalex-keywords` GitHub depoları, CWTS Leiden Madtrics blog yazıları ve Leiden Open Edition veri açıklamaları başta olmak üzere kaynaklar incelenebilir. Bu kaynaklar, model parametrelerinden JSON şemalarına kadar kapsamlı teknik bilgi içerir.