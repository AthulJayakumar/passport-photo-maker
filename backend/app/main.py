from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.core.config import settings
from app.models.schema import (
    UploadResponse,
    TemplateInfo,
    BackgroundRemoveRequest,
    ProcessResponse,
    ResizeRequest,
    PrintSheetRequest,
)
from app.services.storage import (
    save_upload,
    path_for,
    public_url,
    new_id,
    resolve_path,
    media_type_for,
)
from app.services.templates import load_templates, get_template
from app.services.imaging import (
    open_image_fix_exif,
    crop_image,
    hex_to_rgb,
    bg_remove_and_composite,
    mm_to_px,
    resize_exact,
)
from app.services.printsheet import make_4x6_sheet

app = FastAPI(title="Passport Photo API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def request_base_url(request: Request) -> str:
    return str(request.base_url).rstrip("/")


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/templates", response_model=list[TemplateInfo])
def templates():
    tpls = load_templates()
    return [
        TemplateInfo(
            id=t["id"],
            name=t["name"],
            width_mm=t["size"]["width_mm"],
            height_mm=t["size"]["height_mm"],
            dpi_default=t.get("dpi_default", 300),
        )
        for t in tpls
    ]


@app.get("/templates/{template_id}")
def template_by_id(template_id: str):
    try:
        return get_template(template_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Template not found")


@app.post("/upload", response_model=UploadResponse)
async def upload(request: Request, file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image uploads supported")
    try:
        file_id = await save_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return UploadResponse(file_id=file_id, url=public_url(file_id, request_base_url(request)))


@app.get("/files/{file_id}")
def get_file(file_id: str):
    fp = resolve_path(file_id)
    if fp is None or not fp.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(fp, filename=fp.name, media_type=media_type_for(fp))


@app.post("/process/background-remove", response_model=ProcessResponse)
def background_remove(request: Request, req: BackgroundRemoveRequest):
    src = resolve_path(req.file_id)
    if src is None or not src.exists():
        raise HTTPException(status_code=404, detail="File not found")

    img = open_image_fix_exif(str(src))

    if req.crop is not None:
        img = crop_image(img, req.crop.x, req.crop.y, req.crop.width, req.crop.height)

    if req.background == "white":
        bg = (255, 255, 255)
    elif req.background == "blue":
        bg = (0, 102, 204)
    else:
        bg = hex_to_rgb(req.background_hex or "#FFFFFF")

    try:
        out = bg_remove_and_composite(img, bg, settings.resolved_model_cache_dir)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Background removal failed: {exc}") from exc

    out_id = new_id(".jpg")
    out_path = path_for(out_id)
    out.save(out_path, format="JPEG", quality=95, subsampling=0)
    return ProcessResponse(file_id=out_id, url=public_url(out_id, request_base_url(request)))


@app.post("/process/resize", response_model=ProcessResponse)
def resize(request: Request, req: ResizeRequest):
    src = resolve_path(req.file_id)
    if src is None or not src.exists():
        raise HTTPException(status_code=404, detail="File not found")

    try:
        tpl = get_template(req.template_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Template not found")

    dpi = req.dpi or tpl.get("dpi_default", 300)
    w_mm = float(tpl["size"]["width_mm"])
    h_mm = float(tpl["size"]["height_mm"])
    w_px = mm_to_px(w_mm, dpi)
    h_px = mm_to_px(h_mm, dpi)

    img = open_image_fix_exif(str(src)).convert("RGB")
    out = resize_exact(img, w_px, h_px)

    out_id = new_id(".png" if req.format == "png" else ".jpg")
    out_path = path_for(out_id)

    if req.format == "png":
        out.save(out_path, format="PNG", optimize=True)
    else:
        out.save(out_path, format="JPEG", quality=95, subsampling=0)

    return ProcessResponse(file_id=out_id, url=public_url(out_id, request_base_url(request)))


@app.post("/export/printsheet", response_model=ProcessResponse)
def printsheet(request: Request, req: PrintSheetRequest):
    src = resolve_path(req.file_id)
    if src is None or not src.exists():
        raise HTTPException(status_code=404, detail="File not found")

    img = open_image_fix_exif(str(src)).convert("RGB")
    if req.sheet != "4x6":
        raise HTTPException(status_code=400, detail="Only 4x6 supported in starter code")

    sheet = make_4x6_sheet(img, copies=req.copies, dpi=req.dpi)

    out_id = new_id(".jpg")
    out_path = path_for(out_id)
    sheet.save(out_path, format="JPEG", quality=95, subsampling=0)
    return ProcessResponse(file_id=out_id, url=public_url(out_id, request_base_url(request)))
