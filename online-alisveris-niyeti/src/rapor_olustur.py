"""Özet sonuç raporunu Word (.docx) olarak üretir.

Kullanım (repo kökünden):
    python src/rapor_olustur.py

Çıktı: reports/ozet_sonuc_raporu.docx
Rapordaki sayılar notebooks/proje.ipynb çıktılarından ve models/model_bilgisi.json'dan alınmıştır.
Notebook yeniden çalıştırılıp sonuçlar değişirse bu metin elle güncellenmelidir.
"""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

KOK = Path(__file__).resolve().parents[1]
SEKILLER = KOK / "reports" / "sekiller"
CIKTI = KOK / "reports" / "ozet_sonuc_raporu.docx"
YAZI_TIPI = "Calibri"


# ---------------------------------------------------------------- yardımcılar
def yazi_tipi_ayarla(stil, boyut=None, kalin=None):
    stil.font.name = YAZI_TIPI
    rpr = stil.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    for nitelik in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(nitelik), YAZI_TIPI)
    for nitelik in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(nitelik)) is not None:
            del rfonts.attrib[qn(nitelik)]
    if boyut is not None:
        stil.font.size = Pt(boyut)
    if kalin is not None:
        stil.font.bold = kalin


def belge_hazirla() -> Document:
    belge = Document()
    bolum = belge.sections[0]
    bolum.orientation = WD_ORIENT.PORTRAIT
    bolum.page_width, bolum.page_height = Cm(21.0), Cm(29.7)  # A4
    for kenar in ("left_margin", "right_margin"):
        setattr(bolum, kenar, Cm(2.2))
    bolum.top_margin = bolum.bottom_margin = Cm(2.0)

    normal = belge.styles["Normal"]
    yazi_tipi_ayarla(normal, 11)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.08
    for ad, boyut in (("Title", 22), ("Heading 1", 14), ("Heading 2", 12), ("Caption", 9)):
        yazi_tipi_ayarla(belge.styles[ad], boyut)
    belge.styles["Heading 1"].paragraph_format.space_before = Pt(10)
    belge.styles["Heading 1"].paragraph_format.space_after = Pt(4)
    for ad in ("List Bullet",):
        yazi_tipi_ayarla(belge.styles[ad], 11)
        belge.styles[ad].paragraph_format.space_after = Pt(2)
    belge.core_properties.title = "Online Alışveriş Satın Alma Niyeti: Özet Sonuç Raporu"
    belge.core_properties.author = "Arda Mert İnce"
    belge.core_properties.language = "tr-TR"
    return belge


