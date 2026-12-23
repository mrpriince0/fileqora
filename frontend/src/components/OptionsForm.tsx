import type { Option } from "@/lib/tools";

export type Values = Record<string, string>;

export default function OptionsForm({ options, values, onChange }: { options: Option[]; values: Values; onChange: (v: Values) => void }) {
  return (
    <div className="card grid gap-4 p-5 sm:grid-cols-2">
      {options.map((o) => {
        const set = (value: string) => onChange({ ...values, [o.name]: value });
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
              <input className="field mt-1" type={o.type} placeholder={o.placeholder} value={values[o.name] ?? ""}
                autoComplete={o.type === "password" ? "new-password" : "off"} onChange={(e) => set(e.target.value)} />
            )}
          </label>
        );
      })}
    </div>
  );
}
