export default function Faq({ items }: { items: [string, string][] }) {
  return (
    <section className="mt-14" aria-labelledby="faq">
      <h2 id="faq" className="mb-4 text-2xl font-bold">Frequently asked questions</h2>
      <div className="space-y-3">
        {items.map(([q, a]) => (
          <details key={q} className="card p-4">
            <summary className="cursor-pointer font-semibold">{q}</summary>
            <p className="mt-2 text-slate-600 dark:text-slate-300">{a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}
