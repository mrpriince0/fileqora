"use client";
import { useEffect, useState } from "react";
import { ArrowDown, ArrowUp, FileText, Trash2 } from "lucide-react";
import { formatBytes } from "@/lib/api";

function Preview({ file }: { file: File }) {
  const [url, setUrl] = useState("");
  const [brokenUrl, setBrokenUrl] = useState("");
  const isImage = /^image\/(jpeg|png|webp|bmp)$/.test(file.type);
  useEffect(() => {
    if (!isImage) return;
    const next = URL.createObjectURL(file);
    setUrl(next);
    return () => URL.revokeObjectURL(next);
  }, [file, isImage]);
  // eslint-disable-next-line @next/next/no-img-element
  return url && url !== brokenUrl ? <img src={url} alt="" onError={() => setBrokenUrl(url)} className="size-12 rounded-lg object-cover" /> : <FileText className="size-12 p-2 text-slate-400" />;
}

export default function FileList({ files, onChange }: { files: File[]; onChange: (f: File[]) => void }) {
  const move = (i: number, d: number) => {
    const next = [...files];
    [next[i], next[i + d]] = [next[i + d], next[i]];
    onChange(next);
  };
  return (
    <ul className="space-y-2">
      {files.map((file, i) => (
        <li key={`${file.name}-${i}`} className="card flex items-center gap-3 p-3">
          <Preview file={file} />
          <div className="min-w-0 flex-1"><p className="truncate font-medium">{file.name}</p><p className="text-sm text-slate-500">{formatBytes(file.size)}</p></div>
          {files.length > 1 && <>
            <button onClick={() => move(i, -1)} disabled={i === 0} aria-label="Move up" className="p-1 disabled:opacity-30"><ArrowUp className="size-5" /></button>
            <button onClick={() => move(i, 1)} disabled={i === files.length - 1} aria-label="Move down" className="p-1 disabled:opacity-30"><ArrowDown className="size-5" /></button>
          </>}
          <button onClick={() => onChange(files.filter((_, j) => j !== i))} aria-label="Remove file" className="p-1 text-red-600"><Trash2 className="size-5" /></button>
        </li>
      ))}
    </ul>
  );
}
