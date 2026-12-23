import type { Option } from "@/lib/tools";

export type Values = Record<string, string>;

const PER_INCH: Record<string, number> = { cm: 2.54, mm: 25.4, inch: 1 };

/** Keeps the same physical size when the unit changes. */
function convert(value: string, from: string, to: string, dpi: number) {
  const n = Number(value);
  if (!value || !Number.isFinite(n)) return value;
  const px = from === "px" ? n : (n / PER_INCH[from]) * dpi;
  return to === "px" ? String(Math.round(px)) : String(Number(((px / dpi) * PER_INCH[to]).toFixed(2)));
}

export default function OptionsForm({ options, values, onChange }: { options: Option[]; values: Values; onChange: (v: Values) => void }) {
  return (
    <div className="card grid gap-4 p-5 sm:grid-cols-2">
      {options.map((o) => {
        // A preset fills other fields; editing one of those fields switches the preset to "custom".
        const set = (value: string) => {
          if (o.converts) {
            const dpi = Number(values.dpi) || 200;
            const resized = o.converts.map((k) => [k, convert(values[k] ?? "", values[o.name], value, dpi)]);
            return onChange({ ...values, ...Object.fromEntries(resized), [o.name]: value });
          }
          const preset = options.find((p) => p.sets && Object.values(p.sets).some((fields) => o.name in fields));
          onChange({ ...values, ...o.sets?.[value], ...(preset && { [preset.name]: "custom" }), [o.name]: value });
        };
        if (o.type === "checkbox") {
          return (
            <label key={o.name} className="flex items-center gap-2 font-medium">
              <input type="checkbox" checked={values[o.name] === "true"} onChange={(e) => set(e.target.checked ? "true" : "")} /> {o.label}
            </label>
          );
        }
        return (
          <label key={o.name} className="block text-sm font-medium">
            {o.label}
            {o.type === "select" ? (
              <select className="field mt-1" value={values[o.name] ?? ""} onChange={(e) => set(e.target.value)}>
                {o.choices?.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
            ) : (
              <input className="field mt-1" type={o.type} step={o.type === "number" ? "any" : undefined} placeholder={o.placeholder} value={values[o.name] ?? ""}
                autoComplete={o.type === "password" ? "new-password" : "off"} onChange={(e) => set(e.target.value)} />
            )}
          </label>
        );
      })}
    </div>
  );
}
