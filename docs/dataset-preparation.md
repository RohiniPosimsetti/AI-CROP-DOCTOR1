# PlantVillage dataset preparation

This project uses the **color** PlantVillage images. The upstream Hugging Face
dataset provides train/test image lists and a leaf map. The preparation script
combines those source lists, assigns complete leaf groups to new reproducible
train/validation/test splits, and checks exact duplicate image content before
writing any split.

## Use your downloaded dataset folder

Extract the dataset so its class folders are inside this exact project path:

```text
dataset\PlantVillage\
├── Apple___Apple_scab\
│   ├── image-1.jpg
│   └── ...
├── Tomato___Late_blight\
│   └── ...
└── ...
```

Create the destination from PowerShell at the project root:

```powershell
New-Item -ItemType Directory -Force "dataset\PlantVillage" | Out-Null
```

Each class folder should contain its image files directly. The preparation
script finds class folders recursively, including an extra `PlantVillage`
wrapper, and combines matching class names if the source contains both
top-level and nested copies. Byte-identical files are skipped. Do not mix
unrelated datasets or other folders among the class folders.

If `dataset\PlantVillage\` is absent, the local preparation command uses an
existing project-root `PlantVillage\` folder. You can also choose any source
explicitly with `--source`.

Run this command to inspect, prepare, and split the actual images:

```powershell
.\.venv310\Scripts\python.exe scripts\prepare_local_plantvillage.py
```

The script finds class names from folders, counts images, identifies unreadable
images, skips byte-identical duplicates, resizes readable images to 224×224,
and creates `train`, `validation`, and `test` splits under
`data\processed\plantvillage-224\`. It does not train a model. It writes
`manifest.csv`, `class_counts.json`, `class_names.json`, and
`corrupt_images.csv`; it will not overwrite an existing output folder. Use
`--output` to choose another path.

The default random seed is 42, with 15% of each class's leaf groups assigned
to validation and 15% to test. For PlantVillage filenames in the
`UUID___leaf-tag` format, files sharing the tag are kept together; other
filenames use the portion before `___` as a group. Exact duplicate file
contents are removed before splitting. Check the manifest/report to confirm
the filename-based grouping is appropriate for the dataset you downloaded.

The archive workflow below is an alternative that uses pinned upstream
metadata for leaf grouping.

## Dataset source and attribution

- Dataset: [PlantVillage on Hugging Face](https://huggingface.co/datasets/mohanty/PlantVillage)
- Source repository: [spMohanty/PlantVillage-Dataset](https://github.com/spMohanty/PlantVillage-Dataset)
- Research paper: [Mohanty, Hughes & Salathé (2016)](https://doi.org/10.3389/fpls.2016.01419)
- Dataset card license metadata: CC BY-SA 3.0. Review the upstream terms and
  attribution obligations before redistribution or publication.
- The script pins revision `9e97599868962bd0079b8db4b7f1efa9185fa1e7`. The
  archive is approximately 2.18 GB according to the pinned Hugging Face file
  metadata; allow additional disk space for the prepared JPEG copies.

The script does not download the large archive automatically. Download it from
the pinned Hugging Face revision so you can see and control the large transfer.
If the default archive is absent but an extracted local folder exists, the
legacy `prepare_plantvillage.py` command now uses that folder instead.

## Pinned archive download and setup

Run these commands from the project root in VS Code PowerShell. Python 3.10 is
the project's target because its existing TensorFlow 2.10.1 dependency is
intended for native Windows CPU use.

```powershell
Set-Location "C:\Users\HAI\Downloads\AI CROP DOCTOR"
New-Item -ItemType Directory -Force "data\raw\PlantVillage" | Out-Null
curl.exe -L --fail --retry 5 `
  -o "data\raw\PlantVillage\data.zip" `
  "https://huggingface.co/datasets/mohanty/PlantVillage/resolve/9e97599868962bd0079b8db4b7f1efa9185fa1e7/data.zip?download=true"
