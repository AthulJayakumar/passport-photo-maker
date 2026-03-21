"use client";

import { useSearchParams } from "next/navigation";
import { useState } from "react";
import { fileUrl, makePrintSheet } from "@/lib/api";

export default function PreviewClient() {
  const sp = useSearchParams();
  const finalId = sp.get("finalId") || "";
  const removedId = sp.get("removedId") || "";
  const [sheetId, setSheetId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  if (!finalId) return <div className="text-sm text-red-600">Missing finalId</div>;

  async function genSheet() {
    setErr(null);
    setBusy(true);
    try {
      const resp = await makePrintSheet({ file_id: finalId, copies: 6, sheet: "4x6", dpi: 300 });
      setSheetId(resp.file_id);
    } catch (e: any) {
      setErr(e?.message || "Print sheet failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="space-y-4">
      <h1 className="text-xl font-semibold">Preview & Download</h1>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded border bg-white p-3">
          <div className="text-sm font-medium">Final resized photo</div>
          <img className="mt-2 w-full rounded border" src={fileUrl(finalId)} alt="final" />
          <a
            className="mt-3 inline-block rounded bg-black px-4 py-2 text-sm font-medium text-white"
            href={fileUrl(finalId)}
            download
          >
            Download photo
          </a>
        </div>

        <div className="rounded border bg-white p-3">
          <div className="text-sm font-medium">Background removed (intermediate)</div>
          {removedId ? (
            <img className="mt-2 w-full rounded border" src={fileUrl(removedId)} alt="removed" />
          ) : (
            <div className="mt-2 text-xs text-gray-600">Not available</div>
          )}
        </div>
      </div>

      <div className="rounded border bg-white p-3">
        <div className="text-sm font-medium">4x6 print sheet</div>
        <button
          className="mt-2 rounded border px-4 py-2 text-sm disabled:opacity-50"
          onClick={genSheet}
          disabled={busy}
        >
          {busy ? "Generating..." : "Generate 4x6 sheet (6 copies)"}
        </button>

        {sheetId && (
          <div className="mt-3 space-y-2">
            <img className="w-full rounded border" src={fileUrl(sheetId)} alt="sheet" />
            <a
              className="inline-block rounded bg-black px-4 py-2 text-sm font-medium text-white"
              href={fileUrl(sheetId)}
              download
            >
              Download sheet
            </a>
          </div>
        )}

        {err && <div className="mt-2 text-sm text-red-600">{err}</div>}
      </div>
    </main>
  );
}
