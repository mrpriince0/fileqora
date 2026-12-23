"use client";
import { useEffect, useState } from "react";
import { ArrowLeft, ArrowRight, Copy, RotateCw, Trash2 } from "lucide-react";

type Item = { key: number; page: number; rotation: number };
const MAX_PAGES = 300;

/** Thumbnails are rendered in the browser; the file is only uploaded when you press Process. */
export default function PageOrganizer({ file, onChange }: { file: File; onChange: (order: string) => void }) {
  const [thumbs, setThumbs] = useState<string[]>([]);
  const [items, setItems] = useState<Item[]>([]);
  const [error, setError] = useState("");
  const [dragged, setDragged] = useState<number | null>(null);

  useEffect(() => {
    let cancelled = false;
    let destroy: (() => Promise<void>) | undefined;
    setThumbs([]); setItems([]); setError("");
    (async () => {
      const pdfjs = await import("pdfjs-dist/legacy/build/pdf.mjs");
      pdfjs.GlobalWorkerOptions.workerSrc = new URL("pdfjs-dist/legacy/build/pdf.worker.min.mjs", import.meta.url).toString();
      const task = pdfjs.getDocument({ data: await file.arrayBuffer() });
      destroy = () => task.destroy();
      const doc = await task.promise;
      if (doc.numPages > MAX_PAGES) throw new Error(`PDFs are limited to ${MAX_PAGES} pages.`);
      if (cancelled) return;
      setItems(Array.from({ length: doc.numPages }, (_, i) => ({ key: i, page: i + 1, rotation: 0 })));
      for (let n = 1; n <= doc.numPages && !cancelled; n++) {
        const page = await doc.getPage(n);
        const base = page.getViewport({ scale: 1 });
        const viewport = page.getViewport({ scale: 180 / Math.max(base.width, base.height) });
        const canvas = document.createElement("canvas");
        canvas.width = Math.ceil(viewport.width);
        canvas.height = Math.ceil(viewport.height);
        await page.render({ canvas, viewport }).promise;
        const url = canvas.toDataURL("image/jpeg", 0.8);
        if (!cancelled) setThumbs((t) => [...t, url]);
      }
    })().catch((e) => {
      if (cancelled) return;
      setError(e?.name === "PasswordException" ? "This PDF is password protected. Unlock it first."
        : e?.message?.startsWith("PDFs are limited") ? e.message : "Could not preview this PDF. It may be corrupted.");
    });
    return () => { cancelled = true; void destroy?.(); };
  }, [file]);

  useEffect(() => {
    onChange(items.map((i) => (i.rotation ? `${i.page}r${i.rotation}` : `${i.page}`)).join(","));
  }, [items, onChange]);

  const move = (from: number, to: number) => setItems((list) => {
    if (to < 0 || to >= list.length) return list;
    const next = [...list];
    next.splice(to, 0, ...next.splice(from, 1));
    return next;
  });
  const rotate = (i: number) => setItems((l) => l.map((x, j) => (j === i ? { ...x, rotation: (x.rotation + 90) % 360 } : x)));
  const duplicate = (i: number) => setItems((l) => l.length >= MAX_PAGES ? l
    : [...l.slice(0, i + 1), { ...l[i], key: Math.max(...l.map((x) => x.key)) + 1 }, ...l.slice(i + 1)]);
  const remove = (i: number) => setItems((l) => l.filter((_, j) => j !== i));

  if (error) return <p role="alert" className="card p-4 text-red-600">{error}</p>;
  if (!items.length) return <p className="card p-4 text-center" role="status">Loading pages…</p>;

  const button = "rounded p-1 hover:bg-slate-100 disabled:opacity-30 dark:hover:bg-slate-800";
  return (
    <div>
      <p className="mb-2 text-sm text-slate-500">Drag pages to reorder, or use the arrows. {items.length} page(s) in the new PDF.</p>
      <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4">
        {items.map((item, i) => (
          <li key={item.key} draggable
            onDragStart={(e) => { setDragged(i); e.dataTransfer.setData("text/plain", String(i)); }}
            onDragEnd={() => setDragged(null)}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => { e.preventDefault(); e.stopPropagation(); const from = e.dataTransfer.getData("text/plain"); if (from !== "") move(Number(from), i); setDragged(null); }}
            className={`card cursor-move p-2 ${dragged === i ? "opacity-50" : ""}`}>
            <div className="grid h-48 place-items-center overflow-hidden">
              {thumbs[item.page - 1]
                // eslint-disable-next-line @next/next/no-img-element
                ? <img src={thumbs[item.page - 1]} alt={`Page ${item.page}`} draggable={false}
                    className="max-h-40 max-w-full border border-slate-200 transition" style={{ transform: `rotate(${item.rotation}deg)` }} />
                : <span className="text-sm text-slate-400">Loading…</span>}
            </div>
            <p className="text-center text-xs text-slate-500">Page {item.page}</p>
            <div className="mt-1 flex justify-between">
              <button type="button" className={button} onClick={() => move(i, i - 1)} disabled={i === 0} aria-label={`Move page ${item.page} earlier`}><ArrowLeft className="size-4" /></button>
              <button type="button" className={button} onClick={() => rotate(i)} aria-label={`Rotate page ${item.page}`}><RotateCw className="size-4" /></button>
              <button type="button" className={button} onClick={() => duplicate(i)} aria-label={`Duplicate page ${item.page}`}><Copy className="size-4" /></button>
              <button type="button" className={`${button} text-red-600`} onClick={() => remove(i)} disabled={items.length === 1} aria-label={`Delete page ${item.page}`}><Trash2 className="size-4" /></button>
              <button type="button" className={button} onClick={() => move(i, i + 1)} disabled={i === items.length - 1} aria-label={`Move page ${item.page} later`}><ArrowRight className="size-4" /></button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
