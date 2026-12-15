#!/usr/bin/env python
"""Prepare PlantVillage color images with reproducible leaf-grouped splits."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from PIL import Image, UnidentifiedImageError

if __package__:
    from .prepare_local_plantvillage import prepare_dataset as prepare_local_dataset
else:
    from prepare_local_plantvillage import prepare_dataset as prepare_local_dataset


REVISION = "9e97599868962bd0079b8db4b7f1efa9185fa1e7"
DATASET_URL = f"https://huggingface.co/datasets/mohanty/PlantVillage/resolve/{REVISION}"
ARCHIVE_SHA256 = "fba30c6a7965e49be94b47a62f8aff6cfb1c35c27f475f22092b56db41745e84"
METADATA = {
    "color_train.txt": "73f6134cb286149451d4b42791f0550c66eee1e5",
    "color_test.txt": "59c74d7e944dcabdf18ddabf33269009ee32aefb",
    "leaf-map.json": "cb04e3723d2ce15b0411483d71a60b5d536bc7f6",
}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
SUPPORTED_FORMATS = {"JPEG", "PNG", "BMP", "WEBP", "TIFF"}
IMAGE_SIZE = (224, 224)
CSV_FIELDS = (
    "split",
    "source_list",
    "class_name",
    "crop",
    "disease",
    "leaf_id",
    "source_path",
    "output_path",
    "sha256",
    "source_format",
    "source_width",
    "source_height",
)


@dataclass(frozen=True)
class ImageRecord:
    source_path: str
    class_name: str
    crop: str
    disease: str
    leaf_id: str
    official_split: str
    sha256: str
    source_format: str
    source_width: int
    source_height: int
    split: str = ""


def _git_blob_sha1(content: bytes) -> str:
    header = f"blob {len(content)}\0".encode("ascii")
    return hashlib.sha1(header + content).hexdigest()


def _download_metadata_file(name: str, destination: Path) -> bytes:
    expected_oid = METADATA[name]
    if destination.exists():
        content = destination.read_bytes()
        if _git_blob_sha1(content) != expected_oid:
            raise ValueError(
                f"Existing metadata does not match the pinned PlantVillage revision: "
                f"{destination}. Move it aside before retrying."
            )
        return content

    relative_path = (
        f"leaf_grouping/{name}" if name == "leaf-map.json" else f"splits/{name}"
    )
    url = f"{DATASET_URL}/{relative_path}?download=true"
    print(f"Downloading metadata: {relative_path}")
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            content = response.read()
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not download metadata from {url}: {error}") from error

    if _git_blob_sha1(content) != expected_oid:
        raise ValueError(f"Downloaded metadata failed its revision check: {relative_path}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    return content


def _read_archive_hash(path: Path) -> str:
    digest = hashlib.sha256()
    total_bytes = path.stat().st_size
    processed_bytes = 0
    print(f"Verifying PlantVillage archive ({total_bytes:,} bytes)...")
    with path.open("rb") as archive_file:
        while chunk := archive_file.read(8 * 1024 * 1024):
            digest.update(chunk)
            processed_bytes += len(chunk)
            if processed_bytes == total_bytes or processed_bytes % (256 * 1024 * 1024) < len(chunk):
                print(f"  verified {processed_bytes:,}/{total_bytes:,} bytes")
    return digest.hexdigest()


def _get_leaf_id(
    image_path: str,
    class_name: str,
    leaf_map: dict[str, list[str]],
) -> str:
    filename = PurePosixPath(image_path).name.replace("_final_masked", "")
    if "___" in filename:
        filename = filename.split("___")[-1]
    identifier = filename.split("copy", maxsplit=1)[0]
    for extension in (".jpg", ".JPG", ".png", ".PNG"):
        identifier = identifier.replace(extension, "")
    identifier = identifier.strip()
    lookup_key = identifier.lower().strip()
    suggestions = leaf_map.get(lookup_key)

    if suggestions:
        if len(suggestions) == 1:
            return suggestions[0]
        for suggestion in suggestions:
            if class_name in suggestion:
                return suggestion

    # Keep unmatched filenames isolated by class; numeric names can repeat
    # between different PlantVillage class folders.
    return f"{class_name}:fallback:{identifier}"


def _parse_split_file(content: bytes, split_name: str) -> list[str]:
    try:
        lines = content.decode("utf-8").splitlines()
    except UnicodeDecodeError as error:
        raise ValueError(f"{split_name} is not valid UTF-8 text.") from error

    paths = [line.strip().replace("\\", "/") for line in lines if line.strip()]
    if not paths:
        raise ValueError(f"{split_name} contains no image paths.")
    if len(paths) != len(set(paths)):
        raise ValueError(f"{split_name} contains duplicate image paths.")
    return paths


def _inspect_image(archive: zipfile.ZipFile, record_path: str) -> tuple[str, int, int]:
    with archive.open(record_path) as member:
        with Image.open(member) as image:
            image_format = image.format
            width, height = image.size
            image.load()

    if image_format not in SUPPORTED_FORMATS:
        raise ValueError(f"unsupported image format {image_format!r}")
    if width < 1 or height < 1:
        raise ValueError("image has invalid dimensions")
    return image_format, width, height


def _hash_archive_member(archive: zipfile.ZipFile, record_path: str) -> str:
    digest = hashlib.sha256()
    with archive.open(record_path) as member:
        while chunk := member.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _inventory_split(
    archive: zipfile.ZipFile,
    paths: list[str],
    official_split: str,
    leaf_map: dict[str, list[str]],
    corrupt_writer: csv.writer,
) -> tuple[list[ImageRecord], set[str]]:
    records: list[ImageRecord] = []
    classes: set[str] = set()
    for index, archive_path in enumerate(paths, start=1):
        parts = PurePosixPath(archive_path).parts
        if len(parts) != 4 or parts[:2] != ("raw", "color"):
            raise ValueError(
                f"Unexpected path in official split {official_split}: {archive_path!r}"
            )
        class_name = parts[2]
        if (
            not class_name
            or class_name in {".", ".."}
            or any(character in class_name for character in '<>:"/\\|?*')
        ):
            raise ValueError(f"Invalid class directory in {archive_path!r}")
        if "___" not in class_name:
            raise ValueError(
                f"Expected a crop___disease class directory, got {class_name!r}"
            )
        classes.add(class_name)
        if PurePosixPath(archive_path).suffix.lower() not in IMAGE_EXTENSIONS:
            corrupt_writer.writerow((official_split, archive_path, "unsupported file extension"))
            continue

        try:
            archive.getinfo(archive_path)
            image_format, width, height = _inspect_image(archive, archive_path)
            content_hash = _hash_archive_member(archive, archive_path)
        except KeyError as error:
            raise ValueError(f"Split file points to a missing archive entry: {archive_path}") from error
        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            EOFError,
            zipfile.BadZipFile,
            Image.DecompressionBombError,
        ) as error:
            print(f"WARNING: unreadable image skipped: {archive_path}: {error}", file=sys.stderr)
            corrupt_writer.writerow((official_split, archive_path, str(error)))
            continue

        crop, _, disease = class_name.partition("___")
        records.append(
            ImageRecord(
                source_path=archive_path,
                class_name=class_name,
                crop=crop,
                disease=disease,
                leaf_id=_get_leaf_id(archive_path, class_name, leaf_map),
                official_split=official_split,
                sha256=content_hash,
                source_format=image_format,
                source_width=width,
                source_height=height,
            )
        )
        if index % 1000 == 0:
            print(f"  checked {index:,}/{len(paths):,} {official_split} entries")
    print(f"  checked {len(paths):,}/{len(paths):,} {official_split} entries")
    return records, classes


def _deduplicate_images(records: list[ImageRecord]) -> list[ImageRecord]:
    by_content: dict[str, ImageRecord] = {}
    unique_records: list[ImageRecord] = []

    for record in records:
        previous = by_content.get(record.sha256)
        if previous is not None:
            if previous.class_name != record.class_name:
                raise ValueError(
                    "Identical image bytes have conflicting class labels: "
                    f"{previous.source_path} and {record.source_path}"
                )
            print(f"WARNING: exact duplicate skipped: {record.source_path}", file=sys.stderr)
            continue
        by_content[record.sha256] = record
        unique_records.append(record)

    return unique_records


def _make_grouped_splits(
    records: list[ImageRecord],
    validation_fraction: float,
    test_fraction: float,
    seed: int,
) -> list[ImageRecord]:
    groups_by_class: dict[str, dict[str, list[ImageRecord]]] = {}
    for record in records:
        class_groups = groups_by_class.setdefault(record.class_name, {})
        class_groups.setdefault(record.leaf_id, []).append(record)

    group_splits: dict[tuple[str, str], str] = {}
    for class_name in sorted(groups_by_class):
        groups = groups_by_class[class_name]
        if len(groups) < 3:
            raise ValueError(
                f"Cannot create train, validation, and test subsets for {class_name}: "
                f"only {len(groups)} valid leaf group(s) remain."
            )

        group_ids = sorted(groups)
        class_seed = int(hashlib.sha256(class_name.encode("utf-8")).hexdigest()[:16], 16)
        random.Random(seed ^ class_seed).shuffle(group_ids)
        validation_count = max(1, round(len(group_ids) * validation_fraction))
        test_count = max(1, round(len(group_ids) * test_fraction))
        while validation_count + test_count >= len(group_ids):
            if test_count >= validation_count and test_count > 1:
                test_count -= 1
            elif validation_count > 1:
                validation_count -= 1
            else:
                raise ValueError(
                    f"Cannot preserve at least one training leaf group for {class_name}."
                )

        for leaf_id in group_ids[:test_count]:
            group_splits[(class_name, leaf_id)] = "test"
        for leaf_id in group_ids[test_count : test_count + validation_count]:
            group_splits[(class_name, leaf_id)] = "validation"
        for leaf_id in group_ids[test_count + validation_count :]:
            group_splits[(class_name, leaf_id)] = "train"

    split_records: list[ImageRecord] = []
    for record in records:
        split_name = group_splits[(record.class_name, record.leaf_id)]
        split_records.append(ImageRecord(**{**asdict(record), "split": split_name}))
    return split_records


def _check_class_coverage(
    records: list[ImageRecord],
    all_classes: set[str],
) -> None:
    class_splits: dict[str, set[str]] = {class_name: set() for class_name in all_classes}
    for record in records:
        class_splits[record.class_name].add(record.split)
    missing = {
        class_name: sorted({"train", "validation", "test"} - splits)
        for class_name, splits in class_splits.items()
        if {"train", "validation", "test"} - splits
    }
    if missing:
        details = "; ".join(
            f"{class_name}: missing {', '.join(splits)}"
            for class_name, splits in sorted(missing.items())
        )
        raise ValueError(f"Every class must appear in all three splits. {details}")


def _write_prepared_dataset(
    archive: zipfile.ZipFile,
    records: list[ImageRecord],
    all_classes: set[str],
    output_dir: Path,
    corrupt_path: Path,
    seed: int,
    validation_fraction: float,
    test_fraction: float,
) -> None:
    counts: dict[str, Counter[str]] = {
        class_name: Counter() for class_name in sorted(all_classes)
    }
    format_counts: Counter[str] = Counter()
    manifest_path = output_dir / "manifest.csv"

    with (
        manifest_path.open("w", newline="", encoding="utf-8") as manifest_file,
        corrupt_path.open("a", newline="", encoding="utf-8") as corrupt_file,
    ):
        manifest_writer = csv.DictWriter(manifest_file, fieldnames=CSV_FIELDS)
        manifest_writer.writeheader()
        corrupt_writer = csv.writer(corrupt_file)
        if corrupt_path.stat().st_size == 0:
            corrupt_writer.writerow(("official_split", "source_path", "reason"))

        for index, record in enumerate(records, start=1):
            output_relative = (
                Path(record.split)
                / record.class_name
                / f"{record.sha256}.jpg"
            )
            output_path = output_dir / output_relative
            output_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                with archive.open(record.source_path) as member:
                    with Image.open(member) as source_image:
                        image = source_image.convert("RGB")
                        resized = image.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
                        resized.save(
                            output_path,
                            format="JPEG",
                            quality=95,
                            optimize=False,
                        )
            except (UnidentifiedImageError, OSError, ValueError, EOFError, zipfile.BadZipFile) as error:
                raise RuntimeError(
                    f"Image became unreadable after validation: {record.source_path}"
                ) from error

            manifest_writer.writerow(
                {
                    "split": record.split,
                    "source_list": record.official_split,
                    "class_name": record.class_name,
                    "crop": record.crop,
                    "disease": record.disease,
                    "leaf_id": record.leaf_id,
                    "source_path": record.source_path,
                    "output_path": output_relative.as_posix(),
                    "sha256": record.sha256,
                    "source_format": record.source_format,
                    "source_width": record.source_width,
                    "source_height": record.source_height,
                }
            )
            counts[record.class_name][record.split] += 1
            format_counts[record.source_format] += 1
            if index % 1000 == 0 or index == len(records):
                print(f"  resized {index:,}/{len(records):,} images")

    counts_payload: dict[str, Any] = {
        "source": "PlantVillage color configuration",
        "revision": REVISION,
        "seed": seed,
        "validation_fraction_of_all_leaf_groups": validation_fraction,
        "test_fraction_of_all_leaf_groups": test_fraction,
        "image_size": {"width": IMAGE_SIZE[0], "height": IMAGE_SIZE[1]},
        "source_formats": dict(sorted(format_counts.items())),
        "classes": {},
        "totals": {"train": 0, "validation": 0, "test": 0, "all": 0},
    }
    for class_name in sorted(counts):
        class_counts = {
            split: counts[class_name][split]
            for split in ("train", "validation", "test")
        }
        class_counts["all"] = sum(class_counts.values())
        counts_payload["classes"][class_name] = class_counts
        for split in ("train", "validation", "test"):
            counts_payload["totals"][split] += class_counts[split]
        counts_payload["totals"]["all"] += class_counts["all"]

    with (output_dir / "class_counts.json").open("w", encoding="utf-8") as counts_file:
        json.dump(counts_payload, counts_file, indent=2, ensure_ascii=False)
        counts_file.write("\n")

    print("\nImage counts by class (computed from prepared images):")
    print(f"{'CLASS':58} {'TRAIN':>8} {'VALID':>8} {'TEST':>8} {'TOTAL':>8}")
    for class_name, class_counts in counts_payload["classes"].items():
        print(
            f"{class_name[:58]:58} "
            f"{class_counts['train']:8d} "
            f"{class_counts['validation']:8d} "
            f"{class_counts['test']:8d} "
            f"{class_counts['all']:8d}"
        )
    print("Totals:", counts_payload["totals"])
    print("Source image formats:", counts_payload["source_formats"])


def prepare_dataset(
    archive_path: Path,
    output_dir: Path,
    metadata_dir: Path,
    validation_fraction: float,
    test_fraction: float,
    seed: int,
) -> None:
    if not 0 < validation_fraction < 1:
        raise ValueError("--validation-fraction must be greater than 0 and less than 1.")
    if not 0 < test_fraction < 1:
        raise ValueError("--test-fraction must be greater than 0 and less than 1.")
    if validation_fraction + test_fraction >= 1:
        raise ValueError("Validation and test fractions must sum to less than 1.")
    if output_dir.exists():
        raise FileExistsError(
            f"Output already exists and will not be overwritten: {output_dir}"
        )
    if not archive_path.is_file():
        raise FileNotFoundError(
            f"PlantVillage archive not found: {archive_path}\n"
            "Download the pinned data.zip as described in docs/dataset-preparation.md."
        )

    actual_archive_hash = _read_archive_hash(archive_path)
    if actual_archive_hash != ARCHIVE_SHA256:
        raise ValueError(
            "PlantVillage archive checksum mismatch. The file may be incomplete or from "
            "a different revision. Expected SHA-256 "
            f"{ARCHIVE_SHA256}, got {actual_archive_hash}."
        )

    metadata_contents = {
        name: _download_metadata_file(name, metadata_dir / name)
        for name in METADATA
    }
    try:
        leaf_map = json.loads(metadata_contents["leaf-map.json"])
    except json.JSONDecodeError as error:
        raise ValueError("The pinned PlantVillage leaf map is invalid JSON.") from error
    if not isinstance(leaf_map, dict):
        raise ValueError("The pinned PlantVillage leaf map must be a JSON object.")

    normalized_leaf_map: dict[str, list[str]] = {}
    for key, suggestions in leaf_map.items():
        if isinstance(suggestions, list) and all(
            isinstance(suggestion, str) for suggestion in suggestions
        ):
            normalized_leaf_map[str(key)] = suggestions

    train_paths = _parse_split_file(metadata_contents["color_train.txt"], "color_train.txt")
    test_paths = _parse_split_file(metadata_contents["color_test.txt"], "color_test.txt")
    if set(train_paths) & set(test_paths):
        raise ValueError("Official PlantVillage train/test path lists overlap.")

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    metadata_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix=".plantvillage-preparing-",
        dir=output_dir.parent,
    ) as temporary_directory:
        staging_dir = Path(temporary_directory) / "prepared"
        staging_dir.mkdir()
        corrupt_path = staging_dir / "corrupt_images.csv"
        with zipfile.ZipFile(archive_path) as archive:
            with corrupt_path.open("w", newline="", encoding="utf-8") as corrupt_file:
                corrupt_writer = csv.writer(corrupt_file)
                corrupt_writer.writerow(("official_split", "source_path", "reason"))
                train_records, train_classes = _inventory_split(
                    archive,
                    train_paths,
                    "train",
                    normalized_leaf_map,
                    corrupt_writer,
                )
                test_records, test_classes = _inventory_split(
                    archive,
                    test_paths,
                    "test",
                    normalized_leaf_map,
                    corrupt_writer,
                )

            all_classes = train_classes | test_classes
            records = _deduplicate_images(train_records + test_records)
            records = _make_grouped_splits(
                records,
                validation_fraction=validation_fraction,
                test_fraction=test_fraction,
                seed=seed,
            )
            _check_class_coverage(records, all_classes)
            _write_prepared_dataset(
                archive,
                records,
                all_classes,
                staging_dir,
                corrupt_path,
                seed,
                validation_fraction,
                test_fraction,
            )

        if output_dir.exists():
            raise FileExistsError(
                f"Output appeared during preparation and will not be overwritten: {output_dir}"
            )
        staging_dir.rename(output_dir)

    print(f"\nPrepared dataset: {output_dir.resolve()}")
    print(f"Manifest: {output_dir / 'manifest.csv'}")
    print(f"Corrupt/unsupported report: {output_dir / 'corrupt_images.csv'}")
    print(f"Counts: {output_dir / 'class_counts.json'}")


def _build_parser() -> argparse.ArgumentParser:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description=(
            "Validate and resize PlantVillage color images using its pinned "
            "source lists and leaf-group metadata."
        )
    )
    parser.add_argument(
        "--archive",
        type=Path,
        default=project_root / "data" / "raw" / "PlantVillage" / "data.zip",
        help="Path to the pinned PlantVillage data.zip archive.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=None,
        help="Use an already-extracted class-folder dataset instead of the archive.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "data" / "processed" / "plantvillage-224",
        help="New output directory; an existing directory is never overwritten.",
    )
    parser.add_argument(
        "--metadata-dir",
        type=Path,
        default=project_root / "data" / "raw" / "PlantVillage" / "metadata",
        help="Directory for the small, revision-pinned split and leaf-map files.",
    )
    parser.add_argument(
        "--validation-fraction",
        type=float,
        default=0.15,
        help="Fraction of all leaf groups assigned to validation (default: 0.15).",
    )
    parser.add_argument(
        "--test-fraction",
        type=float,
        default=0.15,
        help="Fraction of all leaf groups assigned to test (default: 0.15).",
    )
    parser.add_argument("--seed", type=int, default=42, help="Reproducible split seed.")
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[1]
    local_source = args.source
    if local_source is None and not args.archive.is_file():
        expected_source = project_root / "dataset" / "PlantVillage"
        existing_source = project_root / "PlantVillage"
        if expected_source.is_dir():
            local_source = expected_source
        elif existing_source.is_dir():
            local_source = existing_source

    if local_source is not None:
        print(f"Using extracted local dataset: {local_source.resolve()}")
        prepare_local_dataset(
            source_dir=local_source.resolve(),
            output_dir=args.output.resolve(),
            validation_fraction=args.validation_fraction,
            test_fraction=args.test_fraction,
            seed=args.seed,
        )
        return

    prepare_dataset(
        archive_path=args.archive.resolve(),
        output_dir=args.output.resolve(),
        metadata_dir=args.metadata_dir.resolve(),
        validation_fraction=args.validation_fraction,
        test_fraction=args.test_fraction,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
