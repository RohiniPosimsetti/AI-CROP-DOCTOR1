# MobileNetV2 training and prediction

## Requirements

Use the project's Python 3.10 virtual environment on native Windows. The
project pins TensorFlow 2.10.1 for native Windows CPU support. The scripts
disable CUDA and limit TensorFlow/OMP worker threads to reduce contention on a
CPU-only laptop.

Prepare your local PlantVillage dataset first by following the local-folder
workflow in [dataset-preparation.md](./dataset-preparation.md). Training
requires actual images in these three directories:

```text
data\processed\plantvillage-224\train\
data\processed\plantvillage-224\validation\
data\processed\plantvillage-224\test\
```

The training script stops with an explicit error if the prepared splits are
missing. It never substitutes generated images or synthetic metrics.

## Install training dependencies

From the project root:

```powershell
.\.venv310\Scripts\python.exe -m pip install -r requirements.txt
```

The first training run needs internet access so Keras can download MobileNetV2
ImageNet weights. No GPU is required.

## Train

```powershell
.\.venv310\Scripts\python.exe model\train_model.py --batch-size 8
```

Defaults are batch size 16, up to 20 epochs, random seed 42, Adam learning
rate 0.001, and early-stopping patience 5 on validation loss. The
ImageNet-pretrained MobileNetV2 backbone is frozen and a small classification
head is trained. The best validation-loss checkpoint is saved at
`model\crop_model.keras`. With the project's TensorFlow 2.10 pin, this path is
written as a loadable HDF5-format Keras model; the temporary best-epoch
checkpoint is removed after successful test evaluation.

For a more memory-constrained laptop, reduce the batch size:

```powershell
.\.venv310\Scripts\python.exe model\train_model.py --batch-size 8
```

Adjust epochs/patience if needed:

```powershell
.\.venv310\Scripts\python.exe model\train_model.py `
  --batch-size 8 `
  --epochs 30 `
  --patience 6 `
  --seed 42
```

Training will not overwrite existing outputs unless explicitly requested:

```powershell
.\.venv310\Scripts\python.exe model\train_model.py --overwrite
```

The script evaluates the selected best checkpoint on the generated test split
after training and writes actual metrics only after model inference completes.
Outputs:

```text
model\crop_model.keras
model\class_names.json
model\reports\accuracy.png
model\reports\loss.png
model\reports\confusion_matrix.png
model\reports\confusion_matrix.csv
model\reports\classification_report.txt
model\reports\training_history.json
```

The exact sorted class order is saved in `model\class_names.json` and reused
by inference. Training augmentation applies only to training images; uploaded,
validation, and test images use the same 224×224 MobileNetV2 preprocessing.
The classification report uses the model's highest-scoring class for standard
per-class metrics and separately records how many test samples fall below the
uncertainty threshold. Softmax scores are not calibrated probabilities.

## Predict a real leaf image

```powershell
.\.venv310\Scripts\python.exe model\predict.py "C:\path\to\your\leaf.jpg"
```

The script prints JSON containing the predicted crop/disease class and
confidence. Below the default 0.60 confidence threshold, it abstains: both
`predicted_class` and `top_candidate` are `null`, so it does not assert a
disease. This confidence cutoff is a cautious starting heuristic, not a
calibrated or clinically validated threshold. A high score is not proof of
disease; confirm important decisions with a qualified local agricultural
expert.

To change the cutoff:

```powershell
.\.venv310\Scripts\python.exe model\predict.py "C:\path\to\your\leaf.jpg" `
  --confidence-threshold 0.70
```

## Evaluation limitations

PlantVillage is a controlled image dataset. Test results are meaningful only
for the actual images in this project's prepared test split and do not by
themselves establish performance on field photos, unseen crops, or real-world
conditions. No accuracy or report should be quoted until the training command
has completed on the downloaded dataset.
