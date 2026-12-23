import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/site";
import { liveTools } from "@/lib/tools";

export default function sitemap(): MetadataRoute.Sitemap {
  const paths = ["", "/all-tools", "/about", "/contact", "/privacy", "/terms", ...liveTools.map((t) => `/${t.slug}`)];
  return paths.map((p) => ({ url: `${SITE_URL}${p}` }));
}
