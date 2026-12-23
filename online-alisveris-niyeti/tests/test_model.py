"""Kayıtlı model dosyası ve model_bilgisi.json için testler (ağ gerektirmez)."""

import json
from pathlib import Path

import joblib
import pandas as pd
import pytest
import sklearn

from src.ayarlar import IKILI, OZELLIKLER

KOK = Path(__file__).resolve().parents[1]
MODEL_YOLU = KOK / "models" / "satin_alma_modeli.joblib"
BILGI_YOLU = KOK / "models" / "model_bilgisi.json"
CSV = KOK / "data" / "raw" / "online_shoppers_intention.csv"


@pytest.fixture(scope="module")
def model():
    return joblib.load(MODEL_YOLU)


@pytest.fixture(scope="module")
def bilgi():
    return json.loads(BILGI_YOLU.read_text(encoding="utf-8"))


def test_model_ve_json_yuklenir(model, bilgi):
    assert hasattr(model, "predict_proba")
    assert isinstance(bilgi, dict)
    assert 0 < bilgi["karar_esigi"] < 1


def test_json_ozellik_listesi_ayarlar_ile_ayni(bilgi):
    assert bilgi["ozellikler"] == OZELLIKLER


def test_json_sklearn_surumu_kurulu_surumle_ayni(bilgi):
    assert bilgi["surumler"]["scikit-learn"] == sklearn.__version__


def test_model_csv_satiri_icin_gecerli_olasilik_doner(model):
    satir = pd.read_csv(CSV, nrows=1)[OZELLIKLER]
    for c in IKILI:
        satir[c] = satir[c].astype(int)
    olasilik = model.predict_proba(satir)
    assert olasilik.shape == (1, 2)
    assert 0.0 <= olasilik[0, 1] <= 1.0
