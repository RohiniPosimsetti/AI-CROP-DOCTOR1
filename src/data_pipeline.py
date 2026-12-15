"""CPU-conscious TensorFlow input pipeline for prepared PlantVillage images."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

import tensorflow as tf


IMAGE_SIZE = (224, 224)
DEFAULT_BATCH_SIZE = 16
SPLITS = ("train", "validation", "test")


class DatasetSplits(NamedTuple):
    train: tf.data.Dataset
    validation: tf.data.Dataset
    test: tf.data.Dataset
    class_names: list[str]


def make_datasets(
    dataset_dir: str | Path,
    batch_size: int = DEFAULT_BATCH_SIZE,
    seed: int = 42,
) -> DatasetSplits:
    """Load prepared splits and apply augmentation to training batches only."""
    root = Path(dataset_dir)
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1.")

    split_dirs = {split: root / split for split in SPLITS}
    missing = [str(path) for path in split_dirs.values() if not path.is_dir()]
    if missing:
        raise FileNotFoundError(
            "Prepared dataset split directory not found: " + ", ".join(missing)
        )

    class_names = sorted(
        path.name
        for path in split_dirs["train"].iterdir()
        if path.is_dir()
    )
    if not class_names:
        raise ValueError(f"No class folders found in {split_dirs['train']}.")

    for split, split_dir in split_dirs.items():
        found_classes = {
            path.name for path in split_dir.iterdir() if path.is_dir()
        }
        if found_classes != set(class_names):
            raise ValueError(
                f"Class folders in {split_dir} do not match the training split."
            )

    tf.random.set_seed(seed)
    datasets: dict[str, tf.data.Dataset] = {}
    for split in SPLITS:
        datasets[split] = tf.keras.utils.image_dataset_from_directory(
            split_dirs[split],
            labels="inferred",
            label_mode="int",
            class_names=class_names,
            color_mode="rgb",
            batch_size=batch_size,
            image_size=IMAGE_SIZE,
            shuffle=(split == "train"),
            seed=seed,
            interpolation="bilinear",
        )

    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal_and_vertical", seed=seed),
            tf.keras.layers.RandomRotation(0.08, seed=seed + 1),
            tf.keras.layers.RandomZoom(0.1, seed=seed + 2),
            tf.keras.layers.RandomContrast(0.1, seed=seed + 3),
        ],
        name="train_only_augmentation",
    )

    train_dataset = datasets["train"].map(
        lambda images, labels: (
            tf.keras.applications.mobilenet_v2.preprocess_input(
                augmentation(images, training=True)
            ),
            labels,
        ),
        num_parallel_calls=1,
        deterministic=True,
    )
    validation_dataset = datasets["validation"].map(
        lambda images, labels: (
            tf.keras.applications.mobilenet_v2.preprocess_input(images),
            labels,
        ),
        num_parallel_calls=1,
        deterministic=True,
    )
    test_dataset = datasets["test"].map(
        lambda images, labels: (
            tf.keras.applications.mobilenet_v2.preprocess_input(images),
            labels,
        ),
        num_parallel_calls=1,
        deterministic=True,
    )
    options = tf.data.Options()
    options.experimental_deterministic = True

    return DatasetSplits(
        train=train_dataset.with_options(options).prefetch(1),
        validation=validation_dataset.with_options(options).prefetch(1),
        test=test_dataset.with_options(options).prefetch(1),
        class_names=class_names,
    )
