"""Model evaluation and training-plot utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay


def save_training_plots(history: object, output_dir: Path) -> None:
    """Save accuracy and loss curves from the actual Keras training history."""
    history_data = getattr(history, "history", None)
    if not isinstance(history_data, dict):
        raise TypeError("history must be a Keras History object.")

    required = ("accuracy", "val_accuracy", "loss", "val_loss")
    missing = [key for key in required if key not in history_data]
    if missing:
        raise ValueError(f"Training history is missing metrics: {', '.join(missing)}")

    output_dir.mkdir(parents=True, exist_ok=True)
    epochs = range(1, len(history_data["loss"]) + 1)

    fig, axis = plt.subplots(figsize=(8, 5))
    axis.plot(epochs, history_data["accuracy"], label="Training accuracy")
    axis.plot(epochs, history_data["val_accuracy"], label="Validation accuracy")
    axis.set(title="Training and validation accuracy", xlabel="Epoch", ylabel="Accuracy")
    axis.set_ylim(0, 1)
    axis.grid(alpha=0.25)
    axis.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "accuracy.png", dpi=160)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8, 5))
    axis.plot(epochs, history_data["loss"], label="Training loss")
    axis.plot(epochs, history_data["val_loss"], label="Validation loss")
    axis.set(title="Training and validation loss", xlabel="Epoch", ylabel="Loss")
    axis.grid(alpha=0.25)
    axis.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "loss.png", dpi=160)
    plt.close(fig)

    serializable = {
        key: [float(value) for value in values]
        for key, values in history_data.items()
    }
    with (output_dir / "training_history.json").open("w", encoding="utf-8") as file:
        json.dump(serializable, file, indent=2)
        file.write("\n")


def save_evaluation_reports(
    true_labels: Sequence[int] | np.ndarray,
    probabilities: np.ndarray,
    class_names: Sequence[str],
    output_dir: Path,
    confidence_threshold: float,
) -> dict[str, object]:
    """Write test-set reports and plots using real model predictions."""
    if not class_names:
        raise ValueError("class_names cannot be empty.")
    if not 0 < confidence_threshold <= 1:
        raise ValueError("confidence_threshold must be greater than 0 and at most 1.")

    y_true = np.asarray(true_labels, dtype=np.int64)
    probability_array = np.asarray(probabilities)
    if probability_array.ndim != 2 or probability_array.shape[1] != len(class_names):
        raise ValueError("Prediction probabilities do not match the class list.")
    if len(y_true) != len(probability_array) or len(y_true) == 0:
        raise ValueError("Test labels and predictions must have equal, non-zero lengths.")
    if np.any(y_true < 0) or np.any(y_true >= len(class_names)):
        raise ValueError("Test labels contain a class index outside class_names.")

    predicted_labels = np.argmax(probability_array, axis=1)
    confidence = np.max(probability_array, axis=1)
    uncertain = confidence < confidence_threshold
    labels = list(range(len(class_names)))
    matrix = confusion_matrix(y_true, predicted_labels, labels=labels)

    output_dir.mkdir(parents=True, exist_ok=True)
    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=list(class_names),
    )
    figure_width = max(12, min(30, len(class_names) * 0.65))
    figure, axis = plt.subplots(figsize=(figure_width, figure_width * 0.82))
    display.plot(
        ax=axis,
        cmap="Greens",
        xticks_rotation=90,
        colorbar=False,
        values_format="d",
    )
    axis.set_title("PlantVillage test-set confusion matrix")
    figure.tight_layout()
    figure.savefig(output_dir / "confusion_matrix.png", dpi=180)
    plt.close(figure)
    np.savetxt(output_dir / "confusion_matrix.csv", matrix, fmt="%d", delimiter=",")

    report = classification_report(
        y_true,
        predicted_labels,
        labels=labels,
        target_names=list(class_names),
        zero_division=0,
        digits=4,
    )
    summary = (
        f"Evaluation samples: {len(y_true)}\n"
        f"Accuracy (argmax): {float(np.mean(predicted_labels == y_true)):.6f}\n"
        f"Confidence threshold for abstention: {confidence_threshold:.4f}\n"
        f"Predictions below threshold (reported as uncertain by predict.py): "
        f"{int(np.count_nonzero(uncertain))}/{len(uncertain)}\n"
        "Note: confidence is the model's softmax score, not a calibrated probability.\n\n"
        "Classification report (argmax predictions; includes low-confidence predictions):\n"
        f"{report}"
    )
    with (output_dir / "classification_report.txt").open(
        "w", encoding="utf-8"
    ) as file:
        file.write(summary)

    return {
        "samples": int(len(y_true)),
        "accuracy": float(np.mean(predicted_labels == y_true)),
        "uncertain_count": int(np.count_nonzero(uncertain)),
    }
