# online-alisveris-niyeti

Veri Bilimi dersi projesi: bir e-ticaret oturumunun **satın alma ile sonuçlanıp sonuçlanmayacağını** tahmin eden ikili sınıflandırma modeli.

## Amaç

Oturum davranışı verilerinden (ziyaret edilen sayfa türleri, sayfalarda geçirilen süre, hemen çıkma/çıkış oranları, ziyaretçi türü, ay vb.) yola çıkarak `Revenue` hedef değişkenini (satın alma: evet/hayır) tahmin etmek; en iyi modeli kaydetmek ve bir API üzerinden sunmak.

## Veri kümesi

- **Ad:** UCI Machine Learning Repository — *Online Shoppers Purchasing Intention Dataset*
- **Görev:** İkili sınıflandırma (hedef: `Revenue`)
- **Kaynak:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset) — Sakar, C. & Kastro, Y. (2018), DOI [10.24432/C5F88Q](https://doi.org/10.24432/C5F88Q)
- **Lisans:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- Ayrıntılar (makale künyesi, SHA256, sütun açıklamaları): [data/README.md](data/README.md)

## Klasör yapısı

```
online-alisveris-niyeti/
├── data/
│   ├── README.md     # Veri kaynağı, lisans, sütunlar
│   └── raw/          # Ham veri (online_shoppers_intention.csv)
├── notebooks/        # proje.ipynb: veri hazırlama, EDA, modelleme, değerlendirme, model kaydı, ek analizler
├── models/           # satin_alma_modeli.joblib + model_bilgisi.json
├── reports/          # ozet_sonuc_raporu.docx + sekiller/ (PNG)
├── src/              # Python kodu (ayarlar.py, veri_indir.py, veri_kontrol.py, api.py, rapor_olustur.py)
│   └── arayuz/       # index.html: Türkçe web arayüzü (GET /)
├── tests/            # pytest testleri
├── pytest.ini        # pytest ayarları
├── requirements.txt  # Sabitlenmiş bağımlılıklar
└── README.md
```

## Nasıl çalıştırılır

Gereksinim: Python 3.12 (sürüm `requirements.txt` başında yazılıdır).

1. Sanal ortamı oluşturup etkinleştirin:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   (macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`)

2. Bağımlılıkları kurun:

   ```powershell
   pip install -r requirements.txt
   ```

3. Veriyi indirin ve ilk kontrolleri çalıştırın (CSV repoda zaten var; bu adım yeniden üretmek içindir):

   ```powershell
   python src/veri_indir.py
   python src/veri_kontrol.py
   ```

4. Notebook'u çalıştırın (`notebooks/proje.ipynb`: veri hazırlama, EDA, model karşılaştırması, hiperparametre/eşik ayarı, tek seferlik test değerlendirmesi, model kaydı ve 10. bölümde ek analizler (bootstrap güven aralığı, özellik önemi, ağaç kuralları, sonuç ve öneriler); tam çalıştırma yaklaşık 10 dakika sürer, `models/` altındaki dosyaları yeniden yazar). Model bölümleri birkaç dakika sürebildiği için hücre başına zaman aşımı 1800 sn verilir.

   Baştan sona, çıktıları dosyaya yazarak:

   ```powershell
   jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 notebooks/proje.ipynb
   ```

   Etkileşimli açmak için:

   ```powershell
   jupyter notebook notebooks/proje.ipynb
   ```

5. API'yi başlatın (ayrıntılar aşağıda, "Model ve API" bölümünde):

   ```powershell
   uvicorn src.api:app --reload
   ```

6. Testleri çalıştırın (repo kökünden; ayarlar `pytest.ini` dosyasında, ağ gerektirmez):

   ```powershell
   pytest
   ```

## Model ve API

### Model dosyaları

- `models/satin_alma_modeli.joblib`: final model. Ön işleme (one-hot vb.) ve Karar Ağacı tek bir scikit-learn `Pipeline` olarak kayıtlı. Notebook'un 9. bölümünde, 8h'de tüm eğitim kümesine fit edilen modelden üretilir.
- `models/model_bilgisi.json`: modelin kimlik kartı. İçinde model adı ve hiperparametreler (`max_depth=6`, `min_samples_leaf=50`, `ccp_alpha=0.0005`), karar eşiği (`0.3333…`, olasılık ≥ eşik ise "satın alır"), özellik listesi ve türleri, eğitimde görülen `Month`/`VisitorType` değerleri, kütüphane sürümleri, test metrikleri ve sınırlamalar bulunur.

**Sürüm bağlılığı:** joblib dosyası onu kaydeden scikit-learn sürümüne (`model_bilgisi.json` → `surumler`, şu an 1.10.0) bağlıdır. Farklı bir sürümle yüklemek uyarı verebilir veya hata verebilir; `requirements.txt`'teki sürümleri kullanın. `tests/test_model.py` bu sürüm eşleşmesini kontrol eder.

### API'yi çalıştırma

```powershell
uvicorn src.api:app --reload
```

- Web arayüzü: <http://127.0.0.1:8000/> (aşağıda "Arayüz" bölümü)
- Etkileşimli teknik belgeler: <http://127.0.0.1:8000/docs>
- `GET /saglik`: `{durum, model_yuklu, model_adi, esik}`
- `POST /tahmin`: 17 özellik alır (alan açıklamaları ve izin verilen aralıklar `/docs` sayfasında). Yanıt `{satin_alma_olasiligi, satin_alma_tahmini, esik, mesaj, uyari}` biçimindedir. Geçersiz girdi `422`, model dosyası yoksa `503` döner.
- Model klasörü varsayılan olarak `models/`; `MODEL_DIZINI` ortam değişkeniyle değiştirilebilir.

### Örnek istek

Girdi, veri kümesindeki **ilk satır** (CSV indeks 0, gerçek `Revenue=False`). Özel olarak seçilmiş bir örnek değildir.

curl:

```bash
curl -X POST http://127.0.0.1:8000/tahmin -H "Content-Type: application/json" -d '{"Administrative": 0, "Administrative_Duration": 0.0, "Informational": 0, "Informational_Duration": 0.0, "ProductRelated": 1, "ProductRelated_Duration": 0.0, "BounceRates": 0.2, "ExitRates": 0.2, "PageValues": 0.0, "SpecialDay": 0.0, "Month": "Feb", "OperatingSystems": 1, "Browser": 1, "Region": 1, "TrafficType": 1, "VisitorType": "Returning_Visitor", "Weekend": false}'
```

PowerShell:

```powershell
$govde = @{ Administrative = 0; Administrative_Duration = 0.0; Informational = 0; Informational_Duration = 0.0; ProductRelated = 1; ProductRelated_Duration = 0.0; BounceRates = 0.2; ExitRates = 0.2; PageValues = 0.0; SpecialDay = 0.0; Month = "Feb"; OperatingSystems = 1; Browser = 1; Region = 1; TrafficType = 1; VisitorType = "Returning_Visitor"; Weekend = $false } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/tahmin -ContentType "application/json" -Body $govde
```

Gerçek yanıt (yerel `uvicorn src.api:app --port 8000` duman testinde alındı):

```json
{"satin_alma_olasiligi": 0.0191, "satin_alma_tahmini": false, "esik": 0.3333333333333333, "mesaj": "Satın alma olasılığı %1.9. Model bu oturumun satın alma ile sonuçlanmayacağını tahmin ediyor.", "uyari": "Bu tahmin büyük ölçüde PageValues değerine dayanır ve kesin bir sonuç değildir; yalnızca bir olasılık tahminidir."}
```

Aynı duman testinde `Revenue=True` olan ilk satır (CSV indeks 65, `PageValues=22.92`) için yanıt `satin_alma_olasiligi: 0.8991`, `satin_alma_tahmini: true` oldu. Bu satırların eğitim ya da test kümesinde olup olmadığına bakılmadı; bunlar performans ölçümü değil, yalnızca API'nin çalıştığını gösteren örnekler.

### Arayüz

API çalışırken tarayıcıda <http://127.0.0.1:8000/> adresini açın. Tek sayfalık Türkçe arayüz (`src/arayuz/index.html`, `GET /` ile sunulur):

- 17 özellik dört grupta toplanmış bir formla girilir (sayfa ziyaretleri ve süreler, oranlar ve sayfa değeri, zaman ve ziyaretçi, cihaz ve trafik). Her alanın Türkçe etiketi ve izin verilen aralığı yazılıdır.
- İki "Örnek yükle" düğmesi veri kümesinden gerçek satırları doldurur: ilk satır (indeks 0) ve `Revenue=True` olan ilk satır (indeks 65). Bunlar seçilmiş güzel örnekler değildir.
- "Tahmin et" düğmesi `POST /tahmin` çağırır. Sonuç kartında olasılık yüzde olarak, eşik çizgisi işaretli bir çubuk, "Satın alır / Satın almaz" etiketi ve API'nin mesaj/uyarı metinleri gösterilir.
- Girdi hatasında (`422`) hangi alanın neden hatalı olduğu Türkçe listelenir; model yüklü değilse (`503`) bu belirtilir. Doğrulama tarayıcıda değil API'de yapılır.
- Sayfa dış kaynak (CDN, yazı tipi, kütüphane) kullanmaz; internet bağlantısı olmadan çalışır.

`/docs` sayfası ise geliştiriciler için teknik API belgesidir (FastAPI'nin otomatik ürettiği Swagger arayüzü).

### Sınırlamalar

- **PageValues bağımlılığı:** Model büyük ölçüde `PageValues`'e dayanır. Bu sütun olmadan CV F1 0.6552'den 0.1467'ye düştü. Ağaçta PageValues'in önemi 0.805 (notebook 8e).
- **Basit kurala göre sınırlı kazanç:** Testte final model F1 0.6845, "PageValues > 0 ise satın alır" kuralı F1 0.6703 (notebook 8h).
- **Eşik:** 0.3333 eşiği, eğitim OOF tahminlerinde F1'i en büyütecek şekilde seçildi. Farklı bir iş hedefi (ör. daha yüksek recall) farklı bir eşik gerektirir.
- **Ay desteği:** Eğitim verisinde Jan ve Apr yok; API bu ayları `422` ile reddeder.
- Sonuçlar tek bir eğitim/test bölmesine dayanır.

## Rapor

Özet sonuç raporu: [`reports/ozet_sonuc_raporu.docx`](reports/ozet_sonuc_raporu.docx) (Word, A4, Türkçe). Raporda amaç ve veri, veri hazırlama, keşifsel analiz, model karşılaştırması, iyileştirme, PageValues bağımlılığı ve özellik önemi, nihai test sonucu ve bootstrap güven aralıkları, model/API ve sınırlamalar bölümleri ile 5 şekil (`reports/sekiller/`) yer alır. Rapordaki sayılar notebook çıktılarından ve `models/model_bilgisi.json`'dan alınmıştır.

Raporu yeniden üretmek için (repo kökünden):

```powershell
python src/rapor_olustur.py
```

Rapor metni `src/rapor_olustur.py` içinde sabittir. Notebook yeniden çalıştırılıp sonuçlar değişirse metindeki sayılar elle güncellenmelidir.

## Teslim paketi

- [x] Notebook: veri keşfi, ön işleme, modelleme ve değerlendirme (`notebooks/proje.ipynb`)
- [x] Eğitilmiş model: `joblib` dosyası ve kimlik kartı (`models/satin_alma_modeli.joblib`, `models/model_bilgisi.json`)
- [x] Tahmin API'si: FastAPI (`src/api.py`) ve testler (`tests/`)
- [x] Rapor: `reports/ozet_sonuc_raporu.docx`
