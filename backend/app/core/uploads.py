import io

from PIL import Image


def sanitize_jpeg_or_png(data: bytes, declared_mime_type: str) -> tuple[bytes, str, str]:
    if declared_mime_type not in {"image/jpeg", "image/png"}:
        raise ValueError("Only JPG and PNG images are allowed")
    if len(data) > 5 * 1024 * 1024:
        raise ValueError("Each photo must be 5 MB or less")

    try:
        with Image.open(io.BytesIO(data)) as source:
            source.verify()
        with Image.open(io.BytesIO(data)) as source:
            image_format = source.format
            if image_format not in {"JPEG", "PNG"}:
                raise ValueError("Only JPG and PNG images are allowed")
            if declared_mime_type == "image/jpeg" and image_format != "JPEG":
                raise ValueError("The file content does not match JPEG")
            if declared_mime_type == "image/png" and image_format != "PNG":
                raise ValueError("The file content does not match PNG")

            if image_format == "JPEG":
                clean = source.convert("RGB")
            else:
                clean = source.convert("RGBA")
    except ValueError:
        raise
    except Exception as error:
        raise ValueError("The uploaded file is not a valid image") from error

    output = io.BytesIO()
    clean.save(output, format=image_format)
    sanitized = output.getvalue()
    extension = ".jpg" if image_format == "JPEG" else ".png"
    return sanitized, image_format, extension
