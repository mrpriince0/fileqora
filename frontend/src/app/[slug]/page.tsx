import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Faq from "@/components/Faq";
import ToolCard from "@/components/ToolCard";
import ToolRunner from "@/components/ToolRunner";
import { MAX_MB } from "@/lib/api";
import { OG_IMAGE, SITE_URL } from "@/lib/site";
import { getTool, liveTools } from "@/lib/tools";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => liveTools.map((t) => ({ slug: t.slug }));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const tool = getTool((await params).slug);
  if (!tool) return {};
  const title = `${tool.name} Online Free`;
  return {
    title, description: tool.description,
    alternates: { canonical: `/${tool.slug}` },
    openGraph: { title, description: tool.description, url: `/${tool.slug}`, siteName: "FILEQORA", type: "website", images: [OG_IMAGE] },
  };
}

export default async function ToolPage({ params }: Props) {
  const tool = getTool((await params).slug);
  if (!tool) notFound();
  const related = liveTools.filter((t) => t.category === tool.category && t.slug !== tool.slug).slice(0, 4);
  const schema = {
    "@context": "https://schema.org", "@type": "WebApplication", name: `FILEQORA ${tool.name}`,
    url: `${SITE_URL}/${tool.slug}`, description: tool.description, applicationCategory: "UtilitiesApplication",
    operatingSystem: "Any", offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
  };
  return (
    <div className="wrap py-10">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }} />
      <div className="mx-auto max-w-3xl">
        <h1 className="text-center text-3xl font-extrabold sm:text-4xl">{tool.name}</h1>
        <p className="mb-6 mt-2 text-center text-slate-600 dark:text-slate-300">{tool.description} Output: {tool.output}.</p>
        {tool.limitation && <p className="mb-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-800 dark:bg-amber-950 dark:text-amber-200"><strong>Please note:</strong> {tool.limitation}</p>}
        <ToolRunner key={tool.slug} tool={tool} />
        <Faq items={[
          [`How do I use ${tool.name}?`, tool.accept.length ? "Add your file, adjust the settings if any, press Process, then download the result." : "Fill in the fields, press Process, then download the result."],
          ["Which files are supported?", tool.accept.length ? `${tool.accept.join(", ").toUpperCase()}, up to ${MAX_MB} MB each.` : "No upload is needed for this tool."],
          ["Are my files stored?", "No permanent storage. Uploads are removed after processing and results after about an hour."],
        ]} />
      </div>
      {related.length > 0 && <section className="mt-14">
        <h2 className="mb-4 text-2xl font-bold">Related tools</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{related.map((t) => <ToolCard key={t.slug} tool={t} />)}</div>
      </section>}
    </div>
  );
}
