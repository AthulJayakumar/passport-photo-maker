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

  useEffect(() => {
    getTemplates().then(setTemplates).catch(() => setTemplates([]));
  }, []);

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
      >
        <option value="" disabled>
          Select...
        </option>
        {filtered.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name}
          </option>
        ))}
      </select>
    </div>
  );
}
