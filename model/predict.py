"""Run a single-image prediction with uncertainty abstention."""

from __future__ import annotations

import argparse
from functools import lru_cache
from io import BytesIO
import json
import os
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

DEFAULT_MODEL_PATH = Path(__file__).resolve().with_name("crop_model.keras")
DEFAULT_CLASS_NAMES_PATH = Path(__file__).resolve().with_name("class_names.json")
DEFAULT_CONFIDENCE_THRESHOLD = 0.60
SUPPORTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
SUPPORTED_IMAGE_FORMATS = {
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png"),
    "WEBP": (".webp", "image/webp"),
}


class ModelLoadError(RuntimeError):
    """Raised when a trained model cannot be used with its class metadata."""


@lru_cache(maxsize=2)
def _load_model(model_path: str):
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
    os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "2")
    os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
    import tensorflow as tf

    return tf.keras.models.load_model(model_path, compile=False)


def load_class_names(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(
            f"Class-name metadata not found: {path}. Train the model first."
        )
    try:
        class_names = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError(f"Invalid class-name JSON: {path}") from error
    if (
        not isinstance(class_names, list)
        or not class_names
        or not all(isinstance(name, str) and name for name in class_names)
        or len(set(class_names)) != len(class_names)
    ):
        raise ValueError(f"Expected unique, non-empty class names in {path}.")
    return class_names


def load_model_bundle(
    model_path: Path,
    class_names_path: Path,
) -> tuple[Any, list[str]]:
    """Load the model and its exact class ordering, validating their output shape."""
    if not model_path.is_file():
        raise FileNotFoundError(f"Trained model not found: {model_path}")

    try:
        class_names = load_class_names(class_names_path)
    except FileNotFoundError:
        raise
    except (OSError, ValueError) as error:
        raise ModelLoadError(str(error)) from error

    try:
        model = _load_model(str(model_path.resolve()))
    except Exception as error:
        raise ModelLoadError(f"Could not load trained model {model_path}: {error}") from error

    output_shape = getattr(model, "output_shape", None)
    if not isinstance(output_shape, tuple) or not output_shape:
        raise ModelLoadError("The trained model has no single class-probability output.")
    if output_shape[-1] != len(class_names):
        raise ModelLoadError(
            "Model output count does not match class-name metadata. "
            "Use the class_names.json created with this model."
        )
    return model, class_names


def preprocess_image_bytes(image_bytes: bytes) -> tuple[np.ndarray, str]:
    try:
        with Image.open(BytesIO(image_bytes)) as source:
            image_format = source.format
            image = ImageOps.exif_transpose(source).convert("RGB")
            image = image.resize((224, 224), Image.Resampling.BILINEAR)
            image_array = np.asarray(image, dtype=np.float32)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError(f"Could not read uploaded image: {error}") from error
    if image_format not in SUPPORTED_IMAGE_FORMATS:
        raise ValueError(
            "Unsupported image format. Upload a JPEG, PNG, or WebP image."
        )

    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
    import tensorflow as tf

    tensor = tf.keras.applications.mobilenet_v2.preprocess_input(
        np.expand_dims(image_array, axis=0)
    )
    return tensor, image_format


def load_leaf_image(path: Path) -> np.ndarray:
    if not path.is_file():
        raise FileNotFoundError(f"Image file not found: {path}")
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError(
            f"Unsupported image extension {path.suffix!r}. "
            f"Supported: {', '.join(sorted(SUPPORTED_SUFFIXES))}"
        )
    return preprocess_image_bytes(path.read_bytes())[0]


def predict_image(
    image_path: Path,
    model_path: Path = DEFAULT_MODEL_PATH,
    class_names_path: Path = DEFAULT_CLASS_NAMES_PATH,
    confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
) -> dict[str, object]:
    if not 0 < confidence_threshold <= 1:
        raise ValueError("confidence_threshold must be greater than 0 and at most 1.")
    model, class_names = load_model_bundle(model_path, class_names_path)
    probabilities = np.asarray(model.predict(load_leaf_image(image_path), verbose=0))[0]
    if probabilities.ndim != 1 or len(probabilities) != len(class_names):
        raise ValueError("The model returned an invalid probability vector.")
    if (
        not np.all(np.isfinite(probabilities))
        or np.any(probabilities < 0)
        or np.any(probabilities > 1)
    ):
        raise ValueError("The model returned invalid class scores.")

    class_index = int(np.argmax(probabilities))
    confidence = float(probabilities[class_index])
    is_uncertain = confidence < confidence_threshold
    return {
        "image": str(image_path),
        "predicted_class": None if is_uncertain else class_names[class_index],
        "top_candidate": None if is_uncertain else class_names[class_index],
        "confidence": confidence,
        "uncertain": is_uncertain,
        "confidence_threshold": confidence_threshold,
        "warning": (
            "Low confidence: no disease label is returned. Retake a clear leaf photo "
            "or consult an agricultural expert."
            if is_uncertain
            else "Model softmax confidence is not a calibrated probability; verify "
            "important diagnoses with a qualified agricultural expert."
        ),
    }


def predict_image_bytes(
    image_bytes: bytes,
    model_path: Path = DEFAULT_MODEL_PATH,
    class_names_path: Path = DEFAULT_CLASS_NAMES_PATH,
    confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
) -> dict[str, object]:
    if not 0 < confidence_threshold <= 1:
        raise ValueError("confidence_threshold must be greater than 0 and at most 1.")
    model, class_names = load_model_bundle(model_path, class_names_path)
    processed_image, _ = preprocess_image_bytes(image_bytes)
    probabilities = np.asarray(model.predict(processed_image, verbose=0))[0]
    if probabilities.ndim != 1 or len(probabilities) != len(class_names):
        raise ValueError("The model returned an invalid probability vector.")
    if (
        not np.all(np.isfinite(probabilities))
        or np.any(probabilities < 0)
        or np.any(probabilities > 1)
    ):
        raise ValueError("The model returned invalid class scores.")

    class_index = int(np.argmax(probabilities))
    confidence = float(probabilities[class_index])
    is_uncertain = confidence < confidence_threshold
    return {
        "predicted_class": None if is_uncertain else class_names[class_index],
        "top_candidate": None if is_uncertain else class_names[class_index],
        "confidence": confidence,
        "uncertain": is_uncertain,
        "confidence_threshold": confidence_threshold,
        "warning": (
            "Low confidence: no disease label is returned. Retake a clear leaf photo "
            "or consult an agricultural expert."
            if is_uncertain
            else "Model softmax confidence is not a calibrated probability; verify "
            "important diagnoses with a qualified agricultural expert."
        ),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Predict a crop disease from one leaf image.")
    parser.add_argument("image", type=Path, help="Path to a real leaf image.")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--class-names", type=Path, default=DEFAULT_CLASS_NAMES_PATH)
    parser.add_argument(
        "--confidence-threshold",
        type=float,
        default=DEFAULT_CONFIDENCE_THRESHOLD,
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    try:
        result = predict_image(
            image_path=args.image.resolve(),
            model_path=args.model.resolve(),
            class_names_path=args.class_names.resolve(),
            confidence_threshold=args.confidence_threshold,
        )
    except (FileNotFoundError, ValueError, OSError) as error:
        parser.exit(status=1, message=f"Prediction failed: {error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
