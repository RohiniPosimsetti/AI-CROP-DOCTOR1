import logging
import os
from pathlib import Path
import re
import secrets
import uuid
from functools import wraps
from io import BytesIO
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

from flask import (
    Flask,
    current_app,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    send_file,
    url_for,
    Response,
)
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from flask_wtf.csrf import CSRFProtect

from config import Config
from src.farmer_store import (
    create_farmer,
    get_farmer_by_email,
    get_farmer_by_id,
    initialize_farmer_store,
)
from backend.chat_store import (
    clear_chat_history,
    get_chat_history,
    initialize_chat_store,
    save_chat_exchange,
)
from backend.chatbot_service import (
    MAX_MESSAGE_LENGTH,
    ChatbotAuthenticationError,
    ChatbotError,
    ChatbotNotConfiguredError,
    ChatbotRateLimitError,
    ChatbotProviderError,
    GroqChatService,
)
from backend.translation_service import (
    MAX_TRANSLATION_LENGTH,
    GroqTranslationService,
    TranslationAuthenticationError,
    TranslationError,
    TranslationNotConfiguredError,
    TranslationProviderError,
    TranslationRateLimitError,
)
from backend.voice_service import VoiceAssistantService
from backend.google_tts_service import (
    MAX_TTS_TEXT_BYTES,
    GoogleTextToSpeechService,
    TextToSpeechAuthenticationError,
    TextToSpeechNotConfiguredError,
    TextToSpeechProviderError,
    TextToSpeechRateLimitError,
    TextToSpeechResponseError,
)
from backend.weather_service import (
    MAX_LOCATION_LENGTH,
    OpenMeteoWeatherService,
    WeatherDataError,
    WeatherLocationNotFoundError,
    WeatherProviderError,
)
from model.disease_guidance import get_guidance
from model.predict import ModelLoadError, load_model_bundle
from src.inference_service import UploadValidationError, predict_uploaded_image
from src.prediction_store import (
    create_prediction,
    get_prediction,
    get_summary,
    initialize_database,
    list_predictions,
)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if getattr(g, "farmer", None) is None:
            if request.path.startswith("/api/"):
                return jsonify(
                    {"error": "Sign in to access this resource.", "code": "login_required"}
                ), 401
            return redirect(url_for("login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)

    return wrapped


def _safe_local_redirect(target: str | None) -> str:
    if (
        target
        and target.startswith("/")
        and not target.startswith("//")
        and "\\" not in target
        and not urlsplit(target).netloc
    ):
        return target
    return url_for("dashboard")


def _safe_path(target: str | None) -> str:
    if (
        target
        and target.startswith("/")
        and not target.startswith("//")
        and "\\" not in target
        and not urlsplit(target).netloc
    ):
        return target
    return url_for("home")


def _registration_error(key: str) -> str:
    messages = {
        "en": {
            "name": "Enter your full name (up to 100 characters).",
            "email": "Enter a valid email address.",
            "mobile": "Enter a valid mobile number with 7 to 15 digits.",
            "password": "Password must be between 8 and 128 characters.",
            "confirm": "Passwords do not match.",
            "duplicate": "An account with that email already exists.",
            "registered": "Registration complete. Please sign in.",
            "login": "Email or password is incorrect.",
            "signed_out": "You have been signed out.",
            "language": "Choose English or Telugu.",
        },
        "te": {
            "name": "మీ పూర్తి పేరును నమోదు చేయండి (గరిష్ఠంగా 100 అక్షరాలు).",
            "email": "చెల్లుబాటు అయ్యే ఇమెయిల్ చిరునామాను నమోదు చేయండి.",
            "mobile": "7 నుండి 15 అంకెలతో సరైన మొబైల్ నంబర్‌ను నమోదు చేయండి.",
            "password": "పాస్‌వర్డ్ 8 నుండి 128 అక్షరాల మధ్య ఉండాలి.",
            "confirm": "పాస్‌వర్డ్‌లు సరిపోలలేదు.",
            "duplicate": "ఈ ఇమెయిల్‌తో ఇప్పటికే ఖాతా ఉంది.",
            "registered": "నమోదు పూర్తయింది. దయచేసి లాగిన్ చేయండి.",
            "login": "ఇమెయిల్ లేదా పాస్‌వర్డ్ సరైంది కాదు.",
            "signed_out": "మీరు లాగ్ అవుట్ అయ్యారు.",
            "language": "ఇంగ్లీష్ లేదా తెలుగును ఎంచుకోండి.",
        },
    }
    return messages.get(session.get("language", "en"), messages["en"])[key]


def create_app(test_config=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.config.setdefault("WTF_CSRF_ENABLED", not app.testing)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    initialize_farmer_store(app.config["DATABASE_PATH"])
    initialize_database(app.config["DATABASE_PATH"])
    initialize_chat_store(app.config["DATABASE_PATH"])
    csrf = CSRFProtect()
    csrf.init_app(app)
    app.extensions["chatbot_service"] = GroqChatService(
        app.config["GROQ_API_KEY"],
        app.config["GROQ_MODEL"],
    )
    app.extensions["translation_service"] = GroqTranslationService(
        app.config["GROQ_API_KEY"],
        app.config["GROQ_MODEL"],
    )
    app.extensions["voice_service"] = VoiceAssistantService(
        app.extensions["translation_service"],
        app.extensions["chatbot_service"],
    )
    app.extensions["google_tts_service"] = GoogleTextToSpeechService(
        app.config["GOOGLE_TTS_VOICE"],
    )
    app.extensions["weather_service"] = OpenMeteoWeatherService()

    @app.before_request
    def load_current_farmer():
        farmer_id = session.get("farmer_id")
        g.farmer = (
            get_farmer_by_id(app.config["DATABASE_PATH"], farmer_id)
            if isinstance(farmer_id, str)
            else None
        )
        if farmer_id and g.farmer is None:
            session.pop("farmer_id", None)
        if session.get("language") not in {"en", "te"}:
            session["language"] = "en"

    @app.context_processor
    def inject_user_context():
        return {
            "current_farmer": getattr(g, "farmer", None),
            "current_language": session.get("language", "en"),
        }

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        model, class_names = load_model_bundle(
            app.config["MODEL_PATH"],
            app.config["CLASS_NAMES_PATH"],
        )
    except (FileNotFoundError, ImportError, OSError, ModelLoadError) as error:
        app.extensions["disease_model_ready"] = False
        app.extensions["disease_model_error"] = str(error)
        app.logger.warning("Trained disease model unavailable at startup: %s", error)
    else:
        app.extensions["disease_model_ready"] = True
        app.extensions["disease_model"] = model
        app.extensions["disease_class_names"] = class_names
        app.extensions["disease_model_error"] = None
        app.logger.info(
            "Loaded trained disease model with %d classes from %s",
            len(class_names),
            app.config["MODEL_PATH"],
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if g.farmer is not None:
            return redirect(url_for("dashboard"))
        values = {
            "full_name": request.form.get("full_name", "").strip(),
            "email": request.form.get("email", "").strip().lower(),
            "mobile_number": request.form.get("mobile_number", "").strip(),
        }
        if request.method == "POST":
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            if not values["full_name"] or len(values["full_name"]) > 100:
                flash(_registration_error("name"), "error")
            elif (
                len(values["email"]) > 254
                or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", values["email"])
            ):
                flash(_registration_error("email"), "error")
            else:
                digits = re.sub(r"\D", "", values["mobile_number"])
                if (
                    not re.fullmatch(r"\+?[0-9][0-9 ()-]{5,19}", values["mobile_number"])
                    or not 7 <= len(digits) <= 15
                ):
                    flash(_registration_error("mobile"), "error")
                elif not 8 <= len(password) <= 128:
                    flash(_registration_error("password"), "error")
                elif password != confirm_password:
                    flash(_registration_error("confirm"), "error")
                else:
                    mobile_number = ("+" if values["mobile_number"].startswith("+") else "") + digits
                    farmer_id = create_farmer(
                        app.config["DATABASE_PATH"],
                        full_name=values["full_name"],
                        email=values["email"],
                        mobile_number=mobile_number,
                        password_hash=generate_password_hash(password),
                    )
                    if farmer_id is None:
                        flash(_registration_error("duplicate"), "error")
                    else:
                        flash(_registration_error("registered"), "success")
                        return redirect(url_for("login", email=values["email"]))
        return render_template(
            "register.html",
            active_page="register",
            values=values,
        )

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.farmer is not None:
            return redirect(url_for("dashboard"))
        email = request.form.get("email", request.args.get("email", "")).strip().lower()
        if request.method == "POST":
            farmer = get_farmer_by_email(app.config["DATABASE_PATH"], email)
            password = request.form.get("password", "")
            if (
                farmer is None
                or len(password) > 128
                or not check_password_hash(farmer["password_hash"], password)
            ):
                flash(_registration_error("login"), "error")
            else:
                preferred_language = session.get("language", "en")
                session.clear()
                session["farmer_id"] = farmer["id"]
                session["language"] = preferred_language
                session.permanent = True
                return redirect(_safe_local_redirect(request.form.get("next")))
        return render_template(
            "login.html",
            active_page="login",
            email=email,
            next_url=_safe_local_redirect(request.args.get("next")),
        )

    @app.post("/logout")
    @login_required
    def logout():
        session.clear()
        flash(_registration_error("signed_out"), "success")
        return redirect(url_for("home"))

    @app.post("/language")
    def set_language():
        language = request.form.get("language")
        if language not in {"en", "te"}:
            flash(_registration_error("language"), "error")
        else:
            session["language"] = language
        return redirect(_safe_path(request.form.get("next")))

    @app.get("/")
    def home():
        return render_template(
            "index.html",
            active_page="",
            disease_model_ready=app.extensions["disease_model_ready"],
            chatbot_ready=bool(app.config["GROQ_API_KEY"]),
        )

    @app.get("/dashboard")
    @login_required
    def dashboard():
        return render_template(
            "dashboard.html",
            active_page="dashboard",
            summary=get_summary(app.config["DATABASE_PATH"], g.farmer["id"]),
            recent_predictions=list_predictions(
                app.config["DATABASE_PATH"],
                limit=5,
                farmer_id=g.farmer["id"],
            ),
            chatbot_ready=bool(app.config["GROQ_API_KEY"]),
        )

    @app.route("/detect", methods=["GET", "POST"])
    @login_required
    def detect():
        if request.method == "POST":
            try:
                prediction_id = process_upload()
            except UploadValidationError as error:
                flash(str(error), "error")
            except (FileNotFoundError, ModelLoadError):
                flash(
                    "The trained disease model is unavailable. No prediction was saved.",
                    "error",
                )
            except RequestEntityTooLarge:
                flash("Upload is too large. Maximum image size is 10 MB.", "error")
            except (ImportError, ModuleNotFoundError) as error:
                app.logger.error("Model runtime is unavailable: %s", error)
                flash(
                    "Disease prediction is unavailable because the model runtime is "
                    "not installed.",
                    "error",
                )
            except Exception:
                app.logger.exception("Crop image prediction failed")
                flash(
                    "The image could not be analyzed. No prediction was saved.",
                    "error",
                )
            else:
                return redirect(url_for("prediction_result", prediction_id=prediction_id))

        model_ready = app.extensions["disease_model_ready"]
        return render_template(
            "detect.html",
            active_page="detect",
            model_ready=model_ready,
        )

    @app.post("/api/predict")
    @login_required
    def predict_api():
        try:
            prediction_id = process_upload()
        except UploadValidationError as error:
            return jsonify({"error": str(error), "code": "invalid_image"}), 400
        except (FileNotFoundError, ModelLoadError):
            return jsonify(
                {
                    "error": "The trained crop model is unavailable. No prediction was saved.",
                    "code": "model_unavailable",
                }
            ), 503
        except RequestEntityTooLarge:
            return jsonify(
                {
                    "error": "Upload is too large. Maximum image size is 10 MB.",
                    "code": "file_too_large",
                }
            ), 413
        except (ImportError, ModuleNotFoundError) as error:
            app.logger.error("Model runtime is unavailable: %s", error)
            return jsonify(
                {
                    "error": "The TensorFlow model runtime is not installed.",
                    "code": "model_runtime_unavailable",
                }
            ), 503
        except Exception:
            app.logger.exception("API crop image prediction failed")
            return jsonify(
                {
                    "error": "The image could not be analyzed. No prediction was saved.",
                    "code": "prediction_failed",
                }
            ), 500

        record = get_prediction(
            app.config["DATABASE_PATH"],
            prediction_id,
            farmer_id=g.farmer["id"],
        )
        if record is None:
            app.logger.error("Saved prediction %s could not be reloaded", prediction_id)
            return jsonify(
                {"error": "Prediction was saved but could not be loaded.", "code": "storage_error"}
            ), 500
        return jsonify(
            {
                "id": prediction_id,
                "result_url": url_for("prediction_result", prediction_id=prediction_id),
                "prediction": serialize_prediction(record),
            }
        ), 201

    @app.get("/results")
    @login_required
    def results():
        predictions = list_predictions(
            app.config["DATABASE_PATH"],
            limit=100,
            farmer_id=g.farmer["id"],
        )
        latest = predictions[0] if predictions else None
        return render_template(
            "results.html",
            active_page="results",
            prediction=build_result_context(latest) if latest else None,
        )

    @app.get("/results/<uuid:prediction_id>")
    @login_required
    def prediction_result(prediction_id):
        record = get_prediction(
            app.config["DATABASE_PATH"],
            str(prediction_id),
            farmer_id=g.farmer["id"],
        )
        if record is None:
            return render_template("404.html"), 404
        return render_template(
            "results.html",
            active_page="results",
            prediction=build_result_context(record),
        )

    @app.get("/uploads/<uuid:prediction_id>")
    @login_required
    def uploaded_image(prediction_id):
        record = get_prediction(
            app.config["DATABASE_PATH"],
            str(prediction_id),
            farmer_id=g.farmer["id"],
        )
        if record is None:
            return render_template("404.html"), 404
        image_path = Path(record["image_path"]).resolve()
        upload_root = app.config["UPLOAD_FOLDER"].resolve()
        if image_path.parent != upload_root or not image_path.is_file():
            app.logger.error("Stored upload path is missing or invalid for %s", prediction_id)
            return render_template("404.html"), 404
        return send_file(image_path, mimetype=record["mime_type"], conditional=True)

    @app.get("/reports/<uuid:prediction_id>")
    @login_required
    def download_report(prediction_id):
        record = get_prediction(
            app.config["DATABASE_PATH"],
            str(prediction_id),
            farmer_id=g.farmer["id"],
        )
        if record is None:
            return render_template("404.html"), 404
        image_path = Path(record["image_path"]).resolve()
        if image_path.parent != app.config["UPLOAD_FOLDER"].resolve() or not image_path.is_file():
            app.logger.error("Stored report image is missing or invalid for %s", prediction_id)
            return render_template("404.html"), 404
        pdf = _create_pdf_report(record, g.farmer, image_path)
        return send_file(
            BytesIO(pdf),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"AI-Crop-Doctor-report-{prediction_id}.pdf",
        )

    @app.route("/chatbot", methods=["GET", "POST"])
    def chatbot():
        _get_conversation_id()
        return render_template(
            "chatbot.html",
            active_page="chatbot",
            chatbot_ready=bool(app.config["GROQ_API_KEY"]),
            voice_chat_url=url_for("voice_chat_api"),
        )

    @app.get("/api/chat/history")
    def chat_history_api():
        return jsonify(
            {
                "messages": get_chat_history(
                    app.config["DATABASE_PATH"],
                    _get_conversation_id(),
                )
            }
        )

    @app.post("/api/chat")
    def chat_api():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Send a JSON request.", "code": "invalid_request"}), 400
        message = data.get("message")
        language = data.get("language", "en")
        if not isinstance(message, str) or not message.strip():
            return jsonify({"error": "Enter a question before sending.", "code": "empty_message"}), 400
        if len(message) > MAX_MESSAGE_LENGTH:
            return jsonify(
                {
                    "error": f"Keep messages under {MAX_MESSAGE_LENGTH} characters.",
                    "code": "message_too_long",
                }
            ), 400
        if not isinstance(language, str) or language not in {"en", "te"}:
            return jsonify(
                {"error": "Choose English or Telugu.", "code": "unsupported_language"}
            ), 400

        conversation_id = _get_conversation_id()
        history = get_chat_history(app.config["DATABASE_PATH"], conversation_id)
        service = app.extensions["chatbot_service"]
        try:
            answer = service.reply(message, history, language)
            save_chat_exchange(
                app.config["DATABASE_PATH"],
                conversation_id,
                message.strip(),
                answer,
                language,
            )
        except ChatbotNotConfiguredError as error:
            return jsonify(
                {"error": str(error), "code": "chatbot_not_configured"}
            ), 503
        except ChatbotAuthenticationError as error:
            app.logger.warning("Groq rejected the agriculture-chat API key")
            return jsonify(
                {"error": str(error), "code": "chatbot_auth_error"}
            ), 503
        except ChatbotRateLimitError as error:
            app.logger.warning("Groq agriculture-chat request was rate limited")
            return jsonify(
                {"error": str(error), "code": "chatbot_rate_limited"}
            ), 429
        except ChatbotProviderError as error:
            app.logger.exception("Groq agriculture-chat request failed")
            return jsonify(
                {"error": str(error), "code": "chatbot_provider_error"}
            ), 502
        except ChatbotError as error:
            app.logger.exception("Groq agriculture-chat response was unusable")
            return jsonify(
                {"error": str(error), "code": "chatbot_response_error"}
            ), 502

        updated_history = get_chat_history(app.config["DATABASE_PATH"], conversation_id)
        return jsonify({"reply": answer, "messages": updated_history}), 200

    @app.post("/api/translate")
    def translate_api():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Send a JSON request.", "code": "invalid_request"}), 400
        text = data.get("text")
        source_language = data.get("source_language")
        target_language = data.get("target_language")
        if not isinstance(text, str) or not text.strip():
            return jsonify({"error": "Enter text to translate.", "code": "empty_text"}), 400
        if len(text) > MAX_TRANSLATION_LENGTH:
            return jsonify(
                {
                    "error": f"Keep text under {MAX_TRANSLATION_LENGTH} characters.",
                    "code": "text_too_long",
                }
            ), 400
        if (
            not isinstance(source_language, str)
            or source_language not in {"en", "te"}
            or not isinstance(target_language, str)
            or target_language not in {"en", "te"}
        ):
            return jsonify(
                {"error": "Choose English and Telugu as the translation languages.", "code": "unsupported_language"}
            ), 400

        try:
            translated_text = app.extensions["translation_service"].translate(
                text,
                source_language,
                target_language,
            )
        except TranslationNotConfiguredError as error:
            return jsonify({"error": str(error), "code": "translation_not_configured"}), 503
        except TranslationAuthenticationError as error:
            app.logger.warning("Groq rejected the translation API key")
            return jsonify({"error": str(error), "code": "translation_auth_error"}), 503
        except TranslationRateLimitError as error:
            app.logger.warning("Groq translation request was rate limited")
            return jsonify(
                {"error": str(error), "code": "translation_rate_limited"}
            ), 429
        except TranslationProviderError as error:
            app.logger.exception("Groq text translation failed")
            return jsonify({"error": str(error), "code": "translation_provider_error"}), 502
        except TranslationError as error:
            app.logger.exception("Groq returned an unusable translation")
            return jsonify({"error": str(error), "code": "translation_response_error"}), 502
        return jsonify({"translation": translated_text}), 200

    @app.post("/api/speech/telugu")
    @login_required
    def telugu_speech_api():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(
                {"error": "Send a JSON request.", "code": "invalid_request"}
            ), 400
        text = data.get("text")
        if not isinstance(text, str) or not text.strip():
            return jsonify(
                {"error": "Enter Telugu text to synthesize.", "code": "empty_text"}
            ), 400
        if len(text.encode("utf-8")) > MAX_TTS_TEXT_BYTES:
            return jsonify(
                {
                    "error": f"Keep Telugu text under {MAX_TTS_TEXT_BYTES} UTF-8 bytes.",
                    "code": "text_too_long",
                }
            ), 400

        try:
            audio_content = app.extensions["google_tts_service"].synthesize(text)
        except TextToSpeechNotConfiguredError as error:
            return jsonify(
                {"error": str(error), "code": "tts_not_configured"}
            ), 503
        except TextToSpeechAuthenticationError as error:
            app.logger.warning("Google Cloud Text-to-Speech authentication failed")
            return jsonify(
                {"error": str(error), "code": "tts_authentication_error"}
            ), 503
        except TextToSpeechRateLimitError as error:
            app.logger.warning("Google Cloud Text-to-Speech quota was exhausted")
            return jsonify({"error": str(error), "code": "tts_rate_limited"}), 429
        except TextToSpeechResponseError as error:
            app.logger.warning("Google Cloud Text-to-Speech returned no audio")
            return jsonify({"error": str(error), "code": "tts_empty_response"}), 502
        except TextToSpeechProviderError as error:
            app.logger.warning("Google Cloud Text-to-Speech request failed")
            return jsonify({"error": str(error), "code": "tts_provider_error"}), 502

        return Response(
            audio_content,
            mimetype="audio/mpeg",
            headers={
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.post("/api/voice/chat")
    def voice_chat_api():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Send a JSON request.", "code": "invalid_request"}), 400
        message = data.get("message")
        input_language = data.get("input_language", "en")
        output_language = data.get("output_language", "en")
        if not isinstance(message, str) or not message.strip():
            return jsonify({"error": "Enter a question before sending.", "code": "empty_message"}), 400
        if len(message) > MAX_MESSAGE_LENGTH:
            return jsonify(
                {
                    "error": f"Keep messages under {MAX_MESSAGE_LENGTH} characters.",
                    "code": "message_too_long",
                }
            ), 400
        if (
            not isinstance(input_language, str)
            or input_language not in {"en", "te"}
            or not isinstance(output_language, str)
            or output_language not in {"en", "te"}
        ):
            return jsonify(
                {"error": "Choose English or Telugu for voice assistance.", "code": "unsupported_language"}
            ), 400

        conversation_id = _get_conversation_id()
        history = get_chat_history(app.config["DATABASE_PATH"], conversation_id)
        try:
            result = app.extensions["voice_service"].reply(
                message.strip(),
                history,
                input_language,
                output_language,
            )
            save_chat_exchange(
                app.config["DATABASE_PATH"],
                conversation_id,
                message.strip(),
                result.reply,
                output_language,
            )
        except TranslationNotConfiguredError as error:
            return jsonify({"error": str(error), "code": "translation_not_configured"}), 503
        except ChatbotNotConfiguredError as error:
            return jsonify({"error": str(error), "code": "chatbot_not_configured"}), 503
        except TranslationAuthenticationError as error:
            app.logger.warning("Groq rejected the voice-translation API key")
            return jsonify({"error": str(error), "code": "translation_auth_error"}), 503
        except ChatbotAuthenticationError as error:
            app.logger.warning("Groq rejected the voice-chat API key")
            return jsonify({"error": str(error), "code": "chatbot_auth_error"}), 503
        except TranslationRateLimitError as error:
            app.logger.warning("Groq voice translation request was rate limited")
            return jsonify(
                {"error": str(error), "code": "translation_rate_limited"}
            ), 429
        except ChatbotRateLimitError as error:
            app.logger.warning("Groq voice-chat request was rate limited")
            return jsonify(
                {"error": str(error), "code": "chatbot_rate_limited"}
            ), 429
        except TranslationProviderError as error:
            app.logger.exception("Groq voice translation failed")
            return jsonify({"error": str(error), "code": "translation_provider_error"}), 502
        except ChatbotProviderError as error:
            app.logger.exception("Groq voice-chat request failed")
            return jsonify({"error": str(error), "code": "chatbot_provider_error"}), 502
        except (TranslationError, ChatbotError) as error:
            app.logger.exception("Groq voice assistant returned an unusable response")
            return jsonify({"error": str(error), "code": "voice_response_error"}), 502

        updated_history = get_chat_history(app.config["DATABASE_PATH"], conversation_id)
        return jsonify(
            {
                "translated_message": result.translated_message,
                "reply": result.reply,
                "messages": updated_history,
            }
        ), 200

    @app.post("/api/chat/clear")
    def clear_chat_api():
        conversation_id = _get_conversation_id()
        clear_chat_history(app.config["DATABASE_PATH"], conversation_id)
        return jsonify({"messages": []}), 200

    @app.route("/weather", methods=["GET", "POST"])
    def weather():
        location_values = request.args if request.method == "GET" else request.form
        city = location_values.get("city", "").strip()
        weather_data = None
        weather_error = None
        if city:
            try:
                weather_data = app.extensions["weather_service"].get_current_weather(city)
            except ValueError as error:
                weather_error = str(error)
            except WeatherLocationNotFoundError as error:
                weather_error = str(error)
            except WeatherProviderError:
                app.logger.exception("Open-Meteo weather lookup failed")
                weather_error = "The weather service is temporarily unavailable. Please try again."
            except WeatherDataError:
                app.logger.exception("Open-Meteo returned incomplete weather data")
                weather_error = "Current weather data is unavailable for this location."
        return render_template(
            "weather.html",
            active_page="weather",
            city=city,
            weather_data=weather_data,
            weather_error=weather_error,
        )

    @app.get("/api/weather")
    def weather_api():
        location = request.args.get("location", "").strip()
        if not location:
            return jsonify(
                {"error": "Enter a town, city, or region.", "code": "empty_location"}
            ), 400
        if len(location) > MAX_LOCATION_LENGTH:
            return jsonify(
                {
                    "error": f"Keep the location under {MAX_LOCATION_LENGTH} characters.",
                    "code": "location_too_long",
                }
            ), 400
        try:
            weather_data = app.extensions["weather_service"].get_current_weather(location)
        except WeatherLocationNotFoundError as error:
            return jsonify({"error": str(error), "code": "location_not_found"}), 404
        except WeatherProviderError:
            app.logger.exception("Open-Meteo weather API request failed")
            return jsonify(
                {
                    "error": "The weather service is temporarily unavailable. Please try again.",
                    "code": "weather_provider_error",
                }
            ), 502
        except WeatherDataError:
            app.logger.exception("Open-Meteo returned incomplete weather data")
            return jsonify(
                {
                    "error": "Current weather data is unavailable for this location.",
                    "code": "weather_data_error",
                }
            ), 502
        return jsonify(weather_data), 200

    @app.get("/history")
    @login_required
    def history():
        return render_template(
            "history.html",
            active_page="history",
            predictions=list_predictions(
                app.config["DATABASE_PATH"],
                farmer_id=g.farmer["id"],
            ),
        )

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.error("An internal server error occurred: %s", error)
        if request.path.startswith("/api/"):
            return jsonify({"error": "An internal server error occurred."}), 500
        return render_template("500.html"), 500

    @app.errorhandler(RequestEntityTooLarge)
    def request_too_large(error):
        if request.path.startswith("/api/"):
            return jsonify(
                {"error": "Upload is too large. Maximum image size is 10 MB.", "code": "file_too_large"}
            ), 413
        flash("Upload is too large. Maximum image size is 10 MB.", "error")
        return render_template(
            "detect.html",
            active_page="detect",
            model_ready=app.extensions["disease_model_ready"],
        ), 413

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return error

        app.logger.exception("Unhandled application error")
        return render_template("500.html"), 500

    return app


def _create_pdf_report(record: dict, farmer: dict, image_path: Path) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer
    from PIL import Image as PILImage

    output = BytesIO()
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CropDoctorTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#14532D"),
        alignment=TA_CENTER,
        fontSize=22,
        leading=28,
        shaping=1,
    )
    section_style = ParagraphStyle(
        "CropDoctorSection",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#14532D"),
        spaceBefore=10,
        spaceAfter=5,
        shaping=1,
    )
    body_style = styles["BodyText"]
    body_style.shaping = 1
    font_candidates = [
        Path(__file__).resolve().parent
        / "static"
        / "fonts"
        / "NotoSansTelugu-Regular.ttf",
        Path(os.environ.get("WINDIR", "C:\\Windows")) / "Fonts" / "Nirmala.ttf",
        Path(os.environ.get("WINDIR", "C:\\Windows")) / "Fonts" / "NirmalaUI.ttf",
    ]
    for font_path in font_candidates:
        if font_path.is_file():
            if "CropDoctorTelugu" not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont("CropDoctorTelugu", str(font_path)))
            body_style.fontName = "CropDoctorTelugu"
            title_style.fontName = "CropDoctorTelugu"
            section_style.fontName = "CropDoctorTelugu"
            break

    document = SimpleDocTemplate(
        output,
        pagesize=letter,
        rightMargin=48,
        leftMargin=48,
        topMargin=42,
        bottomMargin=42,
        title="AI Crop Doctor Disease Detection Report",
    )
    story = [
        Paragraph("AI Crop Doctor", title_style),
        Paragraph("Plant Disease Detection Report", section_style),
        Spacer(1, 8),
        Paragraph(f"<b>Farmer:</b> {escape(farmer['full_name'])}", body_style),
        Paragraph(f"<b>Analysis date (UTC):</b> {escape(record['created_at'])}", body_style),
    ]
    with PILImage.open(image_path) as source:
        converted = BytesIO()
        rendered_image = source.convert("RGB")
        rendered_image.thumbnail((1600, 1200), PILImage.Resampling.LANCZOS)
        rendered_image.save(converted, format="JPEG", quality=90)
        converted.seek(0)
        image_reader = ImageReader(converted)
        image_width, image_height = image_reader.getSize()
        scale = min(420 / image_width, 280 / image_height)
        converted.seek(0)
        story.extend(
            [
                Spacer(1, 10),
                Image(converted, width=image_width * scale, height=image_height * scale),
            ]
        )

    if record["uncertain"]:
        crop_name = "Not available"
        disease_name = "No disease label returned (low confidence)"
        guidance = None
    else:
        crop_name, disease_name = _split_prediction_class(record["predicted_class"])
        disease_name = " ".join(disease_name.replace("_", " ").split())
        guidance = get_guidance(record["predicted_class"])

    story.extend(
        [
            Paragraph(f"<b>Crop:</b> {escape(crop_name)}", body_style),
            Paragraph(f"<b>Predicted disease:</b> {escape(disease_name)}", body_style),
            Paragraph(
                f"<b>Model confidence:</b> {float(record['confidence']) * 100:.1f}%",
                body_style,
            ),
        ]
    )
    if guidance:
        for heading, key in (
            ("Symptoms", "symptoms"),
            ("Possible causes", "causes"),
            ("Treatment recommendations", "treatment"),
            ("Prevention methods", "prevention"),
        ):
            story.extend(
                [
                    Paragraph(heading, section_style),
                    Paragraph(escape(guidance[key]), body_style),
                ]
            )
    else:
        story.extend(
            [
                Paragraph("Next steps", section_style),
                Paragraph(
                    "Retake a clear image or ask an agriculture expert to examine the plant.",
                    body_style,
                ),
            ]
        )
    story.extend(
        [
            Spacer(1, 12),
            Paragraph(
                "<b>Disclaimer:</b> AI predictions are advisory only and must be "
                "verified with an agriculture expert. Do not apply a plant-protection "
                "product based only on this report.",
                body_style,
            ),
        ]
    )
    document.build(story)
    return output.getvalue()


def process_upload() -> str:
    image = request.files.get("image") or request.files.get("leaf_image")
    if image is None or not image.filename:
        raise UploadValidationError("Choose a leaf image before continuing.")

    filename = secure_filename(image.filename)
    if not filename:
        raise UploadValidationError("The uploaded filename is invalid.")
    image_bytes = image.stream.read(current_app.config["MAX_IMAGE_SIZE_BYTES"] + 1)
    if len(image_bytes) > current_app.config["MAX_IMAGE_SIZE_BYTES"]:
        raise RequestEntityTooLarge()

    result, extension, mime_type = predict_uploaded_image(
        image_bytes,
        model_path=current_app.config["MODEL_PATH"],
        class_names_path=current_app.config["CLASS_NAMES_PATH"],
        confidence_threshold=current_app.config["CONFIDENCE_THRESHOLD"],
        max_pixels=current_app.config["MAX_IMAGE_PIXELS"],
    )
    prediction_id = str(uuid.uuid4())
    image_path = current_app.config["UPLOAD_FOLDER"] / f"{prediction_id}{extension}"
    try:
        image_path.write_bytes(image_bytes)
        create_prediction(
            current_app.config["DATABASE_PATH"],
            prediction_id=prediction_id,
            farmer_id=g.farmer["id"],
            original_filename=filename,
            image_path=str(image_path),
            mime_type=mime_type,
            predicted_class=result["predicted_class"],
            confidence=float(result["confidence"]),
            confidence_threshold=float(result["confidence_threshold"]),
            uncertain=bool(result["uncertain"]),
        )
    except Exception:
        image_path.unlink(missing_ok=True)
        raise
    return prediction_id


def _get_conversation_id() -> str:
    conversation_id = session.get("chat_conversation_id")
    if not isinstance(conversation_id, str):
        conversation_id = secrets.token_urlsafe(32)
        session["chat_conversation_id"] = conversation_id
    return conversation_id


def serialize_prediction(record):
    class_name = record["predicted_class"]
    guidance = get_guidance(class_name) if class_name and not record["uncertain"] else None
    crop_name, disease_name = (None, None)
    if class_name and not record["uncertain"]:
        crop_name, disease_name = _split_prediction_class(class_name)
    return {
        "id": record["id"],
        "filename": record["original_filename"],
        "class_name": class_name,
        "crop_name": crop_name,
        "disease_name": " ".join(disease_name.replace("_", " ").split())
        if disease_name
        else None,
        "confidence": float(record["confidence"]),
        "confidence_percent": round(float(record["confidence"]) * 100, 1),
        "uncertain": bool(record["uncertain"]),
        "confidence_threshold": float(record["confidence_threshold"]),
        "created_at": record["created_at"],
        "image_url": url_for("uploaded_image", prediction_id=record["id"]),
        "guidance": guidance,
    }


def _split_prediction_class(class_name: str) -> tuple[str, str]:
    if class_name.startswith("Pepper__bell___"):
        return "Bell pepper", class_name.removeprefix("Pepper__bell___")
    if class_name.startswith("Potato___"):
        return "Potato", class_name.removeprefix("Potato___")
    if class_name.startswith("Tomato_"):
        return "Tomato", class_name.removeprefix("Tomato_").lstrip("_")
    if "___" in class_name:
        crop_name, disease_name = class_name.split("___", maxsplit=1)
        return crop_name.replace("__", " ").replace("_", " "), disease_name
    return "Unknown crop", class_name


def build_result_context(record):
    return {
        **record,
        **serialize_prediction(record),
    }


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "5000")),
        debug=app.config["DEBUG"],
    )
