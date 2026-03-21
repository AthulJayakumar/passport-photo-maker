import type { ProcessResponse, TemplateInfo, UploadResponse, CropArea } from "./types";

const API_BASE = (process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000").replace(/\/$/, "");

async function readError(r: Response, fallback: string): Promise<Error> {
  try {
    const payload = await r.json();
    if (typeof payload?.detail === "string" && payload.detail.trim()) {
      return new Error(payload.detail);
    }
  } catch {
    // Ignore parsing failures and use the fallback below.
  }
  return new Error(fallback);
}

export async function getTemplates(): Promise<TemplateInfo[]> {
  const r = await fetch(`${API_BASE}/templates`, { cache: "no-store" });
  if (!r.ok) throw await readError(r, "Failed to fetch templates");
  return r.json();
}

export async function uploadImage(file: File): Promise<UploadResponse> {
  const fd = new FormData();
  fd.append("file", file);
  const r = await fetch(`${API_BASE}/upload`, { method: "POST", body: fd });
  if (!r.ok) throw await readError(r, "Upload failed");
  return r.json();
}

export async function backgroundRemove(params: {
  file_id: string;
  crop?: CropArea;
  background: "white" | "blue" | "custom";
  background_hex?: string;
}): Promise<ProcessResponse> {
  const r = await fetch(`${API_BASE}/process/background-remove`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params)
  });
  if (!r.ok) throw await readError(r, "Background removal failed");
  return r.json();
}

export async function resizeToTemplate(params: {
  file_id: string;
  template_id: string;
  dpi?: number;
  format: "jpeg" | "png";
}): Promise<ProcessResponse> {
  const r = await fetch(`${API_BASE}/process/resize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params)
  });
  if (!r.ok) throw await readError(r, "Resize failed");
  return r.json();
}

export async function makePrintSheet(params: {
  file_id: string;
  copies: number;
  sheet: "4x6";
  dpi: number;
}): Promise<ProcessResponse> {
  const r = await fetch(`${API_BASE}/export/printsheet`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...params, format: "jpeg" })
  });
  if (!r.ok) throw await readError(r, "Print sheet failed");
  return r.json();
}

export function fileUrl(fileId: string): string {
  return `${API_BASE}/files/${encodeURIComponent(fileId)}`;
}