def zengin_metin(paragraf, metin: str):
    """**kalın** ve `kod` işaretlerini destekleyen basit metin ekleyici."""
    import re

    for parca in re.split(r"(\*\*.+?\*\*|`.+?`)", metin):
        if not parca:
            continue
        if parca.startswith("**"):
            paragraf.add_run(parca[2:-2]).bold = True
        elif parca.startswith("`"):
            run = paragraf.add_run(parca[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(10)
        else:
            paragraf.add_run(parca)
    return paragraf


def paragraf(belge, metin: str):
    return zengin_metin(belge.add_paragraph(), metin)


def madde(belge, metin: str):
    return zengin_metin(belge.add_paragraph(style="List Bullet"), metin)


def tablo(belge, basliklar, satirlar, genislikler=None):
    t = belge.add_table(rows=1, cols=len(basliklar))
    t.style = belge.styles["Table Grid"]  # ince tek çizgi kenarlık
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for hucre, baslik in zip(t.rows[0].cells, basliklar):
        run = hucre.paragraphs[0].add_run(baslik)
        run.bold = True
        run.font.size = Pt(10)
    for satir in satirlar:
        hucreler = t.add_row().cells
        for hucre, deger in zip(hucreler, satir):
            hucre.paragraphs[0].add_run(str(deger)).font.size = Pt(10)
    if genislikler:
        for satir in t.rows:
            for hucre, g in zip(satir.cells, genislikler):
                hucre.width = Cm(g)
    for satir in t.rows:
        for hucre in satir.cells:
            hucre.paragraphs[0].paragraph_format.space_after = Pt(0)
    belge.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


SEKIL_NO = [0]


def sekil(belge, dosya: str, aciklama: str, genislik_cm: float = 15.0):
    SEKIL_NO[0] += 1
    p = belge.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(SEKILLER / dosya), width=Cm(genislik_cm))
    alt = belge.add_paragraph(style="Caption")
    alt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    alt.add_run(f"Şekil {SEKIL_NO[0]}: {aciklama}")


# ---------------------------------------------------------------- içerik
def kapak(belge):
    for _ in range(5):
        belge.add_paragraph()
    baslik = belge.add_paragraph(style="Title")
    baslik.alignment = WD_ALIGN_PARAGRAPH.CENTER
    baslik.add_run("Online Alışveriş Satın Alma Niyeti: Özet Sonuç Raporu")
    alt = belge.add_paragraph()
    alt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = alt.add_run("Veri Bilimi ve Uygulamalı Makine Öğrenmesi dersi proje ödevi")
    r.font.size = Pt(14)
    for _ in range(6):
        belge.add_paragraph()
    bilgiler = [
        ("Öğrenci", "Arda Mert İnce"),
        ("Öğrenci No", "363425012"),
        ("Ders", "Veri Bilimi ve Uygulamalı Makine Öğrenmesi"),
        ("Öğretim görevlisi", "Öğr. Gör. Fatih Kazdal"),
        ("Program", "Marmara Üniversitesi, Yapay Zeka Operatörlüğü (2. sınıf)"),
        ("Tarih", "Aralık 2026"),
    ]
    for etiket, deger in bilgiler:
        p = belge.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.add_run(f"{etiket}: ").bold = True
        p.add_run(deger)
    belge.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def icerik(belge):
    # 1
    belge.add_heading("1. Amaç ve veri", level=1)
    paragraf(belge, "**Amaç:** Bir e-ticaret oturumunun satın alma (`Revenue`) ile bitip bitmeyeceğini tahmin eden bir ikili sınıflandırma modeli kurmak.")
    paragraf(belge, "**Veri:** UCI Machine Learning Repository, Online Shoppers Purchasing Intention Dataset (lisans: Creative Commons Attribution 4.0 International, CC BY 4.0). Veride 12.330 oturum, 17 özellik ve hedef değişken bulunuyor. Satın alma oranı %15,47 (1.908 oturum).")
    paragraf(belge, "**Veri kümesi atfı:** Sakar, C. & Kastro, Y. (2018). Online Shoppers Purchasing Intention Dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q.")
    paragraf(belge, "**İlişkili makale:** C. O. Sakar, S. Polat, Mete Katircioglu, Yomi Kastro (2019). Real-time prediction of online shoppers' purchasing intention using multilayer perceptron and LSTM recurrent neural networks. Neural Computing & Applications.")

    # 2
    belge.add_heading("2. Veri hazırlama", level=1)
    madde(belge, "Eksik değer 0, negatif değer 0; süre sütunlarında `-1` yok. Bu yüzden doldurma veya silme yapılmadı.")
    madde(belge, "125 birebir tekrar eden satır (hepsi Revenue=0) bölmeden önce kaldırıldı. Aynı satırın hem eğitimde hem testte olması sızıntı yaratır. Sınırlama: oturum kimliği yok, bazı kopyalar gerçekten ayrı oturumlar olabilir. Kalan veri 12.205 satır, pozitif oranı %15,63.")
    madde(belge, "Kategorik değişkenler (Month, VisitorType ve kod sütunları OperatingSystems, Browser, Region, TrafficType) one-hot kodlandı; süreler modele göre ölçeklendi. Tüm ön işleme bir Pipeline içinde ve **yalnızca eğitim verisine** fit edildi.")
    madde(belge, "Stratified %80/%20 bölme (random_state=42): eğitim 9.764, test 2.441 satır (382 pozitif).")
    madde(belge, "Aykırı süreler incelendi ama silinmedi. IQR kuralına göre aykırı sayıları: Administrative_Duration 937, Informational_Duration 1.917, ProductRelated_Duration 751. Gerekçeler: IQR sıfır ağırlıklı dağılımda yanıltıcı; aykırı oturumlarda satın alma oranı daha yüksek (ProductRelated'de %29,69'a karşı %14,46); hata olduklarına dair kanıt yok.")

    # 3
    belge.add_heading("3. Keşifsel analiz (yalnızca eğitim kümesi)", level=1)
    madde(belge, "Süreler sağa çarpık (ortalama / medyan): ProductRelated_Duration 1207,26 / 617,0; Administrative_Duration 82,22 / 9,0; Informational_Duration 34,95 / 0,0.")
    madde(belge, "Revenue ile en yüksek korelasyonlar: PageValues 0,488, ExitRates −0,205, ProductRelated 0,148, BounceRates −0,144. Özellikler arasında BounceRates–ExitRates 0,900.")
    madde(belge, "Satın alma oranı: Kasım %25,40 (n=2.358), Şubat %2,08 (n=144, küçük grup); yeni ziyaretçi %24,09, geri dönen ziyaretçi %14,20.")
    madde(belge, "PageValues=0 oturumlarda satın alma oranı %3,93 (n=7.577), PageValues>0 oturumlarda %56,15 (n=2.187). Satın alanların %80,47'si PageValues>0 grubunda.")
    sekil(belge, "korelasyon_heatmap.png", "Sayısal özellikler ve Revenue için Pearson korelasyon matrisi (eğitim kümesi).", 13.0)

    # 4
    belge.add_heading("4. Modelleme ve karşılaştırma", level=1)
    paragraf(belge, "5 katlı stratified çapraz doğrulama (CV), yalnızca eğitim kümesi, varsayılan hiperparametreler:")
    tablo(belge, ["Model", "F1", "Recall", "Precision", "PR-AUC", "Eğitim−CV F1"], [
        ["KNN (log1p+StandardScaler)", "0,5877", "0,5295", "0,6616", "0,5874", "0,1212"],
        ["Karar Ağacı", "0,5588", "0,5636", "0,5547", "0,3810", "0,4412"],
        ["ComplementNB", "0,4006", "0,7241", "0,2769", "0,3490", "0,0047"],
        ["Dummy (en sık sınıf)", "0", "0", "0", "0,1563", "0"],
    ], [5.2, 1.9, 1.9, 2.0, 1.9, 2.5])
    madde(belge, "Dummy hiç satın alma tahmin etmeden accuracy 0,8437 alıyor; bu yüzden accuracy tek başına yanıltıcı. Ölçüt olarak F1, Recall, Precision ve PR-AUC kullanıldı.")
    madde(belge, "KNN ölçekleyici seçimi (CV F1): log1p+StandardScaler 0,5877, RobustScaler 0,5782, StandardScaler 0,4759.")
    madde(belge, "Naive Bayes: ComplementNB 0,4006, GaussianNB 0,2797 (precision 0,1630).")
    madde(belge, "Basit kural \"PageValues>0 ise satın alır\" eğitimde F1 0,6615 (recall 0,8047, precision 0,5615) ile tüm varsayılan modelleri geçti.")

    # 5
    belge.add_heading("5. İyileştirme", level=1)
    madde(belge, "GridSearchCV (F1, yalnızca eğitim kümesi): KNN için k=11, uniform, p=2 → CV F1 0,6120. Karar Ağacı için max_depth=6, min_samples_leaf=50, ccp_alpha=0,0005, class_weight=None → CV F1 0,6552.")
    madde(belge, "Eşik ayarı (eğitim OOF tahminleri): KNN eşik 0,3636 → F1 0,6490, recall 0,7123. Karar Ağacı eşik 0,3333 → F1 0,6781, recall 0,7235, precision 0,6382.")
    madde(belge, "Overfitting: Karar Ağacı'nda eğitim−CV F1 farkı 0,4412'den 0,0245'e, KNN'de 0,1212'den 0,0514'e indi.")
    madde(belge, "**Final model:** eşik ayarlı Karar Ağacı.")
    madde(belge, "Not: max_depth=1 olan ağaç CV F1 0,6628 verdi. Bu değer ızgaranın dışında kaldı ve ızgara sonradan değiştirilmedi. Sonuç, modelin özünde bir PageValues eşiğine yakın olduğunu gösteriyor.")
    sekil(belge, "pr_egrisi.png", "Precision–Recall eğrileri (eğitim OOF olasılıkları), seçilen eşikler ve PageValues>0 kuralı.", 12.5)
    sekil(belge, "overfitting_egrileri.png", "Aşırı öğrenme kontrolü: Karar Ağacı (max_depth) ve KNN (n_neighbors) için eğitim ve CV F1.", 15.0)

    # 6
    belge.add_heading("6. PageValues bağımlılığı", level=1)
    paragraf(belge, "PageValues çıkarıldığında (aynı hiperparametreler, 0,5 eşiği) CV F1 değerleri: KNN 0,6120 → 0,1504; Karar Ağacı 0,6552 → 0,1467. Ağaçta PageValues'in özellik önemi 0,8050. **Yorum:** Veri kümesindeki en güçlü sinyal PageValues; diğer özellikler tek başına zayıf.")
    paragraf(belge, "Final ağaçta (yalnızca eğitim kümesi) impurity önemi sırasıyla PageValues 0,8050, BounceRates 0,0766, Month_Nov 0,0452. Permütasyon öneminde (F1, 0,5 eşiği, 10 tekrar) PageValues karıştırılınca F1 ortalama 0,5053 düşüyor; sonra BounceRates 0,0537 ve Month 0,0446 geliyor. Ağacın kök bölünmesi `PageValues <= 0,945`; ardından BounceRates, ikinci bir PageValues eşiği (14,798) ve Kasım ayı geliyor. Model, \"PageValues > 0\" kuralının biraz rafine edilmiş hali gibi çalışıyor.")
    sekil(belge, "ozellik_onemi.png", "Final Karar Ağacı: impurity tabanlı önem ve permütasyon önemi, ilk 10 özellik (eğitim kümesi).", 14.0)

    # 7
    belge.add_heading("7. Nihai test sonucu", level=1)
    paragraf(belge, "Test kümesine yalnızca bir kez, final model ve eşik sabitlendikten sonra dokunuldu.")
    tablo(belge, ["Model (test kümesi)", "Accuracy", "Precision", "Recall", "F1", "PR-AUC"], [
        ["Final: Karar Ağacı (eşik 0,3333)", "0,8984", "0,6658", "0,7042", "0,6845", "0,6660"],
        ["Kural: PageValues>0", "—", "0,5709", "0,8115", "0,6703", "—"],
        ["Dummy (en sık sınıf)", "0,8435", "0", "0", "0", "—"],
    ], [5.6, 2.0, 2.0, 2.0, 1.9, 2.0])
    paragraf(belge, "Final modelin karışıklık matrisi: TN 1.924, FP 135, FN 113, TP 269.")
    paragraf(belge, "**Yorum:** Model, kuralı F1'de yalnızca 0,0142 farkla geçiyor: precision'ı daha yüksek, recall'u daha düşük. Fark küçük. Satın alanları kaçırmamak öncelikse basit kural daha yüksek recall veriyor.")
    paragraf(belge, "**Güven aralıkları:** Test tahminleri 2000 kez yerine koyarak yeniden örneklendi (bootstrap; model ve eşik sabit). %95 aralıklar: F1 [0,6458; 0,7204], Recall [0,6562; 0,7487], Precision [0,6205; 0,7114]. Final model F1 − kural F1 farkının aralığı [−0,0108; 0,0387] ve 0'ı içeriyor: bu test kümesiyle modelin kuraldan daha iyi olduğu istatistiksel olarak ayırt edilemiyor (örneklemelerin %87,2'sinde model önde).")
    sekil(belge, "final_test_cm.png", "Final modelin test kümesindeki karışıklık matrisi (eşik 0,3333).", 10.0)

    # 8
    belge.add_heading("8. Model ve API", level=1)
    madde(belge, "`models/satin_alma_modeli.joblib`: ön işleme dahil tüm Pipeline. `models/model_bilgisi.json`: hiperparametreler, eşik, sürümler ve test metrikleri.")
    madde(belge, "FastAPI uç noktaları: `GET /saglik` ve `POST /tahmin`. Tahmin uç noktası 17 özelliği doğrular; satın alma olasılığı, tahmin, eşik, Türkçe mesaj ve uyarı döner. Geçersiz girdi 422, model yoksa 503 döner. Çalıştırma: `uvicorn src.api:app --reload`.")
    madde(belge, "Gerçek örnek yanıt: veri kümesinin ilk satırı için satın alma olasılığı 0,0191, tahmin false.")
    madde(belge, "API çalışırken `http://127.0.0.1:8000/` adresinde Türkçe, tek sayfalık bir web arayüzü açılır; `/docs` teknik API belgesidir.")
    madde(belge, "22 pytest testi ağ bağlantısı olmadan çalışır.")

    # 9
    belge.add_heading("9. Sınırlamalar", level=1)
    madde(belge, "Sonuçlar tek bir eğitim/test bölmesine dayanıyor. Testte 382 pozitif var. Bootstrap aralıkları testte F1'in yaklaşık ±0,04 oynayabileceğini gösteriyor ve model–kural farkı 0'dan ayırt edilemiyor. Bu aralıklar yalnızca test örnekleminin belirsizliğini içeriyor, eğitim kümesinin değişmesinden geleni içermiyor.")
    madde(belge, "Eşik, eğitim OOF tahminlerinden F1'i en büyütecek şekilde seçildi; farklı bir iş hedefi farklı bir eşik ister.")
    madde(belge, "En iyi CV skorları, seçim yanlılığı nedeniyle iyimser.")
    madde(belge, "Veri, 2018'de UCI'a bağışlanmış tek bir e-ticaret sitesine ait ve Ocak/Nisan ayları yok (API bu ayları reddeder). Modelin başka sitelere genellenebilirliği test edilmedi.")
    madde(belge, "Tekrar eden 125 satırın kaldırılması gerçek dağılımı bir miktar değiştirmiş olabilir.")

    # 10
    belge.add_heading("10. Teslim paketi ve yeniden üretme", level=1)
    p = belge.add_paragraph()
    p.add_run("Repo: ").bold = True
    yer = p.add_run("[Repo bağlantısı / erişim bilgisi]")
    yer.font.highlight_color = WD_COLOR_INDEX.YELLOW
    madde(belge, "Dosyalar: `notebooks/proje.ipynb`, `models/`, `src/api.py`, `tests/`, `README.md`.")
    madde(belge, "Çalıştırma (README'deki gibi): `python -m venv .venv`, `pip install -r requirements.txt`, `jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 notebooks/proje.ipynb`, `pytest`, `uvicorn src.api:app --reload`.")


def main() -> None:
    belge = belge_hazirla()
    kapak(belge)
    icerik(belge)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    belge.save(CIKTI)
    print(f"Kaydedildi: {CIKTI.relative_to(KOK).as_posix()}")


if __name__ == "__main__":
    main()
