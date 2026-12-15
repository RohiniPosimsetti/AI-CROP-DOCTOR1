from __future__ import annotations

import csv
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from scripts.prepare_local_plantvillage import prepare_dataset


class LocalDatasetPreparationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.source = self.root / "dataset" / "PlantVillage"
        self.output = self.root / "processed"
        for class_name, color in (("Apple___scab", (40, 120, 30)), ("Tomato___healthy", (30, 180, 50))):
            class_dir = self.source / class_name
            class_dir.mkdir(parents=True)
            for group in range(5):
                for view in range(2):
                    image = Image.new(
                        "RGB",
                        (20 + view, 18),
                        color=(color[0] + group * 2, color[1], color[2]),
                    )
                    image.save(class_dir / f"leaf-{group}___view-{view}.jpg")

    def test_preparation_reports_corrupt_files_and_keeps_leaf_groups_together(self) -> None:
        (self.source / "Apple___scab" / "broken.jpg").write_bytes(b"not an image")
        original = self.source / "Apple___scab" / "leaf-0___view-0.jpg"
        (self.source / "Apple___scab" / "exact-copy.jpg").write_bytes(original.read_bytes())

        report = prepare_dataset(self.source, self.output, seed=17)

        self.assertEqual(report["class_names"], ["Apple___scab", "Tomato___healthy"])
        self.assertEqual(
            json.loads((self.output / "class_names.json").read_text(encoding="utf-8")),
            report["class_names"],
        )
        self.assertEqual(report["classes"]["Apple___scab"]["corrupt"], 1)
        self.assertEqual(report["classes"]["Apple___scab"]["duplicates_skipped"], 1)
        self.assertEqual(report["totals"]["corrupt"], 1)
        self.assertEqual(report["totals"]["duplicates_skipped"], 1)
        with (self.output / "manifest.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        assignments: dict[tuple[str, str], set[str]] = {}
        split_hashes: dict[str, set[str]] = {split: set() for split in ("train", "validation", "test")}
        all_hashes: set[str] = set()
        for row in rows:
            key = (row["class_name"], row["leaf_group"])
            assignments.setdefault(key, set()).add(row["split"])
            self.assertNotIn(row["sha256"], split_hashes[row["split"]])
            self.assertNotIn(row["sha256"], all_hashes)
            all_hashes.add(row["sha256"])
            split_hashes[row["split"]].add(row["sha256"])
        self.assertTrue(all(len(splits) == 1 for splits in assignments.values()))
        self.assertTrue(all(split_hashes[split] for split in split_hashes))
        with (self.output / "corrupt_images.csv").open(
            encoding="utf-8", newline=""
        ) as corrupt_file:
            corrupt_rows = list(csv.DictReader(corrupt_file))
        self.assertEqual(
            corrupt_rows[0]["source_path"],
            str(self.source / "Apple___scab" / "broken.jpg"),
        )

    def test_same_seed_produces_the_same_manifest_splits(self) -> None:
        first = prepare_dataset(self.source, self.output, seed=19)
        second_output = self.root / "processed-again"
        second = prepare_dataset(self.source, second_output, seed=19)

        self.assertEqual(first["class_names"], second["class_names"])
        with (self.output / "manifest.csv").open(encoding="utf-8", newline="") as first_file:
            first_rows = [(row["class_name"], row["leaf_group"], row["split"]) for row in csv.DictReader(first_file)]
        with (second_output / "manifest.csv").open(encoding="utf-8", newline="") as second_file:
            second_rows = [(row["class_name"], row["leaf_group"], row["split"]) for row in csv.DictReader(second_file)]
        self.assertEqual(first_rows, second_rows)
        self.assertEqual(
            json.loads((self.output / "class_counts.json").read_text(encoding="utf-8"))["seed"],
            19,
        )

    def test_preparation_accepts_one_dataset_wrapper_folder(self) -> None:
        wrapped_source = self.root / "wrapped" / "PlantVillage"
        wrapped_source.parent.mkdir()
        shutil.copytree(self.source, wrapped_source)
        wrapped_output = self.root / "wrapped-processed"

        report = prepare_dataset(wrapped_source.parent, wrapped_output)

        self.assertEqual(report["class_names"], ["Apple___scab", "Tomato___healthy"])

    def test_preparation_merges_nested_classes_and_deduplicates_copies(self) -> None:
        nested = self.source / "PlantVillage"
        nested.mkdir()
        for class_dir in self.source.iterdir():
            if class_dir.is_dir() and class_dir != nested:
                shutil.copytree(class_dir, nested / class_dir.name)

        extra_class = nested / "Grape___healthy"
        extra_class.mkdir()
        for group in range(5):
            for view in range(2):
                Image.new(
                    "RGB",
                    (20 + view, 18),
                    color=(30 + group * 20 + view, 120, 50),
                ).save(
                    extra_class / f"leaf-{group}___view-{view}.jpg"
                )

        report = prepare_dataset(self.source, self.output, seed=23)

        self.assertEqual(
            report["class_names"],
            ["Apple___scab", "Grape___healthy", "Tomato___healthy"],
        )
        self.assertEqual(report["totals"]["raw"], 50)
        self.assertEqual(report["totals"]["duplicates_skipped"], 20)
        self.assertEqual(report["totals"]["train"] + report["totals"]["validation"] + report["totals"]["test"], 30)


if __name__ == "__main__":
    unittest.main()
