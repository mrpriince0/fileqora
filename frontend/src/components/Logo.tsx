import Link from "next/link";

export default function Logo() {
  return (
    <Link href="/" className="flex items-center gap-2 text-lg font-extrabold tracking-tight">
      <span className="grid size-8 place-items-center rounded-lg bg-gradient-to-br from-brand to-violet text-white">F</span>
      FILE<span className="-ml-2 text-violet dark:text-soft">QORA</span>
    </Link>
  );
}
