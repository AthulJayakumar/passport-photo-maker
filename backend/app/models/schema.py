from pydantic import BaseModel, Field
from typing import Optional, Literal


class UploadResponse(BaseModel):
    file_id: str
    url: str


class TemplateInfo(BaseModel):
    id: str
    name: str
    width_mm: float
    height_mm: float
    dpi_default: int


class CropArea(BaseModel):
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    width: int = Field(gt=0)
    height: int = Field(gt=0)


class BackgroundRemoveRequest(BaseModel):
    file_id: str
    crop: Optional[CropArea] = None
    background: Literal["white", "blue", "custom"] = "white"
    background_hex: Optional[str] = Field(default="#FFFFFF", description="Used if background=custom")


class ProcessResponse(BaseModel):
    file_id: str
    url: str


class ResizeRequest(BaseModel):
    file_id: str
    template_id: str
    dpi: Optional[int] = Field(default=None, gt=0, le=1200)
    format: Literal["jpeg", "png"] = "jpeg"


class PrintSheetRequest(BaseModel):
    file_id: str
    copies: int = Field(default=6, ge=1, le=12)
    format: Literal["jpeg"] = "jpeg"
    sheet: Literal["4x6"] = "4x6"
    dpi: int = Field(default=300, gt=0, le=1200)
