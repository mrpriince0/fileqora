import Link from "next/link";

export default function NotFound() {
  return (
    <div className="wrap py-24 text-center">
      <h1 className="text-3xl font-extrabold">Page not found</h1>
      <Link href="/all-tools" className="btn mt-6">Browse all tools</Link>
    </div>
  );
}
