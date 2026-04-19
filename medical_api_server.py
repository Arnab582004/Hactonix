from datetime import datetime
from threading import Lock
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from medical_ai_report import build_report



class DevicePatientInfo(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    age: int = Field(..., ge=0)
    sex: Optional[str] = "unknown"


class BiomarkerInput(BaseModel):
    spo2: Optional[float] = None
    heartRate: Optional[float] = None
    perfusionIndex: Optional[float] = None
    signalQuality: Optional[float] = None
    sdnn: Optional[float] = None
    rmssd: Optional[float] = None
    hemoglobin: float = Field(..., gt=0)
    bilirubin: float = Field(..., ge=0)
    systolicBP: Optional[float] = None
    diastolicBP: Optional[float] = None
    pulseRate: Optional[float] = None
    respirationRate: Optional[float] = None


class ExchangeRequest(BaseModel):
    deviceName: Optional[str] = None
    patient: DevicePatientInfo
    timestamp: Optional[str] = None
    biomarkers: BiomarkerInput


class ExchangeResponse(BaseModel):
    request_id: str
    status: str
    website_message: str
    full_clinical_text: str
    source_data: Dict[str, Any]
    medical_report: Dict[str, Any]


class ExchangeRecord(BaseModel):
    request_id: str
    created_at: str
    input_json: Dict[str, Any]
    output_json: Dict[str, Any]


class ReportResponse(BaseModel):
    request_id: str
    status: str
    website_message: str
    full_clinical_text: str
    source_data: Dict[str, Any]
    medical_report: Dict[str, Any]


app = FastAPI(
    title="Medical Communication API",
    description="Local API to receive a device JSON and return a medical report JSON.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

exchanges: Dict[str, ExchangeRecord] = {}
exchange_lock = Lock()


def _range_status(value: Optional[float], low: float, high: float) -> str:
    if value is None:
        return "unknown"
    if low <= value <= high:
        return "normal"
    return "borderline"


def _range_interpretation(parameter: str, value: Optional[float], status: str, low: float, high: float, units: str) -> str:
    if value is None:
        return f"{parameter} was not provided."
    if status == "normal":
        return f"Within expected range ({low}-{high} {units})."
    return f"Outside expected range ({low}-{high} {units}); clinical follow-up recommended."


def _build_standard_medical_report(payload: ExchangeRequest, report: Dict[str, Any]) -> Dict[str, Any]:
    biomarkers = payload.biomarkers
    hb = float(biomarkers.hemoglobin)
    bilirubin = float(biomarkers.bilirubin)
    spo2 = biomarkers.spo2
    heart_rate = biomarkers.heartRate
    perfusion_index = biomarkers.perfusionIndex
    signal_quality = biomarkers.signalQuality
    sdnn = biomarkers.sdnn
    rmssd = biomarkers.rmssd

    hb_low = float(report["normal_ranges"]["haemoglobin"]["low"])
    hb_high = float(report["normal_ranges"]["haemoglobin"]["high"])
    bili_low = float(report["normal_ranges"]["bilirubin"]["low"])
    bili_high = float(report["normal_ranges"]["bilirubin"]["high"])

    spo2_status = _range_status(spo2, 95.0, 100.0)
    hb_status = _range_status(hb, hb_low, hb_high)
    bili_status = _range_status(bilirubin, bili_low, bili_high)

    risk = str(report["health_evaluation"]["overall_risk_level"]).lower()
    risk_to_score = {"low": 8.8, "moderate": 7.2, "high": 5.8}
    health_score = risk_to_score.get(risk, 7.0)

    heart_rate_status = _range_status(heart_rate, 60.0, 100.0)
    perfusion_index_status = _range_status(perfusion_index, 0.2, 20.0)
    signal_quality_status = _range_status(signal_quality, 70.0, 100.0)
    sdnn_status = _range_status(sdnn, 50.0, 200.0)
    rmssd_status = _range_status(rmssd, 20.0, 120.0)

    findings: List[Dict[str, str]] = [
        {
            "parameter": "SPO2",
            "value": f"{spo2:.2f}%" if spo2 is not None else "N/A",
            "status": spo2_status,
            "interpretation": _range_interpretation("SPO2", spo2, spo2_status, 95.0, 100.0, "%"),
        },
        {
            "parameter": "HEART_RATE",
            "value": f"{heart_rate:.2f} bpm" if heart_rate is not None else "N/A",
            "status": heart_rate_status,
            "interpretation": _range_interpretation("HEART_RATE", heart_rate, heart_rate_status, 60.0, 100.0, "bpm"),
        },
        {
            "parameter": "PERFUSION_INDEX",
            "value": f"{perfusion_index:.2f}" if perfusion_index is not None else "N/A",
            "status": perfusion_index_status,
            "interpretation": _range_interpretation(
                "PERFUSION_INDEX", perfusion_index, perfusion_index_status, 0.2, 20.0, ""
            ),
        },
        {
            "parameter": "SIGNAL_QUALITY",
            "value": f"{signal_quality:.0f}" if signal_quality is not None else "N/A",
            "status": signal_quality_status,
            "interpretation": _range_interpretation(
                "SIGNAL_QUALITY", signal_quality, signal_quality_status, 70.0, 100.0, "score"
            ),
        },
        {
            "parameter": "SDNN",
            "value": f"{sdnn:.2f} ms" if sdnn is not None else "N/A",
            "status": sdnn_status,
            "interpretation": _range_interpretation("SDNN", sdnn, sdnn_status, 50.0, 200.0, "ms"),
        },
        {
            "parameter": "RMSSD",
            "value": f"{rmssd:.2f} ms" if rmssd is not None else "N/A",
            "status": rmssd_status,
            "interpretation": _range_interpretation("RMSSD", rmssd, rmssd_status, 20.0, 120.0, "ms"),
        },
        {
            "parameter": "HEMOGLOBIN",
            "value": f"{hb:.2f} g/dL",
            "status": hb_status,
            "interpretation": _range_interpretation("HEMOGLOBIN", hb, hb_status, hb_low, hb_high, "g/dL"),
        },
        {
            "parameter": "BILIRUBIN",
            "value": f"{bilirubin:.2f} mg/dL",
            "status": bili_status,
            "interpretation": _range_interpretation("BILIRUBIN", bilirubin, bili_status, bili_low, bili_high, "mg/dL"),
        },
    ]

    warnings: List[str] = []
    if risk == "high":
        warnings.append("High-risk pattern detected; prompt medical review is advised.")
    if signal_quality_status != "normal":
        warnings.append("Signal quality is low; sensor contact and measurement conditions should be checked.")
    if hb_status != "normal":
        warnings.append("Haemoglobin is outside expected range.")
    if bili_status != "normal":
        warnings.append("Bilirubin is outside expected range.")

    recommendations = list(report.get("recommendations", []))

    return {
        "healthScore": round(health_score, 1),
        "summary": report.get("health_evaluation", {}).get("interpretation", "Clinical review recommended."),
        "findings": findings,
        "recommendations": recommendations,
        "warnings": warnings,
        "disclaimer": "AI-assisted screening interpretation only. Not a diagnosis.",
    }


@app.get("/")
def root():
    return {
        "service": "Medical Communication API",
        "status": "running",
        "endpoints": [
            "POST /api/v1/report",
            "POST /api/v1/exchange",
            "GET /api/v1/exchange/{request_id}",
        ],
        "how_it_works": "Send JSON to POST /api/v1/report or POST /api/v1/exchange and the server returns the generated medical report JSON in the same response.",
    }


def _build_report_response(payload: ExchangeRequest) -> ReportResponse:
    request_id = str(uuid4())
    source_data = payload.dict()

    report_payload = {
        "haemoglobin": payload.biomarkers.hemoglobin,
        "bilirubin": payload.biomarkers.bilirubin,
        "age": payload.patient.age,
        "sex": payload.patient.sex,
    }
    report = build_report(report_payload)
    medical_report = _build_standard_medical_report(payload, report)

    response_body = {
        "request_id": request_id,
        "status": "completed",
        "website_message": "Report generated successfully.",
        "full_clinical_text": report["full_clinical_text"],
        "source_data": source_data,
        "medical_report": medical_report,
    }

    record = ExchangeRecord(
        request_id=request_id,
        created_at=datetime.utcnow().isoformat() + "Z",
        input_json=source_data,
        output_json=response_body,
    )

    with exchange_lock:
        exchanges[request_id] = record

    return ReportResponse(**response_body)


@app.post("/api/v1/report", response_model=ReportResponse)
def create_report(payload: ExchangeRequest):
    return _build_report_response(payload)


@app.post("/api/v1/exchange", response_model=ReportResponse)
def create_exchange(payload: ExchangeRequest):
    return _build_report_response(payload)


@app.get("/api/v1/exchange/{request_id}", response_model=ExchangeRecord)
def get_exchange(request_id: str):
    with exchange_lock:
        record = exchanges.get(request_id)

    if record is None:
        raise HTTPException(status_code=404, detail="request_id not found")

    return record
