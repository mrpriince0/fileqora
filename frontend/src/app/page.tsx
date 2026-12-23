import Link from "next/link";
import Faq from "@/components/Faq";
import HeroUpload from "@/components/HeroUpload";
import ToolCard from "@/components/ToolCard";
import ToolDirectory from "@/components/ToolDirectory";
import { MAX_MB } from "@/lib/api";
import { popularTools } from "@/lib/tools";

const why = [
  ["Easy to Use", "Upload, choose, download. No learning curve."],
  ["Fast Processing", "Jobs start as soon as your upload finishes."],
  ["Secure File Handling", "Files are validated, isolated and auto-deleted."],
  ["No Mandatory Account", "Use every available tool without signing up."],
  ["Multiple File Formats", "PDF, Office documents, images and CSV."],
  ["Mobile Friendly", "Works on phones, tablets and desktops."],
];
const steps = ["Upload your file", "Select the operation", "Process your file", "Download the result"];

export default function Home() {
  return (
    <div className="wrap">
      <section className="py-14 text-center">
        <h1 className="bg-gradient-to-r from-brand to-violet bg-clip-text pb-2 text-4xl font-extrabold tracking-tight text-transparent sm:text-6xl dark:from-soft dark:to-violet">Every File. One Smart Solution.</h1>
        <p className="mx-auto mt-4 max-w-xl text-lg text-slate-600 dark:text-slate-300">Convert, compress, edit and manage your files effortlessly with FILEQORA.</p>
        <HeroUpload />
      </section>

      <section>
        <h2 className="mb-4 text-2xl font-bold">Popular tools</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{popularTools.map((t) => <ToolCard key={t.slug} tool={t} />)}</div>
      </section>

      <section className="mt-14">
        <h2 className="mb-4 text-2xl font-bold">Explore all tools</h2>
        <ToolDirectory initialCategory="pdf" />
        <Link href="/all-tools" className="mt-4 inline-block font-semibold text-violet">See every tool →</Link>
      </section>

      <section className="mt-14">
        <h2 className="mb-4 text-2xl font-bold">Why choose FILEQORA?</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {why.map(([t, d]) => <div key={t} className="card p-5"><h3 className="font-semibold">{t}</h3><p className="mt-1 text-sm text-slate-500">{d}</p></div>)}
        </div>
      </section>

      <section className="mt-14">
        <h2 className="mb-4 text-2xl font-bold">How it works</h2>
        <ol className="grid gap-4 sm:grid-cols-4">
          {steps.map((s, i) => <li key={s} className="card p-5"><span className="text-3xl font-extrabold text-violet">{i + 1}</span><p className="mt-2 font-semibold">{s}</p></li>)}
        </ol>
      </section>

      <Faq items={[
        ["Is an account required?", "No. All available tools work without registration."],
        ["When are my files deleted?", "Uploads are removed when processing ends. Results are removed after about one hour, or immediately if you choose delete."],
        ["Is it end-to-end encrypted?", "No. The server has to read your file to convert it. Use HTTPS in production to protect files in transit."],
        ["What is the file size limit?", `${MAX_MB} MB per file.`],
      ]} />
    </div>
  );
}
