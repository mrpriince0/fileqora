import Link from "next/link";
import Logo from "./Logo";

const links = [["About FILEQORA", "/about"], ["All Tools", "/all-tools"], ["Privacy Policy", "/privacy"], ["Terms of Service", "/terms"], ["Contact", "/contact"]];

export default function Footer() {
  return (
    <footer className="mt-20 border-t border-slate-200 py-10 dark:border-slate-800">
      <div className="wrap flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
        <div><Logo /><p className="mt-2 text-sm text-slate-500">Every File. One Smart Solution.</p></div>
        <ul className="flex flex-wrap gap-4 text-sm">
          {links.map(([label, href]) => <li key={href}><Link className="hover:text-violet" href={href}>{label}</Link></li>)}
                    <li><a className="hover:text-violet" href="https://github.com/mrpriince0/fileqora" target="_blank" rel="noopener noreferrer">Source Code</a></li>
        </ul>
      </div>
            <p className="wrap mt-6 text-xs text-slate-500">© {new Date().getFullYear()} FILEQORA. Licensed under AGPL-3.0.</p>
    </footer>
  );
}
