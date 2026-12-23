"""Web arayüzü (GET /) testleri."""

from fastapi.testclient import TestClient

from src.api import app
from src.ayarlar import OZELLIKLER


def test_arayuz_sayfasi_doner():
    with TestClient(app) as istemci:
        yanit = istemci.get("/")
    assert yanit.status_code == 200
    assert yanit.headers["content-type"].startswith("text/html")
    assert "charset=utf-8" in yanit.headers["content-type"].lower()
    metin = yanit.text
    assert "<html" in metin.lower()
    assert "Tahmin et" in metin
    assert "Online Alışveriş Niyeti: Satın Alma Tahmini" in metin
    eksik = [alan for alan in OZELLIKLER if f'id="{alan}"' not in metin]
    assert not eksik, f"Sayfada bulunmayan alanlar: {eksik}"
    assert len(OZELLIKLER) == 17


def test_arayuz_dis_kaynak_kullanmaz():
    with TestClient(app) as istemci:
        metin = istemci.get("/").text
    assert "http://" not in metin and "https://" not in metin
