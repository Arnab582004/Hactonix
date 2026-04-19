import json
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import dump
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.utils import shuffle


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
ANEMIA_PATH = DATA_DIR / "outputnew_expanded.xlsx"
JAUNDICE_PATH = DATA_DIR / "ILPD_with_jaundice.xlsx"


def _clean_yes_no(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().map({"yes": 1, "no": 0})


def train_epoch_model(feature_values: np.ndarray, labels: np.ndarray, epochs: int = 50):
    X_train, X_test, y_train, y_test = train_test_split(
        feature_values,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = SGDClassifier(loss="log_loss", random_state=42)
    classes = np.unique(y_train)

    train_acc_history = []
    test_acc_history = []

    for epoch in range(1, epochs + 1):
        X_epoch, y_epoch = shuffle(X_train_scaled, y_train, random_state=epoch)
        model.partial_fit(X_epoch, y_epoch, classes=classes)

        train_acc = accuracy_score(y_train, model.predict(X_train_scaled))
        test_acc = accuracy_score(y_test, model.predict(X_test_scaled))
        train_acc_history.append(float(train_acc))
        test_acc_history.append(float(test_acc))

    y_pred = model.predict(X_test_scaled)

    metrics = {
        "train_accuracy_last": train_acc_history[-1],
        "test_accuracy_last": test_acc_history[-1],
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred, output_dict=True),
        "train_accuracy_history": train_acc_history,
        "test_accuracy_history": test_acc_history,
    }

    return model, scaler, metrics


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    anemia_df = pd.read_excel(ANEMIA_PATH)
    jaundice_df = pd.read_excel(JAUNDICE_PATH)

    anemia_df.columns = anemia_df.columns.str.strip()
    jaundice_df.columns = jaundice_df.columns.str.strip()

    anemia_df["Anaemic"] = _clean_yes_no(anemia_df["Anaemic"])
    jaundice_df["jaundice"] = _clean_yes_no(jaundice_df["jaundice"])

    anemia_df = anemia_df.dropna(subset=["Hb", "Anaemic"]).copy()
    jaundice_df = jaundice_df.dropna(subset=["tot_bilirubin", "jaundice"]).copy()

    X_anemia = anemia_df[["Hb"]].values
    y_anemia = anemia_df["Anaemic"].astype(int).values

    X_jaundice = jaundice_df[["tot_bilirubin"]].values
    y_jaundice = jaundice_df["jaundice"].astype(int).values

    epochs = 50
    anemia_model, anemia_scaler, anemia_metrics = train_epoch_model(X_anemia, y_anemia, epochs=epochs)
    jaundice_model, jaundice_scaler, jaundice_metrics = train_epoch_model(X_jaundice, y_jaundice, epochs=epochs)

    anemia_artifact = {
        "model": anemia_model,
        "scaler": anemia_scaler,
        "feature_name": "Hb",
        "target_name": "Anaemic",
        "epochs": epochs,
    }
    jaundice_artifact = {
        "model": jaundice_model,
        "scaler": jaundice_scaler,
        "feature_name": "tot_bilirubin",
        "target_name": "jaundice",
        "epochs": epochs,
    }

    dump(anemia_artifact, MODEL_DIR / "anemia_model.joblib")
    dump(jaundice_artifact, MODEL_DIR / "jaundice_model.joblib")

    metrics = {
        "anemia": anemia_metrics,
        "jaundice": jaundice_metrics,
    }

    with open(MODEL_DIR / "training_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print("Training completed.")
    print(f"Anemia test accuracy: {anemia_metrics['test_accuracy_last']:.4f}")
    print(f"Jaundice test accuracy: {jaundice_metrics['test_accuracy_last']:.4f}")
    print(f"Saved: {MODEL_DIR / 'anemia_model.joblib'}")
    print(f"Saved: {MODEL_DIR / 'jaundice_model.joblib'}")
    print(f"Saved: {MODEL_DIR / 'training_metrics.json'}")


if __name__ == "__main__":
    main()
