# AI Crop Doctor QA test report

**Run date:** 2026-12-15  
**Environment:** Windows; workspace `.venv` is Python 3.14.7; Flask 3.1.3,
Flask-WTF 1.3.0, TensorFlow 2.22.0, Pillow 12.3.0, ReportLab 4.5.1, and
uharfbuzz 0.57.0, google-cloud-texttospeech 2.38.0. The project's pinned
TensorFlow 2.10.1 remains intended for the documented Python 3.10 install.
**Test command:** `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`

## Summary

- **52 automated tests passed** across authentication, CSRF, private detection
  records, PDF generation, Google Cloud TTS integration, existing
  chatbot/translation/voice orchestration, weather, and dataset-preparation
  workflows.
- The trained model loaded with all 15 class names. A real processed test image
  was sent through both `predict_image` and an authenticated `/api/predict`
  request; both returned `Tomato_Late_blight` at 99.8% confidence. This is a
  single-image functional check, not an accuracy claim.
- PDF generation passed for an English account and a Telugu farmer name; the
  embedded Noto Sans Telugu font was present in the PDF output.
- JavaScript syntax checks passed for `app.js`, `voice.js`, `weather.js`, and
  `results.js`.
- Live Google Cloud synthesis, live Groq response quality, browser-device
  playback, and broad responsive/browser-engine behavior remain unverified.

## Test evidence by requested area

| Area | Result | Evidence and limits |
|---|---|---|
| Flask application startup | **PASS** | Flask app factory loads the existing model and initializes farmer, prediction, and chat tables; authenticated and public route behavior is tested. |
| Farmer accounts | **PASS** | Registration validation, case-insensitive duplicate email prevention, Werkzeug password hashes, login/logout, session protection, and CSRF rejection are tested. |
| Private detection records | **PASS** | Dashboard/history scoping and cross-farmer result, image, and report access are tested. |
| Crop image upload | **PASS** | Invalid and oversized images are rejected without saving. A real image completed an authenticated upload and prediction; separate tests cover mocked predictor errors and uncertain results. |
| AI disease prediction | **PASS (functional smoke test)** | The existing `model/crop_model.keras` and `class_names.json` loaded. One real processed image returned `Tomato_Late_blight`; this does not establish model accuracy. |
| Prediction confidence | **PASS** | The real model returned 99.8% for the smoke-test image; mocked 0.42 below the 0.60 threshold is abstained and hides disease guidance. Confidence is not calibrated probability. |
| Disease information | **PASS (guidance workflow)** | Symptoms, cautious causes, prevention, and treatment appear in result and PDF workflows. Guidance is general and not an expert-confirmed diagnosis. |
| PDF reports | **PASS** | PDF includes the original uploaded image, farmer, analysis time, crop/disease, confidence, guidance and disclaimer. Cross-owner downloads return 404; Telugu font embedding is checked. |
| SQLite prediction history | **PASS** | Farmer-linked predictions are persisted, listed, rendered, and image-served only to their owner; invalid requests do not create prediction rows. |
| Groq chatbot | **PARTIAL** | API and service behavior passes mocked English/Telugu, organic-farming prompt, context, session isolation, invalid input, rate-limit and provider-failure tests. A live Groq request was not run in this verification. |
| Telugu/English translation | **PARTIAL** | Translation endpoint and Telugu-to-English-to-chat-to-Telugu orchestration pass mocked Groq provider tests. Live translation awaits Groq credentials/provider execution. |
| Voice input/output | **PARTIAL** | Browser UI was exercised using simulated speech recognition, mocked voice-chat HTTP response, and speech synthesis. A physical microphone, permission prompt, and installed device voices were not tested. Browser support varies. |
| Google Cloud Text-to-Speech | **PARTIAL** | Mocked client tests verify the supported `te-IN-Chirp3-HD-Kore` request, MP3 response, credential/authentication handling, and authenticated route. Live Google synthesis was not requested or run. |
| Telugu/English interface | **PASS (server/client workflow)** | Session language persists across navigation, template labels have Telugu translations, the local Noto Sans Telugu font is bundled, and result guidance uses the existing Groq translation service when configured. |
| Disease-result voice-over | **PARTIAL** | English continues to use browser speech; Telugu uses Groq translation and the authenticated Google TTS route. Service, audio response, and controls' JavaScript syntax are checked; actual browser playback and live Google synthesis await credentials and a manual test. |
| Weather API | **PASS (automated service tests)** | Existing weather API/page and dashboard tests continue to pass, including invalid location, provider failures, missing rainfall, and missing wind speed. No live provider request was made in this run. |
| Responsive interface | **NOT BROWSER-VERIFIED** | Responsive breakpoints and mobile styles remain in the existing stylesheet, but no visual browser test was run for these new account/result components. |

## Automated suite breakdown

| Test module | Tests | Result |
|---|---:|---|
| `tests/test_app_workflows.py` | 19 | Pass |
| `tests/test_chatbot.py` | 8 | Pass |
| `tests/test_local_dataset_preparation.py` | 4 | Pass |
| `tests/test_google_tts.py` | 8 | Pass |
| `tests/test_voice.py` | 7 | Pass |
| `tests/test_weather.py` | 6 | Pass |
| **Total** | **52** | **Pass** |

Other checks:

- `node --check static/js/app.js`
- `node --check static/js/voice.js`
- `node --check static/js/weather.js`
- `node --check static/js/results.js`

## Incomplete features / blockers

1. **Model quality has not been evaluated.** The trained artifact and processed
   dataset are present and a real functional prediction was made, but one
   sample is not a validation set or an accuracy metric.
2. **Live Groq chatbot and translations were not exercised.** Automated service
   tests use mocked responses. Telugu result text and Telugu speech explanation
   require a working server-side `GROQ_API_KEY`.
3. **Live TTS and browser playback remain unverified.** Telugu result audio
   requires Google Cloud Text-to-Speech credentials, API access, and quota; it
   no longer depends on a locally installed Telugu browser voice. The English
   result narration and chatbot speech still use device/browser speech voices.
4. **Exhaustive responsive device testing remains incomplete.** No visual
   browser checks were run across screen sizes or browser engines.
5. **Production deployment still needs operational hardening.** Configure a
   persistent strong `SECRET_KEY`, HTTPS with secure cookies, a production
   WSGI server, rate limiting, backups, and retention policies.

## Reproduction

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check .\static\js\app.js
node --check .\static\js\voice.js
node --check .\static\js\weather.js
```

The model smoke test can be repeated by uploading a real processed leaf image
through the authenticated detection page. For live Groq translation and chat,
configure a valid `GROQ_API_KEY` in local `.env`. Do not replace these steps
with the mocks used by automated tests.

For Google Cloud Text-to-Speech credentials and the manual Telugu result-audio
test, follow [Voice assistance](voice-assistance.md).
