import { Suspense } from "react";
import EditorClient from "./EditorClient";

export default function Page() {
  return (
    <Suspense fallback={<div className="text-sm">Loading editor...</div>}>
      <EditorClient />
    </Suspense>
  );
}
