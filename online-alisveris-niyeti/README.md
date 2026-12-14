# online-alisveris-niyeti

Veri Bilimi dersi projesi: bir e-ticaret oturumunun **satın alma ile sonuçlanıp sonuçlanmayacağını** tahmin eden ikili sınıflandırma modeli.

## Amaç

Oturum davranışı verilerinden (ziyaret edilen sayfa türleri, sayfalarda geçirilen süre, hemen çıkma/çıkış oranları, ziyaretçi türü, ay vb.) yola çıkarak `Revenue` hedef değişkenini (satın alma: evet/hayır) tahmin etmek; en iyi modeli kaydetmek ve bir API üzerinden sunmak.

## Veri kümesi

- **Ad:** UCI Machine Learning Repository — *Online Shoppers Purchasing Intention Dataset*
- **Görev:** İkili sınıflandırma (hedef: `Revenue`)
- **Kaynak ve lisans:** PR 2'de doldurulacak.

## Klasör yapısı

```
online-alisveris-niyeti/
├── data/
│   └── raw/          # Ham veri (PR 2'de eklenecek)
├── notebooks/        # Keşifsel analiz ve modelleme notebook'ları
├── models/           # Eğitilmiş model dosyaları (.joblib)
├── reports/          # Proje raporu ve şekiller
├── src/              # Yeniden kullanılabilir Python kodu ve API
├── tests/            # pytest testleri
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

3. Notebook'u çalıştırın — *ilerleyen PR'larda eklenecek*:

   ```powershell
   jupyter notebook notebooks/
   ```

4. API'yi başlatın — *ilerleyen PR'larda eklenecek*:

   ```powershell
   uvicorn src.api:app --reload
   ```

5. Testleri çalıştırın — *testler ilerleyen PR'larda eklenecek*:

   ```powershell
   pytest
   ```

## Teslim paketi

- [ ] Notebook: veri keşfi, ön işleme, modelleme ve değerlendirme (`notebooks/`)
- [ ] Eğitilmiş model: `joblib` dosyası (`models/`)
- [ ] Tahmin API'si: FastAPI (`src/`)
- [ ] Rapor (`reports/`)
