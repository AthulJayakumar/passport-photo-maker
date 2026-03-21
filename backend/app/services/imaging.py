from __future__ import annotations

import re
from pathlib import Path
import numpy as np
import requests
import onnxruntime as ort
from PIL import Image, ImageOps


U2NETP_URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx"


def open_image_fix_exif(path: str) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    return img


def crop_image(img: Image.Image, x: int, y: int, w: int, h: int) -> Image.Image:
    max_x = max(0, img.width - 1)
    max_y = max(0, img.height - 1)
    x = min(max(0, x), max_x)
    y = min(max(0, y), max_y)
    w = max(1, w)
    h = max(1, h)
    return img.crop((x, y, min(img.width, x + w), min(img.height, y + h)))


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    if not hex_color:
        return (255, 255, 255)
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", hex_color.strip())
    if not m:
        return (255, 255, 255)
    h = m.group(1)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1_000_000:
        return
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)


_session_cache: ort.InferenceSession | None = None
_input_name_cache: str | None = None


def _get_u2netp_session(model_path: Path) -> tuple[ort.InferenceSession, str]:
    global _session_cache, _input_name_cache
    if _session_cache is not None and _input_name_cache is not None:
        return _session_cache, _input_name_cache

    sess = ort.InferenceSession(
        str(model_path),
        providers=["CPUExecutionProvider"],
    )
    input_name = sess.get_inputs()[0].name
    _session_cache = sess
    _input_name_cache = input_name
    return sess, input_name


def _predict_mask_u2netp(rgb_img: Image.Image, model_dir: Path) -> Image.Image:
    model_path = model_dir / "u2netp.onnx"
    _download_file(U2NETP_URL, model_path)

    sess, input_name = _get_u2netp_session(model_path)

    # U2NETP expects 320x320, normalized
    size = 320
    img = rgb_img.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    arr = np.asarray(img).astype(np.float32) / 255.0

    # normalize (approx ImageNet)
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std

    # NCHW
    arr = np.transpose(arr, (2, 0, 1))[None, :, :, :]

    outputs = sess.run(None, {input_name: arr})
    pred = outputs[0]

    # pred shape can be (1,1,H,W) or (1,H,W)
    pred = np.squeeze(pred)
    pred = (pred - pred.min()) / (pred.max() - pred.min() + 1e-8)
    mask = (pred * 255.0).astype(np.uint8)
    mask_img = Image.fromarray(mask, mode="L")
    return mask_img


def bg_remove_and_composite(img: Image.Image, bg_rgb: tuple[int, int, int], model_cache_dir: str) -> Image.Image:
    # Produce alpha mask from ONNX model
    rgb = img.convert("RGB")
    mask_small = _predict_mask_u2netp(rgb, Path(model_cache_dir))

    # Resize mask back to original size
    mask = mask_small.resize(rgb.size, Image.Resampling.BILINEAR)

    # Create RGBA foreground using mask as alpha
    fg = rgb.convert("RGBA")
    fg.putalpha(mask)

    bg = Image.new("RGBA", fg.size, (bg_rgb[0], bg_rgb[1], bg_rgb[2], 255))
    comp = Image.alpha_composite(bg, fg).convert("RGB")
    return comp


def mm_to_px(mm: float, dpi: int) -> int:
    inches = mm / 25.4
    px = inches * dpi
    return int(round(px))


def resize_exact(img: Image.Image, width_px: int, height_px: int) -> Image.Image:
    return img.resize((width_px, height_px), Image.Resampling.LANCZOS)
