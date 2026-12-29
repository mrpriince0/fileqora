import type { Metadata } from "next";
import Footer from "@/components/Footer";
import Navbar from "@/components/Navbar";
import { OG_IMAGE, SITE_URL } from "@/lib/site";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: "FILEQORA — Every File. One Smart Solution.", template: "%s | FILEQORA" },
  description: "Convert, compress, edit and manage your files effortlessly with FILEQORA.",
  openGraph: { siteName: "FILEQORA", type: "website", images: [OG_IMAGE] },
  twitter: { card: "summary_large_image" },
};

// Runs before paint: saved preference first, otherwise the system theme.
const themeScript = `try{var t=localStorage.getItem('theme');if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.classList.add('dark')}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: themeScript }} /></head>
      <body>
        <Navbar />
        <main>{children}</main>
        <Footer />
      </body>
    </html>
  );
}
