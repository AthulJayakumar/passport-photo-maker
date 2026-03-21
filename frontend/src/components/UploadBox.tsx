"use client";

export function UploadBox({
  onPick,
  disabled = false
}: {
  onPick: (file: File) => void;
  disabled?: boolean;
}) {
  return (
    <div className="rounded border bg-white p-4">
      <div className="text-sm font-medium">Upload photo</div>
      <input
        className="mt-2 block w-full"
        type="file"
        accept="image/*"
        disabled={disabled}
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onPick(f);
        }}
      />
      <div className="mt-2 text-xs text-gray-600">
        Use a front-facing portrait with good lighting and minimal shadows.
      </div>
    </div>
  );
}
