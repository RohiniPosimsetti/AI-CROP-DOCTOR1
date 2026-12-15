#!/usr/bin/env python
"""Validate local PlantVillage folders and create reproducible image splits."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
import random
import tempfile
import uuid

from PIL import Image, ImageOps, UnidentifiedImageError


IMAGE_SIZE = (224, 224)
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
SUPPORTED_FORMATS = {"JPEG", "PNG", "BMP", "WEBP", "TIFF"}
SPLITS = ("train", "validation", "test")


@dataclass(frozen=True)
class ImageRecord:
    source_path: Path
    class_name: str
    leaf_group: str
    sha256: str
    source_format: str
    source_width: int
    source_height: int
    split: str = ""


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as image_file:
        for chunk in iter(lambda: image_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _leaf_group(path: Path, class_name: str) -> str:
    stem = path.stem
    class_prefix = f"{class_name}___"
    if stem.casefold().startswith(class_prefix.casefold()):
        stem = stem[len(class_prefix) :]
    if "___" in stem:
        prefix, suffix = stem.rsplit("___", maxsplit=1)
        try:
            uuid.UUID(prefix)
        except ValueError:
            stem = prefix
        else:
            stem = suffix
    return stem.strip().lower() or path.name.lower()


def _inspect_image(path: Path) -> tuple[str, int, int]:
    with Image.open(path) as image:
        image_format = image.format
        width, height = image.size
        image.load()
    if image_format not in SUPPORTED_FORMATS:
        raise ValueError(f"unsupported image format {image_format!r}")
    if width < 1 or height < 1:
        raise ValueError("image has invalid dimensions")
    return image_format, width, height


def _class_directories(source_dir: Path) -> list[Path]:
    return sorted(
        (
            class_dir
            for class_dir in source_dir.rglob("*")
            if class_dir.is_dir()
            and not any(
                part.startswith(".")
                for part in class_dir.relative_to(source_dir).parts
            )
            and any(
                path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
                for path in class_dir.iterdir()
            )
        ),
        key=lambda path: path.relative_to(source_dir).as_posix().casefold(),
    )


def _inventory_dataset(
    source_dir: Path,
) -> tuple[list[ImageRecord], dict[str, int], list[tuple[str, str]]]:
    if not source_dir.is_dir():
        raise FileNotFoundError(
            f"Dataset folder not found: {source_dir}\n"
            "Place extracted PlantVillage class folders under the selected source directory."
        )

    class_dirs = _class_directories(source_dir)
    if not class_dirs:
        raise ValueError(f"No class folders found in {source_dir}.")

    records: list[ImageRecord] = []
    raw_counts: dict[str, int] = {}
    corrupt_images: list[tuple[str, str]] = []

    for class_dir in class_dirs:
        image_paths = sorted(
            (
                path
                for path in class_dir.iterdir()
                if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
            ),
            key=lambda path: path.name.lower(),
        )
        if not image_paths:
            continue
        raw_counts[class_dir.name] = (
            raw_counts.get(class_dir.name, 0) + len(image_paths)
        )

        for image_path in image_paths:
            try:
                image_format, width, height = _inspect_image(image_path)
                digest = _sha256_file(image_path)
            except (
                UnidentifiedImageError,
                OSError,
                ValueError,
                EOFError,
                Image.DecompressionBombError,
            ) as error:
                corrupt_images.append((str(image_path), str(error)))
                continue

            records.append(
                ImageRecord(
                    source_path=image_path,
                    class_name=class_dir.name,
                    leaf_group=_leaf_group(image_path, class_dir.name),
                    sha256=digest,
                    source_format=image_format,
                    source_width=width,
                    source_height=height,
                )
            )

    if len(raw_counts) < 2:
        raise ValueError(
            f"Expected image files in at least two class folders under {source_dir}."
        )
    if not records:
        raise ValueError(f"No readable images found under {source_dir}.")
    return records, raw_counts, corrupt_images


def _deduplicate_records(
    records: list[ImageRecord],
) -> tuple[list[ImageRecord], dict[str, int]]:
    by_hash: dict[str, ImageRecord] = {}
    unique_records: list[ImageRecord] = []
    duplicates: dict[str, int] = {}
    for record in records:
        existing = by_hash.get(record.sha256)
        if existing is not None:
            if existing.class_name != record.class_name:
                raise ValueError(
                    "Identical image bytes have conflicting class labels: "
                    f"{existing.source_path} and {record.source_path}"
                )
            duplicates[record.class_name] = duplicates.get(record.class_name, 0) + 1
            continue
        by_hash[record.sha256] = record
        unique_records.append(record)
    return unique_records, duplicates


def _split_by_leaf_group(
    records: list[ImageRecord],
    validation_fraction: float,
    test_fraction: float,
    seed: int,
) -> list[ImageRecord]:
    groups_by_class: dict[str, dict[str, list[ImageRecord]]] = {}
    for record in records:
        groups_by_class.setdefault(record.class_name, {}).setdefault(
            record.leaf_group, []
        ).append(record)

    assignments: dict[tuple[str, str], str] = {}
    for class_name in sorted(groups_by_class):
        groups = groups_by_class[class_name]
        if len(groups) < 3:
            raise ValueError(
                f"Cannot split class {class_name!r}: only {len(groups)} distinct "
                "leaf groups remain; at least 3 are required."
            )
        group_names = sorted(groups)
        class_seed = int(hashlib.sha256(class_name.encode("utf-8")).hexdigest()[:16], 16)
        random.Random(seed ^ class_seed).shuffle(group_names)
        validation_count = max(1, round(len(group_names) * validation_fraction))
        test_count = max(1, round(len(group_names) * test_fraction))
        while validation_count + test_count >= len(group_names):
            if test_count >= validation_count and test_count > 1:
                test_count -= 1
            elif validation_count > 1:
                validation_count -= 1
            else:
                raise ValueError(
                    f"Cannot keep a training leaf group for class {class_name!r}."
                )

        for group_name in group_names[:test_count]:
            assignments[(class_name, group_name)] = "test"
        for group_name in group_names[test_count : test_count + validation_count]:
            assignments[(class_name, group_name)] = "validation"
        for group_name in group_names[test_count + validation_count :]:
            assignments[(class_name, group_name)] = "train"

    return [
        ImageRecord(**{**asdict(record), "split": assignments[(record.class_name, record.leaf_group)]})
        for record in records
    ]


def _write_prepared_dataset(
    records: list[ImageRecord],
    raw_counts: dict[str, int],
    valid_counts: dict[str, int],
    corrupt_images: list[tuple[str, str]],
    duplicate_counts: dict[str, int],
    source_dir: Path,
    output_dir: Path,
    seed: int,
    validation_fraction: float,
    test_fraction: float,
) -> dict[str, object]:
    class_names = sorted(raw_counts)
    class_counts = {
        class_name: {
            "raw": raw_counts[class_name],
            "valid": valid_counts.get(class_name, 0),
            "corrupt": 0,
            "duplicates_skipped": duplicate_counts.get(class_name, 0),
            "train": 0,
            "validation": 0,
            "test": 0,
        }
        for class_name in class_names
    }
    for path, _ in corrupt_images:
        for class_name in class_names:
            if Path(path).parent.name == class_name:
                class_counts[class_name]["corrupt"] += 1
                break
    for record in records:
        class_counts[record.class_name][record.split] += 1

    output_dir.mkdir(parents=True)
    manifest_path = output_dir / "manifest.csv"
    fields = (
        "split",
        "class_name",
        "leaf_group",
        "source_path",
        "output_path",
        "sha256",
        "source_format",
        "source_width",
        "source_height",
    )
    with manifest_path.open("w", newline="", encoding="utf-8") as manifest_file:
        writer = csv.DictWriter(manifest_file, fieldnames=fields)
        writer.writeheader()
        for index, record in enumerate(records, start=1):
            output_relative = (
                Path(record.split) / record.class_name / f"{record.sha256}.jpg"
            )
            output_path = output_dir / output_relative
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(record.source_path) as source:
                image = ImageOps.exif_transpose(source).convert("RGB")
                image = image.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
                image.save(output_path, format="JPEG", quality=95)
            writer.writerow(
                {
                    "split": record.split,
                    "class_name": record.class_name,
                    "leaf_group": record.leaf_group,
                    "source_path": str(record.source_path),
                    "output_path": output_relative.as_posix(),
                    "sha256": record.sha256,
                    "source_format": record.source_format,
                    "source_width": record.source_width,
                    "source_height": record.source_height,
                }
            )
            if index % 1000 == 0 or index == len(records):
                print(f"Prepared {index:,}/{len(records):,} readable unique images")

    with (output_dir / "corrupt_images.csv").open(
        "w", newline="", encoding="utf-8"
    ) as corrupt_file:
        writer = csv.writer(corrupt_file)
        writer.writerow(("source_path", "reason"))
        writer.writerows(corrupt_images)

    report: dict[str, object] = {
        "source": str(source_dir),
        "seed": seed,
        "validation_fraction": validation_fraction,
        "test_fraction": test_fraction,
        "image_size": {"width": IMAGE_SIZE[0], "height": IMAGE_SIZE[1]},
        "class_names": class_names,
        "classes": class_counts,
        "totals": {
            key: sum(counts[key] for counts in class_counts.values())
            for key in (
                "raw",
                "valid",
                "corrupt",
                "duplicates_skipped",
                "train",
                "validation",
                "test",
            )
        },
        "duplicates_skipped": sum(duplicate_counts.values()),
    }
    with (output_dir / "class_counts.json").open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=2, ensure_ascii=False)
        report_file.write("\n")
    with (output_dir / "class_names.json").open(
        "w", encoding="utf-8"
    ) as class_names_file:
        json.dump(class_names, class_names_file, indent=2, ensure_ascii=False)
        class_names_file.write("\n")
    return report


def prepare_dataset(
    source_dir: Path,
    output_dir: Path,
    validation_fraction: float = 0.15,
    test_fraction: float = 0.15,
    seed: int = 42,
) -> dict[str, object]:
    if not 0 < validation_fraction < 1:
        raise ValueError("validation_fraction must be between 0 and 1.")
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1.")
    if validation_fraction + test_fraction >= 1:
        raise ValueError("Validation and test fractions must sum to less than 1.")
    if output_dir.exists():
        raise FileExistsError(
            f"Output already exists and will not be overwritten: {output_dir}"
        )

    records, raw_counts, corrupt_images = _inventory_dataset(source_dir)
    valid_counts = {
        class_name: sum(record.class_name == class_name for record in records)
        for class_name in raw_counts
    }
    records, duplicate_counts = _deduplicate_records(records)
    classes_without_readable_images = set(raw_counts) - {
        record.class_name for record in records
    }
    if classes_without_readable_images:
        raise ValueError(
            "These class folders have no readable unique images: "
            + ", ".join(sorted(classes_without_readable_images))
        )
    records = _split_by_leaf_group(records, validation_fraction, test_fraction, seed)

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=".plantvillage-preparing-", dir=output_dir.parent
    ) as temporary_directory:
        staging_dir = Path(temporary_directory) / "prepared"
        _write_prepared_dataset(
            records,
            raw_counts,
            valid_counts,
            corrupt_images,
            duplicate_counts,
            source_dir,
            staging_dir,
            seed,
            validation_fraction,
            test_fraction,
        )
        if output_dir.exists():
            raise FileExistsError(
                f"Output appeared during preparation and will not be overwritten: {output_dir}"
            )
        staging_dir.rename(output_dir)

    report_path = output_dir / "class_counts.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    print("\nImage counts by class (measured from the local dataset):")
    print(f"{'CLASS':58} {'RAW':>7} {'CORRUPT':>8} {'TRAIN':>8} {'VALID':>8} {'TEST':>8}")
    for class_name, counts in report["classes"].items():
        print(
            f"{class_name[:58]:58} {counts['raw']:7d} {counts['corrupt']:8d} "
            f"{counts['train']:8d} {counts['validation']:8d} {counts['test']:8d}"
        )
    print(f"\nPrepared image splits: {output_dir.resolve()}")
    print(f"Corrupt image report: {output_dir / 'corrupt_images.csv'}")
    print(f"Count report: {output_dir / 'class_counts.json'}")
    return report


def _build_parser() -> argparse.ArgumentParser:
    project_root = Path(__file__).resolve().parents[1]
    source_dir = project_root / "dataset" / "PlantVillage"
    if not source_dir.is_dir() and (project_root / "PlantVillage").is_dir():
        source_dir = project_root / "PlantVillage"
    parser = argparse.ArgumentParser(
        description="Validate and split local PlantVillage class folders."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=source_dir,
        help="Folder containing one image subfolder per crop disease class.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "data" / "processed" / "plantvillage-224",
        help="New prepared output directory; existing output is never overwritten.",
    )
    parser.add_argument("--validation-fraction", type=float, default=0.15)
    parser.add_argument("--test-fraction", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    try:
        prepare_dataset(
            source_dir=args.source.resolve(),
            output_dir=args.output.resolve(),
            validation_fraction=args.validation_fraction,
            test_fraction=args.test_fraction,
            seed=args.seed,
        )
    except (FileExistsError, FileNotFoundError, ValueError, OSError) as error:
        parser.exit(status=1, message=f"Dataset preparation failed: {error}\n")


if __name__ == "__main__":
    main()
