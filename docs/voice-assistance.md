# Disease-result and chatbot voice

The disease-result page uses different speech providers by language:

- **Listen in English** speaks the existing disease explanation with the
  browser's English `SpeechSynthesis` voice.
- **Listen in Telugu** sends the same result explanation through the existing
  Groq English-to-Telugu translation endpoint, then asks the Flask server to
  synthesize that Telugu text with Google Cloud Text-to-Speech. The selected
  voice is `te-IN-Chirp3-HD-Kore`. The browser only receives audio bytes; it
  never receives Google credentials. See Google's
  [supported voice list](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types).
- **Play**, **Pause**, **Resume**, and **Stop** control the active explanation.
  If the browser blocks automatic playback after audio generation, press Play.

The chatbot's existing speech controls still use browser Web Speech APIs and
therefore depend on voices installed or supplied by the user's browser/device.
This Google Cloud integration applies to disease-result explanations.

## Google Cloud setup

1. Select or create a Google Cloud project, enable billing as required for the
   project, and enable the **Cloud Text-to-Speech API** in the Cloud Console.
2. Install and initialize the Google Cloud CLI if it is not already available.
   For local development, use Application Default Credentials (ADC), as
   described in Google's
   [authentication guide](https://docs.cloud.google.com/text-to-speech/docs/authentication):

   ```powershell
   gcloud init
   gcloud auth application-default login
   ```

   Sign in with an account that can use Text-to-Speech in the selected project.
   If Google reports that a quota project is required, set it with
   `gcloud auth application-default set-quota-project YOUR_PROJECT_ID`.
3. In the project's ignored `.env` file, optionally set the voice name:

   ```dotenv
   GOOGLE_TTS_VOICE=te-IN-Chirp3-HD-Kore
   ```

   ADC credentials are discovered by the Google client library automatically.
   Restart Flask after changing credentials.

### Service-account file option

ADC via `gcloud auth application-default login` is preferred for local use. If
you use a service-account key instead, grant only the needed Text-to-Speech
access, store the downloaded JSON in a protected location **outside the project
and outside all public/static folders**, and set only its path in the ignored
`.env` file:

```dotenv
GOOGLE_APPLICATION_CREDENTIALS=C:\Users\YOUR_NAME\AppData\Roaming\Google\ai-crop-doctor-tts.json
GOOGLE_TTS_VOICE=te-IN-Chirp3-HD-Kore
```

Never paste the JSON contents into `.env`, frontend code, or source control.
Do not upload the key to the project. Rotate/revoke a key if it is exposed.

## Install and test

In the activated project virtual environment, install the new dependency and
start Flask:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Sign in, run a disease detection, and select **Listen in Telugu** on its result
page. Groq must be configured for translation, and Google Cloud credentials,
API access, and quota must be configured for audio synthesis. Use the existing
Play/Pause/Resume/Stop controls during playback.

Run the local tests without sending requests to Google:

```powershell
python -m unittest discover -s tests -p test_google_tts.py -v
```

Those tests use a fake Google client to verify the `te-IN` voice request, MP3
response, authentication behavior, and protected Flask endpoint. A live
Google Cloud synthesis is not established by those tests; verify it with the
manual result-page procedure above using your own project credentials.

`POST /api/speech/telugu` accepts JSON containing translated `text` of at most
5,000 UTF-8 bytes, requires a signed-in farmer session and CSRF token, and
returns `audio/mpeg`. It reports
missing configuration with HTTP 503 (`tts_not_configured`), authentication
errors with HTTP 503, quota exhaustion with HTTP 429, and synthesis failures
with HTTP 502. Generated audio is not cached or persisted.
