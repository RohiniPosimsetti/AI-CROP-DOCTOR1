# AI Crop Doctor

AI Crop Doctor is a Flask application for plant-disease image analysis and
agriculture information. It includes a MobileNetV2 training pipeline, image
upload/result/history workflow, Groq-powered agriculture chat and
translation, browser speech controls, and Open-Meteo weather lookup.

> **Project status:** the Flask application includes farmer accounts, private
> detection history, downloadable reports, translation, speech controls, and
> the existing agriculture services. The trained model and class metadata are
> present; an authenticated real-image prediction was verified in the current
> environment. The documented clean install uses Python 3.10 with the pinned
> TensorFlow 2.10.1 package. No placeholder predictions are used.

## What works and what still needs setup

| Area | Verified status |
|---|---|
| Flask startup and main page routes | Tested with Flask's test client; real server smoke test is part of the final verification |
| Crop upload validation and size limits | Tested with invalid, oversized, mocked, and actual model-backed image requests |
| Prediction result, confidence, guidance and SQLite history workflow | Tested with mocked and real model results; this does not establish model accuracy |
| Real MobileNetV2 inference | One actual processed image passed through the trained model and authenticated upload route; no accuracy claim |
| Groq chat and Telugu/English translation | Service/API tested using mocked provider responses; live requests require `GROQ_API_KEY` |
| Disease-result speech | English uses browser SpeechSynthesis; Telugu uses Groq translation and Google Cloud Text-to-Speech (`te-IN-Chirp3-HD-Kore`); live Google credentials are required for an end-to-end cloud test |
| Chatbot speech | Existing browser Web Speech controls remain device-dependent |
| Weather lookup | Existing automated service/API tests pass; no API key is required |
| Responsive styling | Existing responsive styles preserved; no visual browser test was run for the new account/result components |

See [QA test report](docs/test-report.md) for individual test scope, expected
limitations, and what remains unverified.

## Features

- Responsive Flask UI: home, dashboard, detection, results, chatbot, weather,
  and prediction-history pages.
- JPEG, PNG, and WebP upload validation, with request-size and image-pixel
  limits.
- SQLite persistence for successful crop predictions and chat exchanges.
- Farmer registration/login with Werkzeug password hashes, session authentication,
  CSRF-protected forms, and private, owner-scoped detection history and images.
- Downloadable per-detection PDF reports with the original leaf image, model
  confidence, guidance, and an agriculture-expert disclaimer.
- MobileNetV2 transfer-learning scripts using ImageNet weights, CPU limits,
  early stopping, model evaluation reports, and confidence abstention.
- Groq agriculture chat with English/Telugu prompts and session-scoped
  history. API credentials are server-side.
- Telugu/English translation, Google Cloud Telugu audio for disease
  explanations, and optional browser speech recognition/chat speech. Manual
  typing remains available.
- Open-Meteo location lookup and current conditions, with provider-sourced
  temperature, humidity, wind speed, precipitation when available, and condition-based
  general crop-care reminders.

## Architecture

See the [project architecture diagram](docs/architecture.md).

```mermaid
flowchart LR
    Grower[Farmer / Browser]
    UI[Flask templates and static JavaScript]
    Flask[Flask app and API routes]
    Inference[Image validation and MobileNetV2 inference]
    SQLite[(SQLite)]
    Groq[Groq API]
    Translation[Translation service]
    Voice[Browser speech recognition and synthesis]
    OpenMeteo[Open-Meteo geocoding and forecast APIs]
    Dataset[PlantVillage data and preparation]
    Training[CPU MobileNetV2 training]
    Model[(crop_model.keras and class_names.json)]

    Grower --> UI
    UI --> Flask
    UI --> Voice
    Flask --> Inference
    Inference --> Model
    Flask --> SQLite
    Flask --> Groq
    Flask --> Translation
    Translation --> Groq
    Flask --> OpenMeteo
    Dataset --> Training
    Training --> Model
```

### Main project paths

```text
app.py                         Flask application and routes
config.py                      Environment-based configuration
backend/chatbot_service.py     Groq agriculture chat
backend/translation_service.py Groq English/Telugu translation
backend/google_tts_service.py Google Cloud Telugu result audio
backend/voice_service.py       Translation/chat orchestration
backend/weather_service.py     Open-Meteo geocoding and current weather
src/inference_service.py       Upload validation and inference entry point
src/prediction_store.py        SQLite crop prediction storage
src/farmer_store.py            SQLite farmer accounts
backend/chat_store.py          SQLite chat history storage
model/train_model.py           CPU MobileNetV2 training
model/predict.py               Model loading and prediction abstention
scripts/prepare_plantvillage.py PlantVillage preparation
templates/                     Reusable Flask/Jinja pages
templates/login.html           Farmer sign-in
templates/register.html        Farmer registration
static/css/style.css           Shared responsive styling
static/js/                     Frontend, voice, and dashboard weather behavior
tests/                         Unit and integration-style Flask tests
docs/                          Dataset, model, API, architecture and QA docs
```

