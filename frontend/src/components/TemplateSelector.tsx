"use client";

import { useEffect, useState } from "react";
import type { TemplateInfo } from "@/lib/types";
import { getTemplates } from "@/lib/api";

export function TemplateSelector({
  value,
  onChange
}: {
  value: string;
  onChange: (templateId: string) => void;
}) {
  const [templates, setTemplates] = useState<TemplateInfo[]>([]);
  const [q, setQ] = useState("");
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    getTemplates()
      .then((items) => {
        setTemplates(items);
        setLoadError(null);
      })
      .catch((err: Error) => {
        setTemplates([]);
        setLoadError(err.message);
      });
  }, []);

  useEffect(() => {
    if (templates.length > 0 && !templates.some((template) => template.id === value)) {
      onChange(templates[0].id);
    }
  }, [templates, value, onChange]);

  const filtered = templates.filter((t) => t.name.toLowerCase().includes(q.toLowerCase()));

  return (
    <div className="space-y-2">
      <div className="text-sm font-medium">Template</div>
      <input
        className="w-full rounded border p-2"
        placeholder="Search templates..."
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />
      <select
        className="w-full rounded border p-2"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={templates.length === 0}
      >
        <option value="" disabled>
          Select...
        </option>
        {filtered.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name} - {t.width_mm} x {t.height_mm} mm
          </option>
        ))}
      </select>
      {loadError && <div className="text-xs text-red-600">{loadError}</div>}
      {!loadError && templates.length === 0 && <div className="text-xs text-gray-600">Loading templates...</div>}
    </div>
  );
}
