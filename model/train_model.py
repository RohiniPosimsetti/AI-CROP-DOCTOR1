"""Train a CPU-friendly MobileNetV2 crop classifier on prepared images."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "4")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "4")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import tensorflow as tf
from tensorflow.keras import layers

from model.model_utils import save_evaluation_reports, save_training_plots
from src.data_pipeline import DEFAULT_BATCH_SIZE, IMAGE_SIZE, make_datasets


DEFAULT_DATASET_DIR = PROJECT_ROOT / "data" / "processed" / "plantvillage-224"
DEFAULT_MODEL_PATH = PROJECT_ROOT / "model" / "crop_model.keras"
DEFAULT_REPORT_DIR = PROJECT_ROOT / "model" / "reports"
DEFAULT_CLASS_NAMES_PATH = PROJECT_ROOT / "model" / "class_names.json"
DEFAULT_CONFIDENCE_THRESHOLD = 0.60


def build_model(
    number_of_classes: int,
    learning_rate: float,
) -> tf.keras.Model:
    """Create a MobileNetV2 transfer-learning classifier."""
    if number_of_classes < 2:
        raise ValueError("At least two disease classes are required.")

    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(*IMAGE_SIZE, 3),
        include_top=False,
        weights="imagenet",
    )
    backbone.trainable = False

    inputs = tf.keras.Input(shape=(*IMAGE_SIZE, 3), name="leaf_image")
    features = backbone(inputs, training=False)
    features = layers.GlobalAveragePooling2D(name="global_average_pool")(features)
    features = layers.Dropout(0.25, name="dropout")(features)
    outputs = layers.Dense(
        number_of_classes,
        activation="softmax",
        name="disease_probabilities",
    )(features)
    model = tf.keras.Model(inputs, outputs, name="crop_doctor_mobilenetv2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Train and evaluate MobileNetV2 on prepared PlantVillage images."
    )
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET_DIR)
    parser.add_argument("--model-path", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT_DIR)
    parser.add_argument("--class-names-path", type=Path, default=DEFAULT_CLASS_NAMES_PATH)
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument(
        "--confidence-threshold",
        type=float,
        default=DEFAULT_CONFIDENCE_THRESHOLD,
        help="Softmax threshold below which prediction output is marked uncertain.",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing existing model, class-name, or report outputs.",
    )
    return parser


def _check_outputs(
    model_path: Path,
    checkpoint_path: Path,
    report_dir: Path,
    class_names_path: Path,
    overwrite: bool,
) -> None:
    existing = [
        path
        for path in (model_path, checkpoint_path, report_dir, class_names_path)
        if path.exists()
    ]
    if existing and not overwrite:
        paths = "\n".join(f"  {path}" for path in existing)
        raise FileExistsError(
            "Training output already exists; choose different paths or pass "
            f"--overwrite:\n{paths}"
        )


def _validate_dataset(dataset_dir: Path, batch_size: int) -> None:
    required_splits = ("train", "validation", "test")
    missing = [dataset_dir / split for split in required_splits if not (dataset_dir / split).is_dir()]
    if missing:
        formatted = "\n".join(f"  {path}" for path in missing)
        raise FileNotFoundError(
            f"Prepared dataset split folders are missing under {dataset_dir}:\n{formatted}\n"
            "Run scripts\\prepare_plantvillage.py first."
        )
    if batch_size < 1:
        raise ValueError("--batch-size must be at least 1.")


def _collect_test_predictions(
    model: tf.keras.Model,
    test_dataset: tf.data.Dataset,
) -> tuple[list[int], np.ndarray]:
    labels: list[int] = []
    probability_batches = []
    for images, batch_labels in test_dataset:
        probabilities = model.predict(images, verbose=0)
        labels.extend(int(label) for label in batch_labels.numpy())
        probability_batches.append(probabilities)
    if not probability_batches:
        raise ValueError("The test split contains no images.")
    return labels, np.concatenate(probability_batches, axis=0)


def train(args: argparse.Namespace) -> None:
    dataset_dir = args.dataset_dir.resolve()
    model_path = args.model_path.resolve()
    checkpoint_path = model_path.with_name(f"{model_path.stem}.best.h5")
    report_dir = args.report_dir.resolve()
    class_names_path = args.class_names_path.resolve()

    if args.epochs < 1 or args.patience < 1:
        raise ValueError("--epochs and --patience must be at least 1.")
    if args.learning_rate <= 0:
        raise ValueError("--learning-rate must be greater than 0.")
    if not 0 < args.confidence_threshold <= 1:
        raise ValueError("--confidence-threshold must be greater than 0 and at most 1.")

    _validate_dataset(dataset_dir, args.batch_size)
    _check_outputs(
        model_path,
        checkpoint_path,
        report_dir,
        class_names_path,
        args.overwrite,
    )

    try:
        tf.config.threading.set_intra_op_parallelism_threads(
            int(os.environ["TF_NUM_INTRAOP_THREADS"])
        )
        tf.config.threading.set_inter_op_parallelism_threads(
            int(os.environ["TF_NUM_INTEROP_THREADS"])
        )
    except RuntimeError as error:
        raise RuntimeError(
            "TensorFlow thread settings could not be applied. Start a fresh Python "
            "process and rerun training."
        ) from error

    tf.keras.utils.set_random_seed(args.seed)
    datasets = make_datasets(
        dataset_dir=dataset_dir,
        batch_size=args.batch_size,
        seed=args.seed,
    )
    if len(datasets.class_names) < 2:
        raise ValueError("The prepared dataset must contain at least two classes.")

    print("Device: CPU")
    print(f"Dataset: {dataset_dir}")
    print(f"Batch size: {args.batch_size}")
    print(f"Classes: {len(datasets.class_names)}")
    print("Using ImageNet-pretrained MobileNetV2 with frozen convolutional base.")

    model = build_model(len(datasets.class_names), args.learning_rate)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=checkpoint_path,
            monitor="val_loss",
            mode="min",
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            mode="min",
            patience=args.patience,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            mode="min",
            factor=0.25,
            patience=max(2, args.patience // 2),
            min_lr=1e-6,
            verbose=1,
        ),
    ]

    history = model.fit(
        datasets.train,
        validation_data=datasets.validation,
        epochs=args.epochs,
        callbacks=callbacks,
        verbose=1,
    )

    save_training_plots(history, report_dir)
    best_model = tf.keras.models.load_model(checkpoint_path)
    best_model.save(model_path, save_format="h5")
    true_labels, probabilities = _collect_test_predictions(best_model, datasets.test)
    evaluation = save_evaluation_reports(
        true_labels=true_labels,
        probabilities=probabilities,
        class_names=datasets.class_names,
        output_dir=report_dir,
        confidence_threshold=args.confidence_threshold,
    )
    checkpoint_path.unlink()
    class_names_path.parent.mkdir(parents=True, exist_ok=True)
    with class_names_path.open("w", encoding="utf-8") as file:
        json.dump(datasets.class_names, file, indent=2, ensure_ascii=False)
        file.write("\n")
    print(f"Best model saved to: {model_path}")
    print(f"Class names saved to: {class_names_path}")
    print(f"Training/evaluation reports saved to: {report_dir}")
    print(
        "Actual test evaluation: "
        f"{evaluation['samples']} images; "
        f"argmax accuracy {evaluation['accuracy']:.4f}; "
        f"{evaluation['uncertain_count']} below confidence threshold "
        f"{args.confidence_threshold:.2f}."
    )


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    try:
        train(args)
    except (FileNotFoundError, FileExistsError, ValueError, RuntimeError) as error:
        parser.exit(status=1, message=f"Training failed: {error}\n")


if __name__ == "__main__":
    main()
