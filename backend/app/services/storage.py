import uuid
from pathlib import Path
from fastapi import UploadFile

from app.core.config import settings


def ensure_storage() -> Path:
    p = Path(settings.storage_dir)
    p.mkdir(parents=True, exist_ok=True)
    return p


def new_id() -> str:
    return uuid.uuid4().hex


def path_for(file_id: str) -> Path:
    base = ensure_storage()
    return base / file_id


async def save_upload(file: UploadFile) -> str:
    file_id = new_id()
    dest = path_for(file_id)
    content = await file.read()
    dest.write_bytes(content)
    return file_id


def public_url(file_id: str) -> str:
    return f"{settings.public_base_url}/files/{file_id}"
