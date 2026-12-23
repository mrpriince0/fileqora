import Link from "next/link";
import { FileText, Image as ImageIcon, Lock, ScanText, Layers, Table } from "lucide-react";
import type { Tool } from "@/lib/tools";

const icons: Record<string, typeof FileText> = {
  students: ImageIcon, image: ImageIcon, "image-convert": ImageIcon, security: Lock, advanced: ScanText, organize: Layers, spreadsheet: Table,
};

export default function ToolCard({ tool }: { tool: Tool }) {
  const Icon = icons[tool.category] ?? FileText;
  const body = (
    <>
      <span className="mb-3 grid size-10 place-items-center rounded-xl bg-indigo-50 text-brand dark:bg-indigo-950 dark:text-soft"><Icon className="size-5" aria-hidden /></span>
      <h3 className="font-semibold">{tool.name}</h3>
      <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{tool.description}</p>
    </>
  );
  if (!tool.live) {
    return (
      <div className="card h-full p-5 opacity-60">
        {body}
        <span className="mt-3 inline-block rounded-full border border-slate-300 px-2 py-0.5 text-xs dark:border-slate-700">Coming soon</span>
      </div>
    );
  }
  return <Link href={`/${tool.slug}`} className="card block h-full p-5 transition hover:-translate-y-0.5 hover:border-violet">{body}</Link>;
}
