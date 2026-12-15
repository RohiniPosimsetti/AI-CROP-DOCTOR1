# AI Crop Doctor architecture

```mermaid
flowchart LR
    Farmer[Farmer]
    Browser[Responsive Flask/Jinja UI]
    JS[Frontend JavaScript]
    Flask[Flask routes and configuration]
    Upload[Image validation]
    Inference[MobileNetV2 predictor]
    SQLite[(SQLite farmers, predictions and chat history)]
    Groq[Groq API]
    Translator[Groq translation service]
    Voice[Browser Web Speech API]
    GoogleTTS[Google Cloud Text-to-Speech]
    Weather[Open-Meteo geocoding and forecast]
    Dataset[PlantVillage archive]
    Prepare[Validation, resize and grouped split]
    Train[CPU MobileNetV2 transfer learning]
    Artifacts[(crop_model.keras and class_names.json)]

    Farmer --> Browser
    Browser --> JS
    Browser --> Flask
    JS --> Voice
    Flask --> Upload --> Inference --> Artifacts
    Flask --> SQLite
    Flask --> Groq
    Flask --> Translator --> Groq
    JS --> Flask
    Flask --> GoogleTTS
    Flask --> Weather
    Dataset --> Prepare --> Train --> Artifacts
```

## Request flows

### Crop image

`Browser upload -> Flask file/size checks -> decoded image format and pixel
validation -> trained MobileNetV2 -> confidence threshold -> SQLite record and
stored image -> result page / history`

The trained model and exact class-name metadata are stored in
`model/crop_model.keras` and `model/class_names.json`. The classifier uses the
existing MobileNetV2 preprocessing and abstains when confidence is below the
configured threshold. If the TensorFlow runtime or either artifact is
unavailable, valid image uploads return `503 model_unavailable`.

### Chat and translation

`Browser -> Flask -> server-side Groq SDK -> SQLite conversation history`

The voice route translates a Telugu question to English, uses the agriculture
chat service, and translates the assistant answer to the selected output
language. The Groq key is read from the root `.env` and is never embedded in page
markup. Browser speech input/output is provided by Web Speech APIs and depends
on browser/device support. For disease-result playback, English uses browser
speech synthesis; Telugu text is translated by Groq in the existing browser
flow, then sent to the authenticated Flask audio endpoint and synthesized by
Google Cloud Text-to-Speech using a `te-IN` voice. Google credentials remain
server-side.

### Weather

`Location text -> Flask weather service -> Open-Meteo geocoding -> Open-Meteo
current forecast -> verified fields and general guidance -> weather page or
dashboard`

The current provider endpoints are unauthenticated public endpoints; no
weather secret is needed. Provider errors and missing values are surfaced as
unavailable, not replaced with sample readings.

## Accounts and private detections

Farmer profiles and password hashes are stored in SQLite under `instance/`.
Detection rows reference their owner; dashboard summaries, history, result
pages, uploaded images, and PDF reports are filtered by the authenticated
farmer. Existing unowned prediction rows are not exposed to any account.
Uploaded images remain under `instance/uploads/`; report PDFs are generated on
demand and are not persisted.

The chat conversation identifier and farmer login are held in signed Flask
sessions. Authentication forms and unsafe API requests use CSRF protection.
Deploy behind HTTPS with a strong persistent `SECRET_KEY`, secure cookies, a
production WSGI server, and suitable data-retention controls.
