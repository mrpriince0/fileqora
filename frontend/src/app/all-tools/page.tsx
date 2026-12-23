import type { Metadata } from "next";
import ToolDirectory from "@/components/ToolDirectory";

export const metadata: Metadata = { title: "All Tools", description: "Browse every FILEQORA PDF, image and document tool." };

export default async function AllTools({ searchParams }: { searchParams: Promise<{ category?: string }> }) {
  const { category = "all" } = await searchParams;
  return (
    <div className="wrap py-10">
      <h1 className="mb-4 text-3xl font-extrabold">All tools</h1>
      <ToolDirectory key={category} initialCategory={category} />
    </div>
  );
}
