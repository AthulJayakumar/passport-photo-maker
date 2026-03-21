import mimetypes
import uuid
from io import BytesIO
from pathlib import Path

from fastapi import UploadFile
from PIL import Image

from app.core.config import settings


MEDIA_TYPE_TO_SUFFIX = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}

SUFFIX_TO_MEDIA_TYPE = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def ensure_storage() -> Path:
    p = Path(settings.resolved_storage_dir)
    p.mkdir(parents=True, exist_ok=True)
    return p


def new_id(suffix: str = "") -> str:
    return f"{uuid.uuid4().hex}{suffix}"


def path_for(file_id: str) -> Path:
    base = ensure_storage()
    return base / file_id


def resolve_path(file_id: str) -> Path | None:
    exact = path_for(file_id)
    if exact.exists():
        return exact

    if "." in file_id:
        return None

    matches = sorted(ensure_storage().glob(f"{file_id}.*"))
    if matches:
        return matches[0]
    return None


def _suffix_from_upload(file: UploadFile, content: bytes) -> str:
    if file.content_type in MEDIA_TYPE_TO_SUFFIX:
        return MEDIA_TYPE_TO_SUFFIX[file.content_type]

    original_suffix = Path(file.filename or "").suffix.lower()
    if original_suffix in SUFFIX_TO_MEDIA_TYPE:
        return original_suffix

    try:
        with Image.open(BytesIO(content)) as img:
            fmt = (img.format or "").upper()
    except Exception as exc:  # pragma: no cover - defensive input validation
        raise ValueError("Uploaded file is not a valid image") from exc

    if fmt == "JPEG":
        return ".jpg"
    if fmt == "PNG":
        return ".png"
    if fmt == "WEBP":
        return ".webp"
    return ".jpg"


async def save_upload(file: UploadFile) -> str:
    content = await file.read()
    file_id = new_id(_suffix_from_upload(file, content))
    dest = path_for(file_id)
    dest.write_bytes(content)
    return file_id


def media_type_for(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in SUFFIX_TO_MEDIA_TYPE:
        return SUFFIX_TO_MEDIA_TYPE[suffix]
    guessed, _ = mimetypes.guess_type(path.name)
    return guessed or "application/octet-stream"


def public_url(file_id: str, base_url: str | None = None) -> str:
    root = (base_url or settings.public_base_url).rstrip("/")
    return f"{root}/files/{file_id}"
