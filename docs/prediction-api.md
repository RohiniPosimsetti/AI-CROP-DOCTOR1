# Crop prediction API and stored results

## Upload API

`POST /api/predict` requires an authenticated farmer session and a valid CSRF
token. It accepts `multipart/form-data` with an `image` field (the browser form
also accepts `leaf_image`). It accepts JPEG, PNG, and WebP image content,
independently checks the decoded format, limits the whole request to 10 MB, and
rejects images above the configured 25-million-pixel ceiling.

On success, the trained model output is stored and the response is HTTP 201.
The response contains a prediction ID, result-page URL, original filename,
class/crop/disease names, confidence, uncertainty flag, image URL, and
symptom/cause/prevention/treatment guidance. Real values are returned only
after inference with the trained model. Predictions below
`CONFIDENCE_THRESHOLD` are stored as uncertain with no disease class returned.

Error responses use JSON for the API: `400 invalid_image`, `413 file_too_large`,
`503 model_unavailable` or `model_runtime_unavailable`, and `500
prediction_failed`; unauthenticated requests receive `401 login_required`.
Uploads are stored under `instance/uploads/` only after a successful model
response. SQLite metadata is stored in `instance/crop_doctor.sqlite3`.

## Farmer accounts and private records

Register at `/register` and sign in at `/login`. Farmer passwords are stored as
Werkzeug hashes. The session identifies the owner for the dashboard, detection
workflow, `/results`, `/results/<prediction UUID>`, `/history`,
`/uploads/<prediction UUID>`, and `/reports/<prediction UUID>`. A record owned
by another farmer is returned as not found. Existing predictions without an
owner are not exposed to any account.

The browser sends the Flask-WTF token in `X-CSRFToken` for unsafe API requests.
For manual API use, sign in with a browser session and provide the CSRF token
from the page's `meta[name="csrf-token"]`; do not disable CSRF protection.
`GET /reports/<prediction UUID>` generates and downloads that farmer's PDF in
memory. It is not persisted on the server.


## Model files

The inference endpoint requires both:

```text
model/crop_model.keras
model/class_names.json
```

These trained artifacts are present in this project. Flask loads the model and
reads the class names during application startup, then verifies that the model
output count matches the class-name list. The detection page reports ready
only after this validation succeeds. If either artifact or the TensorFlow
runtime is missing, check the startup log; the rest of the website remains
available, but prediction requests return `503 model_unavailable`. The class
ordering in `class_names.json` must remain paired with the trained model.

Start Flask after installing the project's dependencies:

```powershell
.\.venv\Scripts\python.exe app.py
```

The browser upload form uses `multipart/form-data` to submit to `/api/predict`
and redirects to the saved result on success. If JavaScript is unavailable, the
same form posts to `/detect`. File selection and preview do not depend on the
model being available; analysis reports a model error and never creates a
prediction when inference cannot run.