```

The first command creates the destination folder. The `curl.exe` command
downloads the pinned archive; do not extract it. The script reads selected
members directly from the ZIP, which avoids creating another full uncompressed
copy. The small split lists and leaf map are downloaded and revision-checked by
the script.

Install the project's dependencies in its Python 3.10 virtual environment if
you have not already done so:

```powershell
py -3.10 -m venv .venv310
.\.venv310\Scripts\python.exe -m pip install --upgrade pip
.\.venv310\Scripts\python.exe -m pip install -r requirements.txt
```

Pillow is already declared in the main requirements file. No GPU or additional
dataset package is required for preparation.

## Prepare and inspect the pinned-archive output

```powershell
.\.venv310\Scripts\python.exe scripts\prepare_plantvillage.py
```

Default paths:

```text
data\raw\PlantVillage\data.zip
data\raw\PlantVillage\metadata\
data\processed\plantvillage-224\
```

To select a different output path, split seed, or validation fraction:

```powershell
.\.venv310\Scripts\python.exe scripts\prepare_plantvillage.py `
  --output "data\processed\plantvillage-224-seed99" `
  --seed 99 `
  --validation-fraction 0.15
```

An existing output directory is never overwritten. Choose a new `--output`
path if one already exists.

The output is organized for Keras directory loading. Each class folder name
contains both crop and disease, for example
`train\Apple___Apple_scab\`. The same class folders appear in validation and
test:

```text
plantvillage-224\
├── train\<Crop___Disease>\<sha256>.jpg
├── validation\<Crop___Disease>\<sha256>.jpg
├── test\<Crop___Disease>\<sha256>.jpg
├── manifest.csv
├── class_counts.json
└── corrupt_images.csv
```

`class_counts.json` and the command output report counts measured from the
images actually prepared; no counts are prefilled or estimated. The manifest
records crop, disease, leaf group, source format and dimensions, split, and
output path. `corrupt_images.csv` records unreadable or unsupported images
that were skipped. A missing archive, checksum mismatch, split overlap,
conflicting duplicate, or a class missing from any split stops preparation
with an error instead of silently reporting success.

## Split and leakage controls

- Both pinned upstream lists are used as the source inventory. The groups are
  repartitioned because the supplied leaf-map/fallback identifiers can occur
  on both sides of those lists; retaining that boundary would risk leakage.
- The generated test split is therefore a new grouped holdout, not the
  upstream benchmark test split. Use the same revision and seed when
  reproducing this project's evaluation; do not compare it as if it were the
  upstream published benchmark split.
- The default split assigns about 70% of leaf groups to train, 15% to
  validation, and 15% to test. Assignment is seeded, deterministic, and
  stratified within each class. Each class must have at least three valid leaf
  groups to populate all splits.
- Every image associated with a class/leaf-group key stays in the same split.
  SHA-256 checks deduplicate byte-identical images and reject identical bytes
  with conflicting class labels before split assignment.
- Image hashes catch byte-identical duplicates, not near-duplicates. The
  upstream leaf grouping is the primary safeguard against multiple images of
  the same physical leaf crossing splits.
- Validation and test fractions can be changed with `--validation-fraction`
  and `--test-fraction`; they must sum to less than one.
- The exact final image counts depend on the downloaded revision and any
  corrupted/duplicate images found; use the generated report rather than
  copying counts from a tutorial.

## CPU-friendly training input and augmentation

Use the helper in `src/data_pipeline.py` when the model training stage begins:

```python
from src.data_pipeline import make_datasets

datasets = make_datasets("data/processed/plantvillage-224", batch_size=16, seed=42)
train_ds = datasets.train
validation_ds = datasets.validation
test_ds = datasets.test
class_names = datasets.class_names
```

It uses batches of 16 by default and prefetches one batch to limit memory use.
Random flips, small rotations, zoom, and contrast augmentation are applied
on-the-fly to training batches only; validation and test images are not
augmented. All splits are transformed using MobileNetV2's expected input
preprocessing. Keep the generated test split for final evaluation and do not
tune model choices against its results.
