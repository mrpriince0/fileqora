"use client";
import { useState } from "react";
import { categories, searchTools, tools } from "@/lib/tools";
import ToolCard from "./ToolCard";

export default function ToolDirectory({ initialCategory = "all" }: { initialCategory?: string }) {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState(initialCategory);
  const found = searchTools(query, tools.filter((t) => category === "all" || t.category === category))
    .slice().sort((a, b) => Number(b.live) - Number(a.live));
  return (
    <div>
      <input className="field" type="search" placeholder="Search by name, format or keyword" aria-label="Search tools"
        value={query} onChange={(e) => setQuery(e.target.value)} />
      <div className="my-4 flex flex-wrap gap-2">
        {[["all", "All"], ...categories].map(([id, label]) => (
          <button key={id} onClick={() => setCategory(id)} aria-pressed={category === id}
            className={`rounded-full border px-3 py-1.5 text-sm ${category === id ? "border-brand bg-brand text-white" : "border-slate-300 dark:border-slate-700"}`}>{label}</button>
        ))}
      </div>
      {found.length === 0 && <p>No tools found.</p>}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{found.map((t) => <ToolCard key={t.slug} tool={t} />)}</div>
    </div>
  );
}
