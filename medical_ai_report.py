import argparse
import json
from pathlib import Path

import numpy as np
from joblib import load

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"


def hb_range_by_sex(sex: str):
    sex = (sex or "").strip().lower()
    if sex in {"m", "male"}:
        return 13.5, 17.5
    if sex in {"f", "female"}:
        return 12.0, 15.5
    return 12.0, 16.0


def bilirubin_range():
    return 0.1, 1.2


def yes_no_label(binary_pred: int):
    return "Yes" if int(binary_pred) == 1 else "No"


def risk_label(prob_yes: float):
    if prob_yes >= 0.8:
        return "High"
    if prob_yes >= 0.5:
        return "Moderate"
    return "Low"


def build_website_message(anemia_yes: bool, jaundice_yes: bool, anemia_prob_yes: float, jaundice_prob_yes: float):
    anemia_risk = risk_label(anemia_prob_yes)
    jaundice_risk = risk_label(jaundice_prob_yes)

    if anemia_yes and jaundice_yes:
        overall = "Anemia and jaundice risk detected."
    elif anemia_yes:
        overall = "Anemia risk detected."
    elif jaundice_yes:
        overall = "Jaundice risk detected."
    else:
        overall = "No major anemia or jaundice risk detected."

    return (
        f"{overall} "
        f"Anemia risk level: {anemia_risk} ({anemia_prob_yes * 100:.1f}%). "
        f"Jaundice risk level: {jaundice_risk} ({jaundice_prob_yes * 100:.1f}%). "
        "Please consult a qualified doctor for confirmation."
    )


def evaluate_overall_risk(anemia_prob_yes: float, jaundice_prob_yes: float):
    max_prob = max(anemia_prob_yes, jaundice_prob_yes)
    if max_prob >= 0.8:
        return "High"
    if max_prob >= 0.5:
        return "Moderate"
    return "Low"


def build_recommendations(
    hb_abnormal: bool,
    bili_abnormal: bool,
    anemia_pred: int,
    jaundice_pred: int,
    overall_risk: str,
):
    recommendations = []

    if anemia_pred == 1 or hb_abnormal:
        recommendations.append(
            "Arrange a CBC, serum ferritin, and peripheral smear review to investigate anemia causes."
        )
        recommendations.append(
            "Increase intake of iron-rich foods (leafy greens, legumes, lean meats) and discuss iron/B12 supplementation with a clinician."
        )

    if jaundice_pred == 1 or bili_abnormal:
        recommendations.append(
            "Arrange liver function tests (total/direct bilirubin, AST, ALT, ALP, GGT) and clinical examination."
        )
        recommendations.append(
            "Avoid alcohol and non-essential hepatotoxic medicines until reviewed by a doctor."
        )

    if overall_risk == "High":
        recommendations.append(
            "Seek in-person medical consultation within 24-48 hours or sooner if symptoms worsen."
        )
    elif overall_risk == "Moderate":
        recommendations.append("Schedule a doctor visit within the next few days for confirmation tests.")
    else:
        recommendations.append("Continue routine health monitoring and repeat tests if symptoms appear.")

    recommendations.append(
        "Urgent care is needed if there is severe weakness, chest pain, breathlessness, confusion, yellow eyes with fever, or dark urine."
    )

    return recommendations


def build_clinical_report_text(report: dict):
    patient = report["input"]
    preds = report["model_predictions"]
    ranges = report["normal_ranges"]
    flags = report["abnormality_flags"]

    hb = patient["haemoglobin"]
    bilirubin = patient["bilirubin"]
    age = patient.get("age", "unknown")
    sex = patient.get("sex", "unknown")

    anemia_prob = preds["anemia"]["probability_yes"] * 100
    jaundice_prob = preds["jaundice"]["probability_yes"] * 100

    hb_sentence = (
        f"The haemoglobin level is {hb} g/dL, which is below the expected range of "
        f"{ranges['haemoglobin']['low']}-{ranges['haemoglobin']['high']} g/dL."
        if flags["haemoglobin_abnormal"]
        else f"The haemoglobin level is {hb} g/dL, which is within the expected range of {ranges['haemoglobin']['low']}-{ranges['haemoglobin']['high']} g/dL."
    )

    bili_sentence = (
        f"The total bilirubin level is {bilirubin} mg/dL, which is above the expected range of "
        f"{ranges['bilirubin']['low']}-{ranges['bilirubin']['high']} mg/dL."
        if flags["bilirubin_abnormal"]
        else f"The total bilirubin level is {bilirubin} mg/dL, which is within the expected range of {ranges['bilirubin']['low']}-{ranges['bilirubin']['high']} mg/dL."
    )

    anemia_sentence = (
        f"The findings are consistent with anemia, with a confidence of {anemia_prob:.1f} percent."
        if preds["anemia"]["predicted"] == "Yes"
        else f"The findings do not strongly support anemia, with a confidence of {anemia_prob:.1f} percent."
    )

    jaundice_sentence = (
        f"The findings are consistent with jaundice, with a confidence of {jaundice_prob:.1f} percent."
        if preds["jaundice"]["predicted"] == "Yes"
        else f"The findings do not strongly support jaundice, with a confidence of {jaundice_prob:.1f} percent."
    )

    if report["health_evaluation"]["overall_risk_level"] == "High":
        evaluation_sentence = (
            "Overall, the findings indicate a high clinical risk and the patient should be reviewed by a doctor as soon as possible."
        )
    elif report["health_evaluation"]["overall_risk_level"] == "Moderate":
        evaluation_sentence = (
            "Overall, the findings indicate a moderate clinical risk and follow-up testing with a doctor is advised soon."
        )
    else:
        evaluation_sentence = (
            "Overall, the findings indicate a low immediate clinical risk, but routine monitoring is still advised."
        )

    prescription_text = " ".join(report["recommendations"])

    return (
        f"Clinical note for a {age}-year-old {sex}. "
        f"{hb_sentence} {bili_sentence} {anemia_sentence} {jaundice_sentence} "
        f"{evaluation_sentence} {prescription_text}"
    )


