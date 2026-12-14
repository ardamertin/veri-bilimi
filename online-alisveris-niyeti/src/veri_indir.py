"""UCI Online Shoppers Purchasing Intention veri kümesini indirir.

Resmi zip dosyasını UCI'dan indirir, içindeki CSV'yi
data/raw/online_shoppers_intention.csv olarak çıkarır ve SHA256 özetini yazdırır.
Yalnızca standart kütüphane kullanır.

Kullanım (repo kökünden):
    python src/veri_indir.py
"""

import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

URL = (
    "https://archive.ics.uci.edu/static/public/468/"
    "online+shoppers+purchasing+intention+dataset.zip"
)
CSV_ADI = "online_shoppers_intention.csv"
HEDEF = Path(__file__).resolve().parent.parent / "data" / "raw" / CSV_ADI


def sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with yol.open("rb") as f:
        for parca in iter(lambda: f.read(1 << 16), b""):
            h.update(parca)
    return h.hexdigest()


def main() -> int:
    print(f"İndiriliyor: {URL}")
    try:
        with urllib.request.urlopen(URL, timeout=60) as yanit:
            veri = yanit.read()
    except Exception as hata:  # ağ/HTTP hataları
        print(f"HATA: indirme başarısız: {hata}", file=sys.stderr)
        return 1
    print(f"İndirilen zip boyutu: {len(veri)} bayt")

    with zipfile.ZipFile(io.BytesIO(veri)) as zf:
        adaylar = [n for n in zf.namelist() if Path(n).name == CSV_ADI]
        if not adaylar:
            print(f"HATA: zip içinde {CSV_ADI} yok: {zf.namelist()}", file=sys.stderr)
            return 1
        HEDEF.parent.mkdir(parents=True, exist_ok=True)
        HEDEF.write_bytes(zf.read(adaylar[0]))

    print(f"Kaydedildi: {HEDEF}")
    print(f"SHA256: {sha256(HEDEF)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
