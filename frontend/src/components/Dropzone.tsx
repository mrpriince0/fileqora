"use client";
import { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";

type Props = { accept?: string[]; multiple?: boolean; onFiles: (files: File[]) => void; hint: string };

export default function Dropzone({ accept, multiple, onFiles, hint }: Props) {
  const input = useRef<HTMLInputElement>(null);
  const [over, setOver] = useState(false);
  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => { e.preventDefault(); setOver(false); const f = [...e.dataTransfer.files]; if (f.length) onFiles(multiple ? f : f.slice(0, 1)); }}
      className={`rounded-2xl border-2 border-dashed p-8 text-center transition ${over ? "border-violet bg-violet/5" : "border-slate-300 bg-white dark:border-slate-700 dark:bg-slate-900"}`}
    >
      <UploadCloud className="mx-auto size-10 text-brand dark:text-soft" aria-hidden />
      <p className="my-3 font-semibold">Drag and drop {multiple ? "files" : "a file"} here</p>
      <button type="button" className="btn" onClick={() => input.current?.click()}>Browse Files</button>
      <p className="mt-3 text-sm text-slate-500">{hint}</p>
      <input ref={input} type="file" hidden multiple={multiple} accept={accept?.map((a) => `.${a}`).join(",")}
        onChange={(e) => { const f = [...(e.target.files ?? [])]; e.target.value = ""; if (f.length) onFiles(f); }} />
    </div>
  );
}
