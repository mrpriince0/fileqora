import type { Metadata } from "next";

export const metadata: Metadata = { title: "Terms of Service", description: "Rules for using FILEQORA." };

export default function Page() {
  return (
    <div className="wrap prose-page max-w-3xl py-10">
      <h1 className="text-3xl font-extrabold">Terms of Service</h1>
      <h2>Your files</h2>
      <p>Upload only files you own or are authorised to process. Do not use FILEQORA to break protections or for unlawful content.</p>
      <h2>No warranty</h2>
      <p>The service is provided as is. Conversions may not preserve formatting exactly. Keep your original files and check results before relying on them.</p>
    </div>
  );
}
