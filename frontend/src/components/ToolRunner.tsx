"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { CheckCircle2, Download, Loader2, ShieldCheck, TriangleAlert } from "lucide-react";
import { deleteJob, downloadUrl, formatBytes, jobStatus, MAX_MB, upload, type JobRef, type JobStatus } from "@/lib/api";
import { clearPendingFiles, takePendingFiles } from "@/lib/handoff";
import type { Tool } from "@/lib/tools";
import CropBox from "./CropBox";
import Dropzone from "./Dropzone";
import FileList from "./FileList";
import PageOrganizer from "./PageOrganizer";
import OptionsForm, { type Values } from "./OptionsForm";

type Phase =
  | { name: "idle" } | { name: "uploading"; progress: number } | { name: "processing" }
  | { name: "done"; job: JobRef; result: JobStatus };

const extension = (name: string) => name.split(".").pop()?.toLowerCase() ?? "";
const defaults = (tool: Tool): Values => Object.fromEntries((tool.options ?? []).map((o) => [o.name, o.default ?? ""]));

export default function ToolRunner({ tool }: { tool: Tool }) {
  const [files, setFiles] = useState<File[]>([]);
  const [values, setValues] = useState<Values>(() => defaults(tool));
  const [phase, setPhase] = useState<Phase>({ name: "idle" });
  const [error, setError] = useState("");
  const alive = useRef(true);

  const add = (incoming: File[]) => {
    setError("");
    const bad = incoming.find((f) => !tool.accept.includes(extension(f.name)));
    if (bad) return setError(`Unsupported file type. Allowed: ${tool.accept.join(", ")}`);
    if (incoming.some((f) => f.size > MAX_MB * 1048576)) return setError(`Each file must be ${MAX_MB} MB or smaller.`);
    if (incoming.some((f) => f.size === 0)) return setError("The file is empty.");
    setFiles((current) => (tool.multiple ? [...current, ...incoming].slice(0, 20) : incoming.slice(0, 1)));
  };

  useEffect(() => {
    alive.current = true;
    const pending = takePendingFiles();
    if (pending.length) { setFiles(tool.multiple ? pending : pending.slice(0, 1)); clearPendingFiles(); }
    return () => { alive.current = false; };
  }, [tool]);

  const missing = (tool.options ?? []).find((o) => o.required && !values[o.name]);
  const needsFiles = tool.accept.length > 0;
  const ready = files.length >= (tool.min ?? 1) && !missing && (!tool.organizer || !!values.order) && (!tool.cropper || !!values.w);
  const setOrder = useCallback((order: string) => setValues((v) => ({ ...v, order })), []);
  const setCrop = useCallback((area: Values) => setValues((v) => ({ ...v, ...area })), []);

  async function process() {
    setError("");
    setPhase({ name: "uploading", progress: 0 });
    try {
      const options = { ...values, ...("keep_aspect" in values && { keep_aspect: values.keep_aspect === "true" }) };
      const job = await upload(tool.slug, files, options, (progress) =>
        setPhase(progress < 100 ? { name: "uploading", progress } : { name: "processing" }));
      setPhase({ name: "processing" });
      while (alive.current) {
        const result = await jobStatus(job);
        if (result.status === "done") return setPhase({ name: "done", job, result });
        if (result.status === "failed") throw new Error(result.error ?? "Processing failed.");
        await new Promise((r) => setTimeout(r, 1000));
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setPhase({ name: "idle" });
    }
  }

  const reset = () => { setFiles([]); setValues(defaults(tool)); setPhase({ name: "idle" }); setError(""); };
  const busy = phase.name === "uploading" || phase.name === "processing";

  return (
    <div className="space-y-4">
      {phase.name === "idle" && <>
        {needsFiles && <Dropzone accept={tool.accept} multiple={tool.multiple} onFiles={add}
          hint={`Supported: ${tool.accept.join(", ").toUpperCase()} · Max ${MAX_MB} MB per file`} />}
        {files.length > 0 && <FileList files={files} onChange={setFiles} />}
        {tool.organizer && files[0] && <PageOrganizer file={files[0]} onChange={setOrder} />}
        {tool.cropper && files[0] && <CropBox file={files[0]} onChange={setCrop} />}
        {(files.length > 0 || !needsFiles) && tool.options && <OptionsForm options={tool.options} values={values} onChange={setValues} />}
        <button className="btn w-full" disabled={!ready} onClick={process}>Process with {tool.name}</button>
        {(files.length > 0 || !needsFiles) && !ready && (missing || files.length < (tool.min ?? 1)) && <p className="text-sm text-slate-500">{missing ? `Fill in: ${missing.label}` : `Add at least ${tool.min} files.`}</p>}
      </>}

      {busy && (
        <div className="card p-8 text-center" role="status">
          <Loader2 className="mx-auto size-8 animate-spin text-violet" />
          <p className="mt-3 font-semibold">{phase.name === "uploading" ? `Uploading ${phase.progress}%` : "Processing your file…"}</p>
          <progress className="mt-3 w-full accent-violet" max={100} value={phase.name === "uploading" ? phase.progress : undefined} />
        </div>
      )}

      {phase.name === "done" && (
        <div className="card p-8 text-center" role="status">
          <CheckCircle2 className="mx-auto size-10 text-emerald-600" />
          <p className="mt-2 text-lg font-bold">Your file is ready</p>
          <p className="break-all text-sm text-slate-500">{phase.result.filename}</p>
          {needsFiles && <p className="mt-1 text-sm">Original: {formatBytes(phase.result.input_bytes)} → Output: {formatBytes(phase.result.output_bytes ?? 0)}</p>}
          {phase.result.note && <p className="mt-2 text-sm text-amber-700 dark:text-amber-400">{phase.result.note}</p>}
          <div className="mt-4 flex flex-wrap justify-center gap-3">
            <a className="btn" href={downloadUrl(phase.job)}><Download className="size-5" /> Download result</a>
            <button className="rounded-xl border border-slate-300 px-5 py-3 font-semibold dark:border-slate-700"
              onClick={() => { void deleteJob(phase.job).catch(() => {}); reset(); }}>{needsFiles ? "Delete and convert another file" : "Delete and make another"}</button>
          </div>
        </div>
      )}

      {error && <p role="alert" className="flex items-center gap-2 rounded-xl bg-red-50 p-3 text-red-700 dark:bg-red-950 dark:text-red-300"><TriangleAlert className="size-5 shrink-0" />{error}</p>}
      <p className="flex items-center justify-center gap-2 text-center text-sm text-slate-500">
        <ShieldCheck className="size-4 shrink-0" />Your privacy matters. Files are processed securely and automatically deleted after processing.
      </p>
      <p className="text-center text-xs text-slate-500">Uploads are removed as soon as processing ends. Results stay up to about 1 hour for download.</p>
    </div>
  );
}
