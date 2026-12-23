import data from "@/data/tools.json";

export type Option = {
  name: string; label: string; type: string; default?: string; placeholder?: string;
  required?: boolean; choices?: string[][];
  sets?: Record<string, Record<string, string>>;
  converts?: string[];
};
export type Tool = {
  slug: string; name: string; category: string; description: string; accept: string[]; output: string;
  keywords: string; live: boolean; popular?: boolean; multiple?: boolean; min?: number;
  limitation?: string; options?: Option[]; organizer?: boolean; cropper?: boolean;
};

export const tools = data.tools as unknown as Tool[];
export const categories = data.categories as [string, string][];
export const liveTools = tools.filter((t) => t.live);
export const popularTools = liveTools.filter((t) => t.popular);
export const getTool = (slug: string) => liveTools.find((t) => t.slug === slug);
export const categoryName = (id: string) => categories.find((c) => c[0] === id)?.[1] ?? id;

export function searchTools(query: string, list: Tool[] = tools): Tool[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return list;
  return list
    .filter((t) => {
      const haystack = [t.name, t.keywords, t.output, ...t.accept, categoryName(t.category)].join(" ").toLowerCase();
      return words.every((w) => haystack.includes(w));
    })
    .sort((a, b) => Number(b.live) - Number(a.live)
      || Number(b.name.toLowerCase().includes(query.toLowerCase())) - Number(a.name.toLowerCase().includes(query.toLowerCase())));
}
