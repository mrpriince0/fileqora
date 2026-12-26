"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Search, X } from "lucide-react";
import { liveTools, searchTools } from "@/lib/tools";

export default function SearchBox() {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const router = useRouter();
  const found = query.trim() ? searchTools(query, liveTools).slice(0, 6) : [];
  const close = () => { setOpen(false); setQuery(""); };

  return (
    <>
      <button type="button" className="p-2" onClick={() => (open ? close() : setOpen(true))} aria-label="Search tools" aria-expanded={open}>
        {open ? <X className="size-5" /> : <Search className="size-5" />}
      </button>
      {open && (
        <div className="absolute inset-x-0 top-16 z-30 border-b border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-950">
          <form className="wrap" role="search" onKeyDown={(e) => { if (e.key === "Escape") close(); }}
            onSubmit={(e) => { e.preventDefault(); if (found[0]) { router.push(`/${found[0].slug}`); close(); } }}>
            <input className="field" type="search" autoFocus placeholder="Search tools, e.g. merge, jpg, ocr" aria-label="Search tools"
              value={query} onChange={(e) => setQuery(e.target.value)} />
            {found.length > 0 && (
              <ul className="mt-2">
                {found.map((t) => (
                  <li key={t.slug}>
                    <Link href={`/${t.slug}`} onClick={close} className="block rounded-lg px-3 py-2 text-sm font-medium hover:text-violet">{t.name}</Link>
                  </li>
                ))}
              </ul>
            )}
            {query.trim() && found.length === 0 && <p className="mt-2 text-sm text-slate-500">No tools found.</p>}
          </form>
        </div>
      )}
    </>
  );
}