For Google Cloud Text-to-Speech setup, credential options, and a manual
disease-result audio test, see [Voice assistance](docs/voice-assistance.md).

## Requirements

- Windows 10/11 for the documented native Windows setup.
- Python **3.10** for compatibility with the pinned TensorFlow 2.10.1 CPU
  package.
- Internet access to install dependencies, retrieve ImageNet weights on the
  first training run, call Groq, and retrieve Open-Meteo data.
- Several gigabytes of free disk space for PlantVillage, prepared images, and
  training outputs.
- GPU is not required.

This checkout currently has a Python 3.14 virtual environment. TensorFlow
2.10.1 is not available for that interpreter; do not use that environment to
train or claim real model inference. The commands below create a separate
`.venv310` environment so the existing `.venv` is not overwritten.

## Installation on Windows

Open PowerShell in VS Code and run commands from the project root:

```powershell
Set-Location "C:\Users\HAI\Downloads\AI CROP DOCTOR"
py -0p
py -3.10 --version
py -3.10 -m venv .venv310
.\.venv310\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The `py -3.10 --version` check must succeed before creating the environment.
This checkout currently has only Python 3.14 registered with the Python
launcher. Install the 64-bit Python 3.10 release from
<https://www.python.org/downloads/release/python-31011/>, then reopen the
terminal and confirm `py -3.10 --version` succeeds. Do not install TensorFlow
2.10.1 into Python 3.14.

If PowerShell blocks activation, allow scripts for this terminal only, then
activate the environment again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv310\Scripts\Activate.ps1
```

Confirm the activated interpreter before installing packages:

```powershell
python --version
python -m pip --version
```

The Python version must be 3.10.x. The TensorFlow pin is for native Windows
CPU execution; a GPU is not required.

Create a local environment file without replacing an existing one:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Edit `.env` in VS Code:

```dotenv
SECRET_KEY=replace-with-a-long-random-value
FLASK_DEBUG=0
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=openai/gpt-oss-120b
```

Generate a secret value with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

For Groq chat and translation, set `GROQ_API_KEY` to a key from the Groq
console. Keep `.env` private; it is ignored by Git. Open-Meteo public endpoints
used by the weather feature do not require a key.

Initialize the prediction and chatbot tables in SQLite:

```powershell
python -c 'from config import Config; from src.prediction_store import initialize_database; from backend.chat_store import initialize_chat_store; initialize_database(Config.DATABASE_PATH); initialize_chat_store(Config.DATABASE_PATH); print(f"SQLite ready: {Config.DATABASE_PATH}")'
```

This command is safe to rerun. The app also initializes both stores
automatically at startup. By default, the database is
`instance\crop_doctor.sqlite3`; set `DATABASE_PATH` in `.env` only if you want
to use a different file.

Start Flask from the activated environment:

```powershell
python app.py
```

Open <http://127.0.0.1:5000/>. The default local bind is `127.0.0.1:5000`;
`FLASK_HOST` and `FLASK_PORT` in `.env` can change it. Flask's built-in server is for local development; use a production WSGI server,
HTTPS, a strong persistent `SECRET_KEY`, secure cookies, request limits, and
appropriate retention policies before public deployment.

### Windows troubleshooting

- **`py -3.10` cannot find a runtime:** install 64-bit Python 3.10 from the
  official link above, reopen PowerShell, and check `py -0p`.
- **TensorFlow has no matching distribution / pip tries Python 3.14:** activate
  `.venv310` and verify `python --version` reports 3.10.x before installing
  `requirements.txt`. Recreate the environment with
  `py -3.10 -m venv .venv310` if it was created using another Python version.
- **`Activate.ps1` is blocked:** run the process-scoped execution-policy
  command above; it changes policy for the current PowerShell process only.
- **`ModuleNotFoundError` when starting Flask:** activate `.venv310`, then run
  `python -m pip install -r requirements.txt` from the project root.
- **Prediction reports a missing model or class metadata:** confirm
  `model\crop_model.keras` and `model\class_names.json` exist and that the
  active interpreter is Python 3.10 with the requirements installed. The app
  does not generate fallback or random predictions.
- **Chatbot says its service is not configured:** Groq is optional for local
  startup. Add a valid `GROQ_API_KEY` to `.env` and restart Flask. Weather
  does not need an API key.
- **Port 5000 is already in use:** set `FLASK_PORT=5001` in `.env`, restart
  Flask, and open <http://127.0.0.1:5001/>.
