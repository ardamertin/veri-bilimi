"""Proje genelinde kullanılan sabitler ve sütun grupları."""

RANDOM_STATE = 42
TEST_ORANI = 0.2
HEDEF = "Revenue"

# Sürekli/sayım türü sayısal özellikler.
SAYISAL = [
    "Administrative",
    "Administrative_Duration",
    "Informational",
    "Informational_Duration",
    "ProductRelated",
    "ProductRelated_Duration",
    "BounceRates",
    "ExitRates",
    "PageValues",
    "SpecialDay",
]

# Kategorik özellikler.
# OperatingSystems, Browser, Region ve TrafficType CSV'de tam sayı olarak
# görünür, ancak bunlar yalnızca kategori KODLARIDIR: sayılar arasında sıra ya da
# uzaklık anlamı yoktur (ör. Browser=4, Browser=2'nin "iki katı" değildir).
# Bu yüzden sayısal değil, nominal kategorik olarak ele alınırlar.
KATEGORIK = [
    "Month",
    "OperatingSystems",
    "Browser",
    "Region",
    "TrafficType",
    "VisitorType",
]

# İki değerli (True/False) özellikler.
IKILI = ["Weekend"]

OZELLIKLER = SAYISAL + KATEGORIK + IKILI
