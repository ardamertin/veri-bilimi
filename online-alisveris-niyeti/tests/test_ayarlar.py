"""src/ayarlar.py içindeki sütun listelerinin CSV başlığıyla tutarlılığı.

Yalnızca repodaki CSV'nin başlık satırını okur; ağ gerektirmez.
"""

import csv
from pathlib import Path

from src import ayarlar

CSV = Path(__file__).resolve().parent.parent / "data" / "raw" / "online_shoppers_intention.csv"


def _baslik() -> list[str]:
    with CSV.open(newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


def test_listeler_arasinda_cakisma_yok():
    tum = ayarlar.SAYISAL + ayarlar.KATEGORIK + ayarlar.IKILI
    assert len(tum) == len(set(tum))


def test_ozellikler_csv_ile_birebir_ortusur():
    baslik = _baslik()
    ozellikler_csv = [s for s in baslik if s != ayarlar.HEDEF]
    tum = set(ayarlar.SAYISAL) | set(ayarlar.KATEGORIK) | set(ayarlar.IKILI)
    assert len(ozellikler_csv) == 17
    assert tum == set(ozellikler_csv)


def test_hedef_csv_de_var_ve_ozellik_degil():
    assert ayarlar.HEDEF in _baslik()
    assert ayarlar.HEDEF not in ayarlar.OZELLIKLER
