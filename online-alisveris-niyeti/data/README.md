# Veri: Online Shoppers Purchasing Intention Dataset

| Alan | Bilgi |
|---|---|
| Veri kümesi | Online Shoppers Purchasing Intention Dataset |
| Kaynak | UCI Machine Learning Repository — <https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset> |
| Oluşturanlar | C. Sakar, Yomi Kastro |
| Bağış tarihi | 30.08.2018 (UCI: "Donated on 8/30/2018") |
| Veri kümesi DOI | [10.24432/C5F88Q](https://doi.org/10.24432/C5F88Q) |
| Lisans | Creative Commons Attribution 4.0 International (CC BY 4.0): uygun atıf yapılması koşuluyla paylaşım ve uyarlamaya izin verir |
| İndirme bağlantısı | <https://archive.ics.uci.edu/static/public/468/online+shoppers+purchasing+intention+dataset.zip> |
| İndirme tarihi | 14.12.2026 |
| Dosya | `raw/online_shoppers_intention.csv` |
| SHA256 | `b3055ee355f59134d851d32641183cb4a8b45def7124d2f50442a042f358e0d9` |

## Atıf

**Veri kümesi** (UCI sayfasındaki APA biçimi):

> Sakar, C. & Kastro, Y. (2018). Online Shoppers Purchasing Intention Dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q.

**İlişkili makale** (UCI sayfasındaki "Introductory Paper" bölümü):

> C. O. Sakar, S. Polat, Mete Katircioglu, Yomi Kastro (2019). *Real-time prediction of online shoppers' purchasing intention using multilayer perceptron and LSTM recurrent neural networks.* Neural Computing & Applications.

Makalenin cilt, sayfa ve DOI bilgisi UCI sayfasında belirtilmemiş.

## Yeniden üretme

Repo kökünden:

```powershell
python src/veri_indir.py     # zip'i indirir, CSV'yi çıkarır, SHA256 yazdırır
python src/veri_kontrol.py   # boyut, tipler, eksik/tekrar, sınıf dağılımı, aralıklar
```

## Sütunlar

UCI'ya göre 12.330 oturum, 10 sayısal ve 8 kategorik öznitelik var; hedef değişken `Revenue`. UCI değişken tablosunda tek tek açıklama sütunu boş. Aşağıdaki anlamlar, UCI sayfasındaki "Additional Variable Information" metninden alınmıştır.

| Sütun | UCI tipi | Anlamı |
|---|---|---|
| `Administrative` | Integer | Oturumda ziyaret edilen "Administrative" türü sayfa sayısı |
| `Administrative_Duration` | Integer | Bu sayfa türünde geçirilen toplam süre (birim belirtilmemiş) |
| `Informational` | Integer | Oturumda ziyaret edilen "Informational" türü sayfa sayısı |
| `Informational_Duration` | Integer | Bu sayfa türünde geçirilen toplam süre (birim belirtilmemiş) |
| `ProductRelated` | Integer | Oturumda ziyaret edilen "Product Related" türü sayfa sayısı |
| `ProductRelated_Duration` | Continuous | Bu sayfa türünde geçirilen toplam süre (birim belirtilmemiş) |
| `BounceRates` | Continuous | Google Analytics hemen çıkma oranı: siteye o sayfadan girip başka istek tetiklemeden ayrılan ziyaretçilerin yüzdesi |
| `ExitRates` | Continuous | Google Analytics çıkış oranı: sayfanın tüm görüntülemeleri içinde oturumun son görüntülemesi olanların yüzdesi |
| `PageValues` | Integer | Kullanıcının e-ticaret işlemini tamamlamadan önce ziyaret ettiği sayfanın ortalama değeri |
| `SpecialDay` | Integer | Ziyaret zamanının özel bir güne (ör. Anneler Günü, Sevgililer Günü) yakınlığı; 0 ile 1 arası |
| `Month` | Categorical | Ziyaretin yapıldığı ay |
| `OperatingSystems` | Integer | İşletim sistemi (kod; kodların anlamı belirtilmemiş) |
| `Browser` | Integer | Tarayıcı (kod; kodların anlamı belirtilmemiş) |
| `Region` | Integer | Bölge (kod; kodların anlamı belirtilmemiş) |
| `TrafficType` | Integer | Trafik türü (kod; kodların anlamı belirtilmemiş) |
| `VisitorType` | Categorical | Ziyaretçi türü: geri dönen ya da yeni ziyaretçi |
| `Weekend` | Binary | Ziyaret tarihinin hafta sonu olup olmadığı |
| `Revenue` | Binary (hedef) | Oturumun satın alma ile sonuçlanıp sonuçlanmadığı (sınıf etiketi) |

Not: UCI tablosundaki tipler CSV ile her zaman uyuşmuyor. Örneğin `PageValues`, `SpecialDay` ve `*_Duration` sütunları CSV'de ondalıklı (pandas `float64`) okunuyor.

## İlk kontrollerden notlar (`src/veri_kontrol.py`)

- 12.330 satır, 18 sütun; eksik değer yok.
- 125 satır, başka bir satırın birebir tekrarı.
- `Revenue`: False 10.422 (%84,53), True 1.908 (%15,47). Sınıflar dengesiz.
- Sayısal sütunlarda negatif değer yok.
- `Month` 10 değer alıyor: Jan ve Apr yok, Haziran `June` olarak yazılmış (diğer aylar 3 harfli).
- `VisitorType` değerleri: `New_Visitor`, `Returning_Visitor`, `Other`.
