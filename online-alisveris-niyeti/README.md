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
├── notebooks/        # proje.ipynb: veri hazırlama, EDA ve modelleme
├── models/           # Eğitilmiş model dosyaları (.joblib)
├── reports/          # Proje raporu ve şekiller
├── src/              # Python kodu (ayarlar.py, veri_indir.py, veri_kontrol.py; API ilerleyen PR'larda)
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

4. Notebook'u çalıştırın (`notebooks/proje.ipynb`; şu an veri hazırlama, EDA, model karşılaştırması, hiperparametre/eşik ayarı ve tek seferlik test değerlendirmesi; tam çalıştırma yaklaşık 10 dakika sürer). Model bölümleri birkaç dakika sürebildiği için hücre başına zaman aşımı 1800 sn verilir.

   Baştan sona, çıktıları dosyaya yazarak:

   ```powershell
   jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 notebooks/proje.ipynb
   ```

   Etkileşimli açmak için:

   ```powershell
   jupyter notebook notebooks/proje.ipynb
   ```

5. API'yi başlatın — *ilerleyen PR'larda eklenecek*:

   ```powershell
   uvicorn src.api:app --reload
   ```

6. Testleri çalıştırın (repo kökünden; ayarlar `pytest.ini` dosyasında, ağ gerektirmez):

   ```powershell
   pytest
   ```

## Teslim paketi

- [ ] Notebook: veri keşfi, ön işleme, modelleme ve değerlendirme (`notebooks/`)
- [ ] Eğitilmiş model: `joblib` dosyası (`models/`)
- [ ] Tahmin API'si: FastAPI (`src/`)
- [ ] Rapor (`reports/`)
