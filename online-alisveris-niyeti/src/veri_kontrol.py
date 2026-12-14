"""Ham CSV üzerinde ilk veri kontrollerini yapar ve sonuçları yazdırır.

Kullanım (repo kökünden, önce src/veri_indir.py çalıştırılmış olmalı):
    python src/veri_kontrol.py
"""

from pathlib import Path

import pandas as pd

CSV = Path(__file__).resolve().parent.parent / "data" / "raw" / "online_shoppers_intention.csv"
KATEGORIK = [
    "Month",
    "VisitorType",
    "Weekend",
    "OperatingSystems",
    "Browser",
    "Region",
    "TrafficType",
    "SpecialDay",
]


def baslik(metin: str) -> None:
    print(f"\n=== {metin} ===")


def main() -> None:
    df = pd.read_csv(CSV)

    baslik("Boyut")
    print(f"Satır: {df.shape[0]}, Sütun: {df.shape[1]}")

    baslik("Sütun tipleri")
    print(df.dtypes.to_string())

    baslik("Eksik değer sayısı (sütun başına)")
    print(df.isna().sum().to_string())
    print(f"Toplam eksik: {int(df.isna().sum().sum())}")

    baslik("Tekrar eden satır sayısı")
    print(int(df.duplicated().sum()))

    baslik("Revenue sınıf dağılımı")
    sayi = df["Revenue"].value_counts()
    yuzde = df["Revenue"].value_counts(normalize=True) * 100
    print(pd.DataFrame({"sayı": sayi, "%": yuzde.round(2)}).to_string())

    baslik("Sayısal sütunlar: min / max / negatif satır sayısı")
    sayisal = df.select_dtypes(include="number")
    ozet = pd.DataFrame(
        {
            "min": sayisal.min(),
            "max": sayisal.max(),
            "negatif_satır": (sayisal < 0).sum(),
        }
    )
    print(ozet.to_string())
    negatif = ozet[ozet["negatif_satır"] > 0]
    print("\nNegatif değer içeren sütunlar:")
    print(negatif["negatif_satır"].to_string() if len(negatif) else "(yok)")
    sure = [c for c in df.columns if c.endswith("_Duration")]
    print("\n*_Duration sütunlarında negatif satır sayısı:")
    for c in sure:
        print(f"  {c}: {int((df[c] < 0).sum())}")

    baslik("Kategorik sütunların benzersiz değerleri")
    for c in KATEGORIK:
        degerler = sorted(df[c].unique().tolist(), key=str)
        print(f"{c} ({len(degerler)}): {degerler}")


if __name__ == "__main__":
    main()