- **SQLite cannot be opened:** ensure the project directory is writable and
  that any custom `DATABASE_PATH` parent directory is writable. The default
  `instance` directory and database are created automatically.

## Dataset preparation and model training

The raw dataset and model artifacts are **not included**. Download and prepare
PlantVillage, then train before enabling genuine disease inference.

1. Extract the downloaded dataset so the class folders are under
   `dataset\PlantVillage\` in the project root:

   ```powershell
   New-Item -ItemType Directory -Force "dataset\PlantVillage" | Out-Null
   ```

   For example, `dataset\PlantVillage\Tomato___Late_blight\` should contain
   image files. A single extra `PlantVillage` wrapper folder is also detected.
2. Validate, count, split, and resize the local images. This command does not
   train the model:

   ```powershell
   .\.venv310\Scripts\python.exe scripts\prepare_local_plantvillage.py
   ```

3. After reviewing the preparation report, train the CPU MobileNetV2 model:

   ```powershell
   .\.venv310\Scripts\python.exe model\train_model.py --batch-size 8
   ```

4. Follow [dataset preparation instructions](docs/dataset-preparation.md) for
   detailed folder expectations and the alternative pinned-archive workflow;
   see [model-training instructions](docs/model-training.md) for evaluation
   and real-image prediction.

The expected artifacts are `model\crop_model.keras` and
`model\class_names.json`. Training produces actual measured metrics only after
the prepared images have been evaluated. Do not report accuracy from the
mocked API tests.

## API documentation

Detailed image upload behavior is documented in
[prediction-api.md](docs/prediction-api.md). Other endpoints:

| Method and path | Purpose |
|---|---|
| `POST /api/predict` | Multipart image field `image`; real inference requires the trained model |
| `GET /api/chat/history` | Read current signed-browser-session chat history |
| `POST /api/chat` | JSON `{ "message": "...", "language": "en" }` or `"te"` |
| `POST /api/chat/clear` | Clear the current browser session's chat |
| `POST /api/translate` | JSON `{ "text": "...", "source_language": "te", "target_language": "en" }` |
| `POST /api/voice/chat` | JSON `{ "message": "...", "input_language": "te", "output_language": "te" }` |
| `GET /api/weather?location=Vijayawada` | Current Open-Meteo conditions for a resolved location |

API and behavior guides: [Chatbot](docs/chatbot.md), [Voice
assistance](docs/voice-assistance.md), and [Weather](docs/weather.md).

## Testing

Run the project tests:

```powershell
.\.venv310\Scripts\python.exe -m unittest discover -s tests -v
```

The service tests mock Groq and disease prediction where appropriate; they
test integration behavior and failure handling, not model accuracy or
third-party response quality. Weather provider parsing is unit-tested with
sample provider-shaped responses, and a live Open-Meteo smoke test is reported
separately. Read [the test report](docs/test-report.md) for measured results
and known blockers.

## Final demonstration checklist

1. Show the home page and navigate Dashboard, Disease detection, Results,
   AI Doctor, Weather, and Prediction history.
2. Show that submitting an invalid image is rejected without creating a
   prediction.
3. For real disease prediction, prepare the real dataset and train the model
   first. Upload a real leaf photo, show its actual confidence and uncertainty
   behavior, and open the stored result/history. Do not use the test mock as a
   model demonstration.
4. For Groq chat and translation, configure a valid local API key. Ask one
   English and one Telugu question and identify the response as live only if
   the configured provider call succeeds.
5. On a browser that supports Web Speech API, allow microphone access over
   localhost or HTTPS. Demonstrate voice recognition, edit the transcript,
   request an answer, and use the speaker control. If no Telugu system voice is
   installed, say so and demonstrate typed Telugu or English speech instead.
6. Search a real location in the weather page and dashboard. Show provider
   observation time and source, and do not infer field conditions from the
   city-level value.
7. Test a narrow mobile viewport and desktop layout. Explain the model,
   credential, device, and external-service prerequisites in
   [the QA report](docs/test-report.md).

## Safety and limitations

- Model confidence is a softmax score, not a calibrated probability. Low
  confidence abstains rather than emitting a disease label.
- PlantVillage is a controlled dataset; its evaluation is not evidence of
  performance on field photos.
- Chatbot guidance is general information, not a confirmed diagnosis.
  Chemical and fertilizer guidance must follow local product labels and
  qualified local agricultural advice.
- Weather values are provider estimates for resolved coordinates, not
  measurements from a farmer's field. General care reminders are not
  crop-specific prescriptions.
- This project has no login/account authorization. Prediction and chat data
  should not be exposed as a public multi-user service without access control
  and retention policies.
