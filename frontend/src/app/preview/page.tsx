import { Suspense } from "react";
import PreviewClient from "./PreviewClient";

export default function Page() {
  return (
    <Suspense fallback={<div className="text-sm">Loading preview...</div>}>
      <PreviewClient />
    </Suspense>
  );
}
