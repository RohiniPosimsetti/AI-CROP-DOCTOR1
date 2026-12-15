"""Validate uploaded leaf images and invoke the trained model."""

from __future__ import annotations

from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError


class UploadValidationError(ValueError):
    """Raised when an uploaded file is not an allowed readable leaf image."""


FORMAT_DETAILS = {
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png"),
    "WEBP": (".webp", "image/webp"),
}


def validate_image_bytes(image_bytes: bytes, max_pixels: int) -> tuple[str, str]:
    if not image_bytes:
        raise UploadValidationError("The uploaded image is empty.")
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            image_format = image.format
            width, height = image.size
            if width < 1 or height < 1:
                raise UploadValidationError("The image has invalid dimensions.")
            if width * height > max_pixels:
                raise UploadValidationError(
                    f"The image is too large to process. Maximum dimensions are "
                    f"{max_pixels:,} total pixels."
                )
            image.verify()
    except UploadValidationError:
        raise
    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as error:
        raise UploadValidationError(
            "The uploaded file is not a valid, readable image."
        ) from error

    details = FORMAT_DETAILS.get(image_format)
    if details is None:
        raise UploadValidationError("Upload a JPEG, PNG, or WebP image.")
    return details


def predict_uploaded_image(
    image_bytes: bytes,
    *,
    model_path,
    class_names_path,
    confidence_threshold: float,
    max_pixels: int,
) -> tuple[dict[str, object], str, str]:
    extension, mime_type = validate_image_bytes(image_bytes, max_pixels)
    if not model_path.is_file():
        raise FileNotFoundError(f"Trained model not found: {model_path}")
    if not class_names_path.is_file():
        raise FileNotFoundError(f"Class-name metadata not found: {class_names_path}")
    from model.predict import predict_image_bytes

    result = predict_image_bytes(
        image_bytes,
        model_path=model_path,
        class_names_path=class_names_path,
        confidence_threshold=confidence_threshold,
    )
    return result, extension, mime_type
