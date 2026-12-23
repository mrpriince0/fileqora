"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { MAX_MB } from "@/lib/api";
import { setPendingFiles } from "@/lib/handoff";
import { liveTools, popularTools, searchTools } from "@/lib/tools";
import Dropzone from "./Dropzone";

export default function HeroUpload() {
  const router = useRouter();
  const [files, setFiles] = useState<File[]>([]);
  const [query, setQuery] = useState("");
  const exts = files.map((f) => f.name.split(".").pop()!.toLowerCase());
  const matches = files.length
    ? liveTools.filter((t) => exts.every((e) => t.accept.includes(e)) && (files.length === 1 || t.multiple))
    : [];
  const results = query ? searchTools(query, liveTools).slice(0, 6) : [];

  return (
    <div className="mx-auto mt-8 max-w-2xl space-y-4">
      <Dropzone multiple onFiles={setFiles} hint={`PDF, images, Word, Excel, PowerPoint, TXT, CSV · Max ${MAX_MB} MB`} />
      {files.length > 0 && (
        <div className="card p-4" role="status">
          <p className="mb-2 font-semibold">{matches.length ? `Choose what to do with ${files.length} file(s):` : "No tool supports this selection yet."}</p>
          <div className="flex flex-wrap justify-center gap-2">
            {matches.map((t) => (
              <button key={t.slug} className="btn !px-3 !py-2 text-sm" onClick={() => { setPendingFiles(files); router.push(`/${t.slug}`); }}>{t.name}</button>
            ))}
          </div>
        </div>
      )}
      <input className="field" type="search" placeholder="Search tools: PDF to Word, compress, JPG…" aria-label="Search tools"
        value={query} onChange={(e) => setQuery(e.target.value)} />
      <div className="flex flex-wrap justify-center gap-2 text-sm">
        {(query ? results : popularTools.slice(0, 6)).map((t) => (
          <Link key={t.slug} href={`/${t.slug}`} className="rounded-full border border-slate-300 px-3 py-1 hover:border-violet dark:border-slate-700">{t.name}</Link>
        ))}
        {query && !results.length && <span>No available tool matches “{query}”.</span>}
      </div>
    </div>
  );
}
