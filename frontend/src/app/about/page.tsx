import type { Metadata } from "next";

export const metadata: Metadata = { title: "About FILEQORA", description: "What FILEQORA is." };

export default function Page() {
  return (
    <div className="wrap prose-page max-w-3xl py-10">
      <h1 className="text-3xl font-extrabold">About FILEQORA</h1>
      <h2>Our purpose</h2>
      <p>FILEQORA is an all-in-one online file conversion and document management platform that makes working with digital files simple, fast and accessible.</p>
      <h2>Built on open source</h2>
      <p>Processing uses open-source software including LibreOffice, Tesseract, pypdf, pikepdf, PDFium and Pillow.</p>
    </div>
  );
}