def load_artifacts():
    anemia_artifact = load(MODEL_DIR / "anemia_model.joblib")
    jaundice_artifact = load(MODEL_DIR / "jaundice_model.joblib")
    return anemia_artifact, jaundice_artifact


def build_report(input_payload: dict):
    hb = float(input_payload["haemoglobin"])
    bilirubin = float(input_payload["bilirubin"])
    sex = str(input_payload.get("sex", "unknown"))
    age = input_payload.get("age", "unknown")

    anemia_artifact, jaundice_artifact = load_artifacts()

    hb_scaled = anemia_artifact["scaler"].transform(np.array([[hb]], dtype=float))
    bilirubin_scaled = jaundice_artifact["scaler"].transform(np.array([[bilirubin]], dtype=float))

    anemia_model = anemia_artifact["model"]
    jaundice_model = jaundice_artifact["model"]

    anemia_pred = int(anemia_model.predict(hb_scaled)[0])
    jaundice_pred = int(jaundice_model.predict(bilirubin_scaled)[0])

    anemia_prob_yes = float(anemia_model.predict_proba(hb_scaled)[0][1])
    jaundice_prob_yes = float(jaundice_model.predict_proba(bilirubin_scaled)[0][1])

    hb_low, hb_high = hb_range_by_sex(sex)
    bili_low, bili_high = bilirubin_range()

    hb_abnormal = hb < hb_low or hb > hb_high
    bili_abnormal = bilirubin < bili_low or bilirubin > bili_high
    overall_risk = evaluate_overall_risk(anemia_prob_yes, jaundice_prob_yes)

    summary_lines = []
    if hb_abnormal:
        summary_lines.append("Haemoglobin is outside the normal range.")
    else:
        summary_lines.append("Haemoglobin is within the normal range.")

    if bili_abnormal:
        summary_lines.append("Bilirubin is outside the normal range.")
    else:
        summary_lines.append("Bilirubin is within the normal range.")

    report = {
        "input": {
            "haemoglobin": hb,
            "bilirubin": bilirubin,
            "sex": sex,
            "age": age,
        },
        "normal_ranges": {
            "haemoglobin": {"low": hb_low, "high": hb_high, "units": "g/dL"},
            "bilirubin": {"low": bili_low, "high": bili_high, "units": "mg/dL"},
        },
        "abnormality_flags": {
            "haemoglobin_abnormal": hb_abnormal,
            "bilirubin_abnormal": bili_abnormal,
        },
        "model_predictions": {
            "anemia": {
                "predicted": yes_no_label(anemia_pred),
                "probability_yes": round(anemia_prob_yes, 4),
            },
            "jaundice": {
                "predicted": yes_no_label(jaundice_pred),
                "probability_yes": round(jaundice_prob_yes, 4),
            },
        },
        "health_evaluation": {
            "overall_risk_level": overall_risk,
            "interpretation": (
                "Screening result suggests increased clinical risk; early medical review is recommended."
                if overall_risk in {"High", "Moderate"}
                else "Screening result suggests low immediate risk based on the provided values."
            ),
        },
        "clinical_summary": " ".join(summary_lines),
        "website_message": build_website_message(
            anemia_yes=anemia_pred == 1,
            jaundice_yes=jaundice_pred == 1,
            anemia_prob_yes=anemia_prob_yes,
            jaundice_prob_yes=jaundice_prob_yes,
        ),
        "recommendations": build_recommendations(
            hb_abnormal=hb_abnormal,
            bili_abnormal=bili_abnormal,
            anemia_pred=anemia_pred,
            jaundice_pred=jaundice_pred,
            overall_risk=overall_risk,
        ),
        "note": "This is a screening report from a local ML model, not a confirmed diagnosis.",
    }

    report["full_clinical_text"] = build_clinical_report_text(report)

    return report


def main():
    parser = argparse.ArgumentParser(description="Generate anemia+jaundice report from JSON input.")
    parser.add_argument("--input", required=True, help="Path to input JSON file.")
    parser.add_argument("--output", default="", help="Optional output report JSON file path.")
    parser.add_argument(
        "--message-only",
        action="store_true",
        help="Print only the website_message text for direct website display.",
    )
    parser.add_argument(
        "--clinical-text-only",
        action="store_true",
        help="Print only the full clinical text block for direct website display.",
    )
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        payload = json.load(f)

    report = build_report(payload)
    if args.clinical_text_only:
        print(report["full_clinical_text"])
    elif args.message_only:
        print(report["website_message"])
    else:
        print(json.dumps(report, indent=2))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Report saved to: {args.output}")


if __name__ == "__main__":
    main()
