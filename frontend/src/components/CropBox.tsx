"use client";
import { useEffect, useRef, useState } from "react";

type Area = { x: number; y: number; w: number; h: number };
const whole: Area = { x: 0, y: 0, w: 100, h: 100 };
const clamp = (n: number) => Math.min(100, Math.max(0, n));

/** Drag on the picture to choose the part to keep. Values are percentages. */
export default function CropBox({ file, onChange }: { file: File; onChange: (v: Record<string, string>) => void }) {
  const [url, setUrl] = useState("");
  const [broken, setBroken] = useState(false);
  const [area, setArea] = useState<Area>(whole);
  const start = useRef<{ x: number; y: number } | null>(null);

  useEffect(() => {
    const next = URL.createObjectURL(file);
    setUrl(next);
    setArea(whole);
    setBroken(false);
    return () => URL.revokeObjectURL(next);
  }, [file]);

  useEffect(() => {
    onChange(Object.fromEntries(Object.entries(area).map(([k, v]) => [k, v.toFixed(2)])));
  }, [area, onChange]);

  const point = (e: React.PointerEvent) => {
    const box = e.currentTarget.getBoundingClientRect();
    return { x: clamp(((e.clientX - box.left) / box.width) * 100), y: clamp(((e.clientY - box.top) / box.height) * 100) };
  };

  if (broken) {
    return (
      <div className="card p-4 text-center">
        <p role="alert" className="text-sm text-amber-700">
          Preview is not available, so cropping is off. HEIC and TIFF photos can still be processed; otherwise the file may be damaged.
        </p>
      </div>
    );
  }

  return (
    <div className="card p-4 text-center">
      <p className="mb-2 text-sm text-slate-500">Drag on the picture to select the area to keep.</p>
      <div className="relative inline-block touch-none select-none overflow-hidden align-top"
        onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); start.current = point(e); }}
        onPointerMove={(e) => {
          if (!start.current) return;
          const a = start.current, b = point(e);
          const next = { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(a.x - b.x), h: Math.abs(a.y - b.y) };
          if (next.w >= 1 && next.h >= 1) setArea(next);
        }}
        onPointerUp={() => { start.current = null; }}
        onPointerCancel={() => { start.current = null; }}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
                {url && <img src={url} alt="Image to crop" onError={() => setBroken(true)} draggable={false} className="max-h-96 max-w-full cursor-crosshair" />}
        <div className="pointer-events-none absolute border-2 border-violet shadow-[0_0_0_9999px_rgba(0,0,0,0.5)]"
          style={{ left: `${area.x}%`, top: `${area.y}%`, width: `${area.w}%`, height: `${area.h}%` }} />
      </div>
      <p className="mt-2 text-sm">Keeping {Math.round(area.w)}% × {Math.round(area.h)}%
        <button type="button" className="ml-3 font-semibold text-violet" onClick={() => setArea(whole)}>Reset</button></p>
    </div>
  );
}
