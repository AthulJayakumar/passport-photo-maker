"use client";

export function UploadBox({ onPick }: { onPick: (file: File) => void }) {
  return (
    <div className="rounded border bg-white p-4">
      <div className="text-sm font-medium">Upload photo</div>
      <input
        className="mt-2 block w-full"
        type="file"
        accept="image/*"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onPick(f);
        }}
      />
      <div className="mt-2 text-xs text-gray-600">
        Use a front-facing portrait, good lighting, minimal shadows.
      </div>
    </div>
  );
}
