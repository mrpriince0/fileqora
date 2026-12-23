import type { Metadata } from "next";

export const metadata: Metadata = { title: "Contact", description: "Contact the FILEQORA team." };

export default function Page() {
  const email = process.env.NEXT_PUBLIC_CONTACT_EMAIL;
  return (
    <div className="wrap prose-page max-w-3xl py-10">
      <h1 className="text-3xl font-extrabold">Contact</h1>
      {email
        ? <p className="mt-4">Email us at <a className="font-semibold text-violet" href={`mailto:${email}`}>{email}</a>.</p>
        : <p className="mt-4">A contact address has not been configured yet.</p>}
    </div>
  );
}
