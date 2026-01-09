export type TemplateInfo = {
  id: string;
  name: string;
  width_mm: number;
  height_mm: number;
  dpi_default: number;
};

export type UploadResponse = { file_id: string; url: string };

export type CropArea = { x: number; y: number; width: number; height: number };

export type ProcessResponse = { file_id: string; url: string };
