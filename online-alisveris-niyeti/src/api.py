"""Satın alma niyeti tahmin API'si (FastAPI).

Çalıştırma (repo kökünden):
    uvicorn src.api:app --reload

Model dosyaları varsayılan olarak repo kökündeki models/ klasöründen okunur;
MODEL_DIZINI ortam değişkeniyle başka bir klasör verilebilir.
"""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.ayarlar import OZELLIKLER

MODEL_DOSYASI = "satin_alma_modeli.joblib"
BILGI_DOSYASI = "model_bilgisi.json"
ARAYUZ_DOSYASI = Path(__file__).resolve().parent / "arayuz" / "index.html"
UYARI = (
    "Bu tahmin büyük ölçüde PageValues değerine dayanır ve kesin bir sonuç değildir; "
    "yalnızca bir olasılık tahminidir."
)

Ay = Literal["Feb", "Mar", "May", "June", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ZiyaretciTuru = Literal["Returning_Visitor", "New_Visitor", "Other"]


class UTF8JSONResponse(JSONResponse):
    """JSON yanıtı; charset açıkça belirtilir (ör. Windows PowerShell 5.1 Türkçe karakterleri doğru çözsün)."""

    media_type = "application/json; charset=utf-8"


def model_dizini() -> Path:
    ortam = os.environ.get("MODEL_DIZINI")
    return Path(ortam) if ortam else Path(__file__).resolve().parents[1] / "models"


class OturumGirdisi(BaseModel):
    """Bir e-ticaret oturumunun 17 özelliği (UCI Online Shoppers veri kümesi sütunları)."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "Administrative": 0, "Administrative_Duration": 0.0,
                    "Informational": 0, "Informational_Duration": 0.0,
                    "ProductRelated": 1, "ProductRelated_Duration": 0.0,
                    "BounceRates": 0.2, "ExitRates": 0.2, "PageValues": 0.0, "SpecialDay": 0.0,
                    "Month": "Feb", "OperatingSystems": 1, "Browser": 1, "Region": 1,
                    "TrafficType": 1, "VisitorType": "Returning_Visitor", "Weekend": False,
                }
            ]
        },
    )

    Administrative: int = Field(ge=0, description="Oturumda ziyaret edilen yönetimsel (hesap vb.) sayfa sayısı; tam sayı, ≥ 0.")
    Administrative_Duration: float = Field(ge=0, description="Yönetimsel sayfalarda geçirilen toplam süre; ≥ 0.")
    Informational: int = Field(ge=0, description="Ziyaret edilen bilgi sayfası sayısı; tam sayı, ≥ 0.")
    Informational_Duration: float = Field(ge=0, description="Bilgi sayfalarında geçirilen toplam süre; ≥ 0.")
    ProductRelated: int = Field(ge=0, description="Ziyaret edilen ürün sayfası sayısı; tam sayı, ≥ 0.")
    ProductRelated_Duration: float = Field(ge=0, description="Ürün sayfalarında geçirilen toplam süre; ≥ 0.")
    BounceRates: float = Field(ge=0, le=1, description="Google Analytics hemen çıkma oranı; 0 ile 1 arası.")
    ExitRates: float = Field(ge=0, le=1, description="Google Analytics çıkış oranı; 0 ile 1 arası.")
    PageValues: float = Field(ge=0, description="Ziyaret edilen sayfaların ortalama sayfa değeri; ≥ 0.")
    SpecialDay: float = Field(ge=0, le=1, description="Özel bir güne yakınlık; 0 ile 1 arası.")
    Month: Ay = Field(description="Ay. Yalnızca eğitimde görülen değerler: Feb, Mar, May, June, Jul, Aug, Sep, Oct, Nov, Dec (Jan ve Apr desteklenmez).")
    OperatingSystems: int = Field(ge=1, description="İşletim sistemi kodu; tam sayı, ≥ 1.")
    Browser: int = Field(ge=1, description="Tarayıcı kodu; tam sayı, ≥ 1.")
    Region: int = Field(ge=1, description="Bölge kodu; tam sayı, ≥ 1.")
    TrafficType: int = Field(ge=1, description="Trafik türü kodu; tam sayı, ≥ 1.")
    VisitorType: ZiyaretciTuru = Field(description="Ziyaretçi türü: Returning_Visitor, New_Visitor veya Other.")
    Weekend: bool = Field(description="Ziyaret hafta sonu mu? true / false.")


class TahminYaniti(BaseModel):
    satin_alma_olasiligi: float = Field(description="Modelin satın alma olasılığı (0–1, 4 ondalık).")
    satin_alma_tahmini: bool = Field(description="Olasılık ≥ eşik ise true.")
    esik: float = Field(description="Modelin karar eşiği.")
    mesaj: str
    uyari: str


class SaglikYaniti(BaseModel):
    durum: str
    model_yuklu: bool
    model_adi: str | None
    esik: float | None


@asynccontextmanager
async def lifespan(app: FastAPI):
    dizin = model_dizini()
    app.state.model = None
    app.state.bilgi = None
    model_yolu = dizin / MODEL_DOSYASI
    bilgi_yolu = dizin / BILGI_DOSYASI
    if model_yolu.is_file() and bilgi_yolu.is_file():
        app.state.model = joblib.load(model_yolu)
        app.state.bilgi = json.loads(bilgi_yolu.read_text(encoding="utf-8"))
    yield
    app.state.model = None
    app.state.bilgi = None


app = FastAPI(
    title="Online Alışveriş Niyeti: Satın Alma Tahmini",
    description="Bir e-ticaret oturumunun satın alma ile sonuçlanma olasılığını tahmin eder.",
    version="1.0.0",
    lifespan=lifespan,
    default_response_class=UTF8JSONResponse,
)


@app.exception_handler(StarletteHTTPException)
async def http_hatasi(request: Request, hata: StarletteHTTPException) -> JSONResponse:
    return UTF8JSONResponse(status_code=hata.status_code, content={"detail": hata.detail},
                            headers=getattr(hata, "headers", None))


@app.exception_handler(RequestValidationError)
async def dogrulama_hatasi(request: Request, hata: RequestValidationError) -> JSONResponse:
    return UTF8JSONResponse(
        status_code=422,
        content={
            "mesaj": "Geçersiz girdi: alanları ve izin verilen aralıkları kontrol edin (ayrıntılar 'detail' içinde, açıklamalar /docs sayfasında).",
            "detail": jsonable_encoder(hata.errors()),
        },
    )


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def arayuz() -> HTMLResponse:
    """Türkçe web arayüzü (tek sayfa, dış kaynak kullanmaz)."""
    return HTMLResponse(ARAYUZ_DOSYASI.read_text(encoding="utf-8"),
                        media_type="text/html; charset=utf-8")


@app.get("/saglik", response_model=SaglikYaniti)
def saglik(request: Request) -> SaglikYaniti:
    bilgi = request.app.state.bilgi
    yuklu = request.app.state.model is not None
    return SaglikYaniti(
        durum="hazır" if yuklu else "model yüklenmedi",
        model_yuklu=yuklu,
        model_adi=bilgi["model_adi"] if bilgi else None,
        esik=bilgi["karar_esigi"] if bilgi else None,
    )


@app.post("/tahmin", response_model=TahminYaniti)
def tahmin(girdi: OturumGirdisi, request: Request) -> TahminYaniti:
    model = request.app.state.model
    bilgi = request.app.state.bilgi
    if model is None or bilgi is None:
        raise HTTPException(
            status_code=503,
            detail="Model dosyası bulunamadı veya yüklenemedi; önce notebook'un 9. bölümüyle modeli kaydedin.",
        )

    satir = girdi.model_dump()
    satir["Weekend"] = int(satir["Weekend"])  # eğitimde Weekend 0/1 tamsayıydı
    X = pd.DataFrame([satir], columns=OZELLIKLER)

    olasilik = float(model.predict_proba(X)[0, 1])
    esik = float(bilgi["karar_esigi"])
    satin_alir = olasilik >= esik
    mesaj = (
        f"Satın alma olasılığı %{olasilik * 100:.1f}. "
        + ("Model bu oturumun satın alma ile sonuçlanacağını tahmin ediyor."
           if satin_alir else "Model bu oturumun satın alma ile sonuçlanmayacağını tahmin ediyor.")
    )
    return TahminYaniti(
        satin_alma_olasiligi=round(olasilik, 4),
        satin_alma_tahmini=satin_alir,
        esik=esik,
        mesaj=mesaj,
        uyari=UYARI,
    )
