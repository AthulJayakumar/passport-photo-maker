"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Cropper from "react-easy-crop";
import { backgroundRemove, fileUrl, getTemplates, resizeToTemplate } from "@/lib/api";
import type { CropArea, TemplateInfo } from "@/lib/types";

function aspectFromTemplate(t?: TemplateInfo) {
  if (!t) return 1;
  return t.width_mm / t.height_mm;
}

export default function EditorClient() {
  const sp = useSearchParams();
  const router = useRouter();

  const fileId = sp.get("fileId") || "";
  const templateId = sp.get("templateId") || "";

  const [templates, setTemplates] = useState<TemplateInfo[]>([]);
  const template = useMemo(() => templates.find((t) => t.id === templateId), [templates, templateId]);

  const [crop, setCrop] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [croppedAreaPixels, setCroppedAreaPixels] = useState<CropArea | null>(null);

  const [bg, setBg] = useState<"white" | "blue" | "custom">("white");
  const [bgHex, setBgHex] = useState("#FFFFFF");

  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [templatesLoaded, setTemplatesLoaded] = useState(false);

  useEffect(() => {
    getTemplates()
      .then((items) => {
        setTemplates(items);
        setTemplatesLoaded(true);
      })
      .catch((error: Error) => {
        setTemplates([]);
        setTemplatesLoaded(true);
        setErr(error.message);
      });
  }, []);

  if (!fileId || !templateId) {
    return <div className="text-sm text-red-600">Missing fileId/templateId</div>;
  }

  if (templatesLoaded && !template) {
    return <div className="text-sm text-red-600">The selected passport template was not found.</div>;
  }

  async function runPipeline() {
    setErr(null);

    if (bg === "custom" && !/^#?[0-9a-fA-F]{6}$/.test(bgHex.trim())) {
      setErr("Enter a valid 6-digit hex color such as #FFFFFF.");
      return;
    }

    setBusy(true);
    try {
      const removed = await backgroundRemove({
        file_id: fileId,
        crop: croppedAreaPixels ?? undefined,
        background: bg,
        background_hex: bg === "custom" ? bgHex : undefined
      });

      const resized = await resizeToTemplate({
        file_id: removed.file_id,
        template_id: templateId,
        dpi: template?.dpi_default ?? 300,
        format: "jpeg"
      });

      router.push(
        `/preview?finalId=${encodeURIComponent(resized.file_id)}&removedId=${encodeURIComponent(removed.file_id)}`
      );
    } catch (e: any) {
      setErr(e?.message || "Processing failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="space-y-4">
      <h1 className="text-xl font-semibold">Editor</h1>

      <div className="rounded border bg-white p-3">
        <div className="text-sm font-medium">Crop (aspect locked to template)</div>

        <div className="relative mt-3 h-[420px] w-full overflow-hidden rounded bg-gray-100">
          <Cropper
            image={fileUrl(fileId)}
            crop={crop}
            zoom={zoom}
            aspect={aspectFromTemplate(template)}
            onCropChange={setCrop}
            onZoomChange={setZoom}
            onCropComplete={(_, areaPixels) => {
              setCroppedAreaPixels({
                x: Math.round(areaPixels.x),
                y: Math.round(areaPixels.y),
                width: Math.round(areaPixels.width),
                height: Math.round(areaPixels.height)
              });
            }}
          />
        </div>

        <div className="mt-3 flex items-center gap-3">
          <label className="text-sm">Zoom</label>
          <input
            type="range"
            min={1}
            max={3}
            step={0.01}
            value={zoom}
            onChange={(e) => setZoom(Number(e.target.value))}
            className="w-full"
          />
        </div>
      </div>

      <div className="rounded border bg-white p-3">
        <div className="text-sm font-medium">Background</div>
        <div className="mt-2 flex flex-wrap items-center gap-3">
          <select className="rounded border p-2" value={bg} onChange={(e) => setBg(e.target.value as any)}>
            <option value="white">White</option>
            <option value="blue">Blue</option>
            <option value="custom">Custom</option>
          </select>
          {bg === "custom" && (
            <input
              className="rounded border p-2"
              value={bgHex}
              onChange={(e) => setBgHex(e.target.value)}
              placeholder="#FFFFFF"
            />
          )}
        </div>
      </div>

      {template && (
        <div className="text-xs text-gray-700">
          Template: <span className="font-medium">{template.name}</span> - {template.width_mm} x {template.height_mm} mm @{" "}
          {template.dpi_default} DPI
        </div>
      )}

      <button
        className="rounded bg-black px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        onClick={runPipeline}
        disabled={busy || !croppedAreaPixels || !template}
      >
        {busy ? "Processing..." : "Generate photo"}
      </button>

      {err && <div className="text-sm text-red-600">{err}</div>}
      {!croppedAreaPixels && <div className="text-xs text-gray-600">Adjust crop to enable processing.</div>}
    </main>
  );
}
