from __future__ import annotations

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from app import create_app
from src.farmer_store import get_farmer_by_email
from src.prediction_store import get_summary, list_predictions


def jpeg_bytes() -> bytes:
    image = Image.new("RGB", (32, 24), color=(45, 130, 55))
    payload = BytesIO()
    image.save(payload, format="JPEG")
    return payload.getvalue()


class ApplicationWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.database_path = root / "app.sqlite3"
        self.upload_path = root / "uploads"
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-only-app-secret",
                "DATABASE_PATH": self.database_path,
                "UPLOAD_FOLDER": self.upload_path,
                "MODEL_PATH": root / "missing-model.keras",
                "CLASS_NAMES_PATH": root / "missing-classes.json",
                "MAX_CONTENT_LENGTH": 1024 * 1024,
                "MAX_IMAGE_PIXELS": 1_000_000,
                "CONFIDENCE_THRESHOLD": 0.60,
            }
        )
        self.client = self.app.test_client()
        self.register_and_login(self.client)

    @staticmethod
    def register_and_login(client, *, full_name="Test Farmer", email="farmer@example.com"):
        registered = client.post(
            "/register",
            data={
                "full_name": full_name,
                "email": email,
                "mobile_number": "+15551234567",
                "password": "secure-password-123",
                "confirm_password": "secure-password-123",
            },
        )
        if registered.status_code == 302:
            return client.post(
                "/login",
                data={
                    "email": email,
                    "password": "secure-password-123",
                },
            )
        return registered

    def test_primary_frontend_routes_render(self) -> None:
        for route in (
            "/",
            "/dashboard",
            "/detect",
            "/results",
            "/chatbot",
            "/weather",
            "/history",
        ):
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)

    def test_private_routes_require_login(self) -> None:
        anonymous = self.app.test_client()
        for route in ("/dashboard", "/detect", "/results", "/history"):
            with self.subTest(route=route):
                response = anonymous.get(route)
                self.assertEqual(response.status_code, 302)
                self.assertIn("/login", response.location)

        response = anonymous.post("/api/predict")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json["code"], "login_required")

    def test_registration_form_rejects_missing_csrf_token(self) -> None:
        self.app.config["WTF_CSRF_ENABLED"] = True
        response = self.app.test_client().post(
            "/register",
            data={
                "full_name": "Asha Reddy",
                "email": "csrf@example.com",
                "mobile_number": "+15551234567",
                "password": "secure-password-123",
                "confirm_password": "secure-password-123",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIsNone(get_farmer_by_email(self.database_path, "csrf@example.com"))

    def test_registration_hashes_password_and_login_logout_work(self) -> None:
        client = self.app.test_client()
        registration = client.post(
            "/register",
            data={
                "full_name": "Asha Reddy",
                "email": "Asha@example.com",
                "mobile_number": "+91 98765 43210",
                "password": "long-enough-password",
                "confirm_password": "long-enough-password",
            },
        )
        self.assertEqual(registration.status_code, 302)
        farmer = get_farmer_by_email(self.database_path, "asha@example.com")
        self.assertIsNotNone(farmer)
        self.assertNotEqual(farmer["password_hash"], "long-enough-password")
        self.assertTrue(farmer["password_hash"].startswith("scrypt:"))

        duplicate = client.post(
            "/register",
            data={
                "full_name": "Another Farmer",
                "email": "asha@example.com",
                "mobile_number": "9876543210",
                "password": "long-enough-password",
                "confirm_password": "long-enough-password",
            },
        )
        self.assertEqual(duplicate.status_code, 200)
        self.assertIn(b"already exists", duplicate.data)

        bad_login = client.post(
            "/login",
            data={"email": "asha@example.com", "password": "incorrect"},
        )
        self.assertEqual(bad_login.status_code, 200)
        self.assertIn(b"Email or password is incorrect", bad_login.data)
        login = client.post(
            "/login",
            data={"email": "asha@example.com", "password": "long-enough-password"},
        )
        self.assertEqual(login.status_code, 302)
        dashboard = client.get("/dashboard")
        self.assertIn(b"Asha Reddy", dashboard.data)

        logout = client.post("/logout")
        self.assertEqual(logout.status_code, 302)
        self.assertEqual(client.get("/history").status_code, 302)

    def test_language_selection_persists_across_pages(self) -> None:
        response = self.client.post(
            "/language",
            data={"language": "te", "next": "/dashboard"},
        )
        self.assertEqual(response.status_code, 302)
        dashboard = self.client.get("/dashboard")
        self.assertIn(b'<html lang="te"', dashboard.data)
        self.assertIn(b'<option value="te" selected', dashboard.data)

    def test_history_confidence_column_has_matching_heading(self) -> None:
        response = self.client.get("/history")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"CONFIDENCE", response.data)

    def test_prediction_upload_reports_missing_real_model(self) -> None:
        response = self.client.post(
            "/api/predict",
            data={"image": (BytesIO(jpeg_bytes()), "leaf.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["code"], "model_unavailable")
        self.assertEqual(list_predictions(self.database_path), [])
        self.assertEqual(list(self.upload_path.iterdir()), [])

    def test_invalid_upload_is_rejected_without_writing_prediction(self) -> None:
        response = self.client.post(
            "/api/predict",
            data={"image": (BytesIO(b"not an image"), "leaf.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json["code"], "invalid_image")
        self.assertEqual(list_predictions(self.database_path), [])
        self.assertEqual(list(self.upload_path.iterdir()), [])

    def test_detection_page_keeps_file_picker_available_without_a_model(self) -> None:
        response = self.client.get("/detect")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="browse-files"', response.data)
        self.assertIn(b'id="leaf-image" name="leaf_image" type="file"', response.data)
        input_start = response.data.index(b'id="leaf-image"')
        input_markup = response.data[input_start:response.data.index(b">", input_start)]
        self.assertNotIn(b"disabled", input_markup)
        self.assertIn(b"model/crop_model.keras", response.data)

    def test_startup_marks_model_ready_only_after_bundle_loads(self) -> None:
        temporary_directory = TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        root = Path(temporary_directory.name)
        model_path = root / "crop_model.keras"
        class_names_path = root / "class_names.json"
        model_path.touch()
        class_names_path.write_text('["Tomato_Bacterial_spot"]', encoding="utf-8")
        config = {
            "TESTING": True,
            "DATABASE_PATH": root / "startup.sqlite3",
            "UPLOAD_FOLDER": root / "startup-uploads",
            "MODEL_PATH": model_path,
            "CLASS_NAMES_PATH": class_names_path,
            "GROQ_API_KEY": "",
        }
        with patch(
            "app.load_model_bundle",
            return_value=(object(), ["Tomato_Bacterial_spot"]),
        ) as load_model:
            configured_app = create_app(config)

        load_model.assert_called_once_with(model_path, class_names_path)
        self.assertTrue(configured_app.extensions["disease_model_ready"])
        self.assertEqual(
            configured_app.extensions["disease_class_names"],
            ["Tomato_Bacterial_spot"],
        )
        client = configured_app.test_client()
        self.register_and_login(client, email="ready@example.com")
        response = client.get("/detect")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"Trained disease model unavailable", response.data)
        home_response = configured_app.test_client().get("/")
        self.assertIn(b"Disease model ready.", home_response.data)

    def test_homepage_reports_model_unavailable_when_startup_load_fails(self) -> None:
        response = self.client.get("/")
        self.assertIn(b"Disease model unavailable.", response.data)

    def test_jpeg_png_and_webp_are_validated_before_model_availability(self) -> None:
        for image_format, filename in (
            ("JPEG", "leaf.jpeg"),
            ("PNG", "leaf.png"),
            ("WEBP", "leaf.webp"),
        ):
            payload = BytesIO()
            Image.new("RGB", (32, 24), color=(45, 130, 55)).save(payload, format=image_format)
            with self.subTest(format=image_format):
                response = self.client.post(
                    "/api/predict",
                    data={"image": (BytesIO(payload.getvalue()), filename)},
                    content_type="multipart/form-data",
                )
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.json["code"], "model_unavailable")
        self.assertEqual(list_predictions(self.database_path), [])

    def test_oversized_upload_is_rejected_without_writing_prediction(self) -> None:
        self.app.config["MAX_CONTENT_LENGTH"] = 128
        response = self.client.post(
            "/api/predict",
            data={"image": (BytesIO(b"x" * 256), "large.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json["code"], "file_too_large")
        self.assertEqual(list_predictions(self.database_path), [])
        self.assertEqual(list(self.upload_path.iterdir()), [])

    def test_mocked_confident_prediction_stores_and_renders_full_workflow(self) -> None:
        prediction = {
            "predicted_class": "Tomato___Late_blight",
            "confidence": 0.91,
            "confidence_threshold": 0.60,
            "uncertain": False,
        }
        with patch("app.predict_uploaded_image", return_value=(prediction, ".jpg", "image/jpeg")):
            response = self.client.post(
                "/api/predict",
                data={"image": (BytesIO(jpeg_bytes()), "leaf.jpg")},
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["prediction"]["confidence"], 0.91)
        self.assertEqual(response.json["prediction"]["confidence_percent"], 91.0)
        self.assertEqual(response.json["prediction"]["disease_name"], "Late blight")
        self.assertIsNotNone(response.json["prediction"]["guidance"])
        self.assertTrue(response.json["prediction"]["guidance"]["symptoms"])
        prediction_id = response.json["id"]

        result_page = self.client.get(f"/results/{prediction_id}")
        history_page = self.client.get("/history")
        dashboard = self.client.get("/dashboard")
        image_response = self.client.get(response.json["prediction"]["image_url"])
        self.assertEqual(result_page.status_code, 200)
        self.assertIn(b"Late blight", result_page.data)
        self.assertIn(b"Symptoms to look for", result_page.data)
        self.assertEqual(history_page.status_code, 200)
        self.assertIn(b"Late blight", history_page.data)
        self.assertIn(b">1<", dashboard.data)
        self.assertEqual(image_response.status_code, 200)
        self.assertEqual(image_response.mimetype, "image/jpeg")
        image_response.close()

        records = list_predictions(self.database_path)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["confidence"], 0.91)
        self.assertEqual(records[0]["uncertain"], 0)

    def test_local_dataset_label_displays_crop_disease_and_specific_guidance(self) -> None:
        prediction = {
            "predicted_class": "Tomato_Bacterial_spot",
            "confidence": 0.91,
            "confidence_threshold": 0.60,
            "uncertain": False,
        }
        with patch(
            "app.predict_uploaded_image",
            return_value=(prediction, ".jpg", "image/jpeg"),
        ):
            response = self.client.post(
                "/api/predict",
                data={"image": (BytesIO(jpeg_bytes()), "tomato.jpg")},
                content_type="multipart/form-data",
            )

        result = response.json["prediction"]
        self.assertEqual(result["crop_name"], "Tomato")
        self.assertEqual(result["disease_name"], "Bacterial spot")
        self.assertIn("yellow halos", result["guidance"]["symptoms"])

    def test_dashboard_summary_counts_local_tomato_healthy_label(self) -> None:
        for class_name in ("Tomato_healthy", "Tomato_Bacterial_spot"):
            prediction = {
                "predicted_class": class_name,
                "confidence": 0.91,
                "confidence_threshold": 0.60,
                "uncertain": False,
            }
            with patch(
                "app.predict_uploaded_image",
                return_value=(prediction, ".jpg", "image/jpeg"),
            ):
                response = self.client.post(
                    "/api/predict",
                    data={"image": (BytesIO(jpeg_bytes()), f"{class_name}.jpg")},
                    content_type="multipart/form-data",
                )
            self.assertEqual(response.status_code, 201)

        self.assertEqual(
            get_summary(self.database_path),
            {"total": 2, "healthy": 1, "disease": 1},
        )

    def test_low_confidence_prediction_is_stored_as_uncertain_without_guidance(self) -> None:
        prediction = {
            "predicted_class": None,
            "confidence": 0.42,
            "confidence_threshold": 0.60,
            "uncertain": True,
        }
        with patch("app.predict_uploaded_image", return_value=(prediction, ".jpg", "image/jpeg")):
            response = self.client.post(
                "/api/predict",
                data={"image": (BytesIO(jpeg_bytes()), "uncertain.jpg")},
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 201)
        result = response.json["prediction"]
        self.assertTrue(result["uncertain"])
        self.assertIsNone(result["class_name"])
        self.assertIsNone(result["guidance"])
        self.assertEqual(result["confidence_threshold"], 0.60)
        result_response = self.client.get(response.json["result_url"])
        self.assertEqual(result_response.status_code, 200)
        result_response.close()
        self.assertEqual(list_predictions(self.database_path)[0]["uncertain"], 1)

    def test_pdf_report_is_available_only_to_its_farmer(self) -> None:
        prediction = {
            "predicted_class": "Tomato___Late_blight",
            "confidence": 0.91,
            "confidence_threshold": 0.60,
            "uncertain": False,
        }
        with patch("app.predict_uploaded_image", return_value=(prediction, ".jpg", "image/jpeg")):
            response = self.client.post(
                "/api/predict",
                data={"image": (BytesIO(jpeg_bytes()), "leaf.jpg")},
                content_type="multipart/form-data",
            )
        self.assertEqual(response.status_code, 201)
        prediction_id = response.json["id"]
        report = self.client.get(f"/reports/{prediction_id}")
        self.assertEqual(report.status_code, 200)
        self.assertEqual(report.mimetype, "application/pdf")
        self.assertTrue(report.data.startswith(b"%PDF"))
        report.close()

        other_client = self.app.test_client()
        self.register_and_login(
            other_client,
            full_name="Other Farmer",
            email="other@example.com",
        )
        self.assertEqual(other_client.get(f"/reports/{prediction_id}").status_code, 404)
        self.assertEqual(other_client.get(f"/results/{prediction_id}").status_code, 404)
        self.assertEqual(other_client.get(f"/uploads/{prediction_id}").status_code, 404)
        self.assertEqual(get_summary(self.database_path, get_farmer_by_email(
            self.database_path, "other@example.com"
        )["id"])["total"], 0)

    def test_pdf_report_renders_a_telugu_farmer_name(self) -> None:
        client = self.app.test_client()
        self.register_and_login(
            client,
            full_name="రైతు",
            email="telugu@example.com",
        )
        prediction = {
            "predicted_class": "Tomato___Late_blight",
            "confidence": 0.91,
            "confidence_threshold": 0.60,
            "uncertain": False,
        }
        with patch("app.predict_uploaded_image", return_value=(prediction, ".jpg", "image/jpeg")):
            response = client.post(
                "/api/predict",
                data={"image": (BytesIO(jpeg_bytes()), "leaf.jpg")},
                content_type="multipart/form-data",
            )
        report = client.get(f"/reports/{response.json['id']}")
        self.assertEqual(report.status_code, 200)
        self.assertTrue(report.data.startswith(b"%PDF"))
        self.assertIn(b"NotoSansTelugu", report.data)
        report.close()

if __name__ == "__main__":
    unittest.main()
