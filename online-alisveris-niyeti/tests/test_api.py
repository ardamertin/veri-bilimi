"""src/api.py uç noktalarının sözleşme testleri (ağ gerektirmez; TestClient)."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api import app
from src.ayarlar import IKILI, OZELLIKLER

KOK = Path(__file__).resolve().parents[1]
CSV = KOK / "data" / "raw" / "online_shoppers_intention.csv"
MODEL_YOLU = KOK / "models" / "satin_alma_modeli.joblib"
ESIK = json.loads((KOK / "models" / "model_bilgisi.json").read_text(encoding="utf-8"))["karar_esigi"]


def csv_satiri(i: int = 0) -> dict:
    """CSV'deki i. satırı API istek gövdesine çevirir (Python yerel tipleriyle)."""
    satir = pd.read_csv(CSV, skiprows=range(1, i + 1), nrows=1)[OZELLIKLER].iloc[0]
    return json.loads(satir.to_json())


@pytest.fixture()
def istemci(monkeypatch):
    monkeypatch.delenv("MODEL_DIZINI", raising=False)
    with TestClient(app) as c:
        yield c


def test_saglik_200(istemci):
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["model_yuklu"] is True
    assert govde["esik"] == ESIK
    assert set(govde) == {"durum", "model_yuklu", "model_adi", "esik"}


def test_gecerli_istek_200_ve_tutarli_yanit(istemci):
    yanit = istemci.post("/tahmin", json=csv_satiri(0))
    assert yanit.status_code == 200
    govde = yanit.json()
    assert set(govde) == {"satin_alma_olasiligi", "satin_alma_tahmini", "esik", "mesaj", "uyari"}
    assert 0.0 <= govde["satin_alma_olasiligi"] <= 1.0
    assert govde["satin_alma_olasiligi"] == round(govde["satin_alma_olasiligi"], 4)
    assert isinstance(govde["satin_alma_tahmini"], bool)
    assert govde["esik"] == ESIK
    assert govde["mesaj"] and govde["uyari"]


@pytest.mark.parametrize("i", [0, 1, 100])
def test_api_olasiligi_pipeline_ile_ayni(istemci, i):
    girdi = csv_satiri(i)
    X = pd.DataFrame([girdi], columns=OZELLIKLER)
    for c in IKILI:
        X[c] = X[c].astype(int)
    beklenen = joblib.load(MODEL_YOLU).predict_proba(X)[0, 1]

    govde = istemci.post("/tahmin", json=girdi).json()
    assert np.isclose(govde["satin_alma_olasiligi"], beklenen, atol=5e-5)
    assert govde["satin_alma_tahmini"] == bool(beklenen >= ESIK)


@pytest.mark.parametrize(
    "alan, deger",
    [
        ("ProductRelated_Duration", -1.0),   # negatif süre
        ("BounceRates", 1.5),                # oran > 1
        ("Month", "Jan"),                    # eğitimde görülmeyen ay
        ("VisitorType", "Bot"),              # bilinmeyen ziyaretçi türü
        ("Administrative", "abc"),           # yanlış tip
        ("Browser", 0),                      # kod < 1
    ],
)
def test_gecersiz_girdi_422(istemci, alan, deger):
    girdi = csv_satiri(0)
    girdi[alan] = deger
    yanit = istemci.post("/tahmin", json=girdi)
    assert yanit.status_code == 422
    govde = yanit.json()
    assert "mesaj" in govde
    assert any(alan in hata["loc"] for hata in govde["detail"])


def test_eksik_alan_422(istemci):
    girdi = csv_satiri(0)
    del girdi["PageValues"]
    yanit = istemci.post("/tahmin", json=girdi)
    assert yanit.status_code == 422
    assert any("PageValues" in hata["loc"] for hata in yanit.json()["detail"])


def test_model_yokken_503(monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_DIZINI", str(tmp_path))
    with TestClient(app) as c:
        assert c.get("/saglik").json()["model_yuklu"] is False
        yanit = c.post("/tahmin", json=csv_satiri(0))
    assert yanit.status_code == 503
    assert "Model" in yanit.json()["detail"]
