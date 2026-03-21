"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { uploadImage } from "@/lib/api";
import { UploadBox } from "@/components/UploadBox";
import { TemplateSelector } from "@/components/TemplateSelector";

export default function HomePage() {
  const r = useRouter();
  const [templateId, setTemplateId] = useState("uk_passport_35x45");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function onPick(file: File) {
    setErr(null);
    setBusy(true);
    try {
      const up = await uploadImage(file);
      r.push(`/editor?fileId=${encodeURIComponent(up.file_id)}&templateId=${encodeURIComponent(templateId)}`);
    } catch (e: any) {
      setErr(e?.message || "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="space-y-6">
      <h1 className="text-2xl font-semibold">Passport Photo Maker</h1>

      <div className="grid gap-4 md:grid-cols-2">
        <TemplateSelector value={templateId} onChange={setTemplateId} />
        <UploadBox onPick={onPick} disabled={busy} />
      </div>

      {busy && <div className="text-sm">Uploading...</div>}
      {err && <div className="text-sm text-red-600">{err}</div>}

      <div className="text-xs text-gray-600">Flow: Upload {"->"} Crop {"->"} Background remove {"->"} Resize {"->"} Download.</div>
    </main>
  );
}
