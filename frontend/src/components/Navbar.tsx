"use client";
import Link from "next/link";
import { useState } from "react";
import { Menu, X } from "lucide-react";
import Logo from "./Logo";
import ThemeToggle from "./ThemeToggle";
import SearchBox from "./SearchBox";

const links = [
  ["Home", "/"], ["All Tools", "/all-tools"], ["Student Tools", "/all-tools?category=students"], ["PDF Tools", "/all-tools?category=pdf"],
  ["Image Tools", "/all-tools?category=image"], ["Document Tools", "/all-tools?category=to-pdf"],
  ["About", "/about"], ["Contact", "/contact"],
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/90 backdrop-blur dark:border-slate-800 dark:bg-slate-950/90">
      <nav className="wrap flex h-16 items-center justify-between" aria-label="Main">
        <Logo />
        <div className="flex items-center gap-1">
          <ul className={`${open ? "flex" : "hidden"} absolute inset-x-0 top-16 flex-col border-b border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-950 lg:static lg:flex lg:flex-row lg:border-0 lg:bg-transparent lg:p-0 dark:lg:bg-transparent`}>
            {links.map(([label, href]) => (
              <li key={label}>
                <Link href={href} onClick={() => setOpen(false)} className="block rounded-lg px-3 py-2 text-sm font-medium hover:text-violet">{label}</Link>
              </li>
            ))}
          </ul>
                    <SearchBox />
          <ThemeToggle />
          <button className="p-2 lg:hidden" onClick={() => setOpen(!open)} aria-label="Menu" aria-expanded={open}>
            {open ? <X /> : <Menu />}
          </button>
        </div>
      </nav>
    </header>
  );
}
