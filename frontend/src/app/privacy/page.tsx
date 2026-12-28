import type { Metadata } from "next";

export const metadata: Metadata = { title: "Privacy Policy", description: "How FILEQORA handles your files." };

export default function Page() {
  return (
    <div className="wrap prose-page max-w-3xl py-10">
      <h1 className="text-3xl font-extrabold">Privacy Policy</h1>
      <h2>Files</h2>
      <p>Uploaded files are processed on our server and removed when processing ends. Generated files are deleted after about one hour, or earlier if you delete them.</p>
      <h2>Logs and data</h2>
      <p>We do not log file contents or file names. Your IP address is held briefly in memory for rate limiting. Your theme choice is saved in your own browser.</p>
      <h2>Hosting</h2>
      <p>The website and server run on third-party hosting (Vercel and Render, behind Cloudflare). These providers may keep standard technical logs, such as IP addresses and request times, under their own policies.</p>
      <h2>Encryption</h2>
      <p>FILEQORA is not end-to-end encrypted: the server must read a file to process it.</p>
    </div>
  );
}
