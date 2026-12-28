import { useEffect, useState } from "react";
import { request } from "../api.js";
import { goTo } from "../App.jsx";
import { addHistory } from "../history.js";

const EMPTY = { diagnosis: "", drug: "", min_age: "", lab: "", compare: "above", value: "", after_drug: false };
const EXAMPLE = { diagnosis: "44054006", drug: "metformin", min_age: "18", lab: "4548-4", compare: "above", value: "5.7", after_drug: true };

export default function Ask({ setResult }) {
  const [form, setForm] = useState(EMPTY);
  const [options, setOptions] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    request("/api/options").then(setOptions).catch((e) => setError(e.message));
  }, []);

  const set = (name) => (e) => setForm({ ...form, [name]: e.target.value });

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    const filled = Object.entries(form).filter(([, v]) => v !== "" && v !== false);
    try {
      const data = await request(`/api/query?${new URLSearchParams(filled)}`);
      const work = filled.map(([k, v]) => `${k}: ${v}`).join(", ");
      addHistory(work, data.refused ? "Hidden" : `${data.count} patients`);
      setResult({ filled, ...data });
      goTo("result");
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  }

  const field = (name, label, type = "text") => (
    <label>
      {label}
      <input type={type} step="any" list={options[name] ? `${name}-list` : undefined} value={form[name]} onChange={set(name)} />
      {options[name] && (
        <datalist id={`${name}-list`}>{options[name].map((o) => <option key={o} value={o} />)}</datalist>
      )}
    </label>
  );

  return (
    <>
      <h1>Ask a query</h1>
      <p>Fill any fields. Patients must match all of them.</p>
      <section>
        <form onSubmit={submit} className="grid">
          {field("diagnosis", "Diagnosis (SNOMED code)")}
          {field("drug", "Drug (generic name)")}
          {field("min_age", "Minimum age at first drug date", "number")}
          {field("lab", "Lab test (LOINC code)")}
          <label>
            Lab value is
            <select value={form.compare} onChange={set("compare")}>
              <option value="above">above</option>
              <option value="below">below</option>
            </select>
          </label>
          {field("value", "Lab value", "number")}
          <label className="check">
            <input type="checkbox" checked={form.after_drug} onChange={(e) => setForm({ ...form, after_drug: e.target.checked })} />
            Lab only on a day after the first drug date
          </label>
          <button className="cursor-target" disabled={busy}>{busy ? "Counting…" : "Get result"}</button>
          <button type="button" className="ghost cursor-target" onClick={() => setForm(EXAMPLE)}>Fill example question</button>
          <button type="button" className="ghost cursor-target" onClick={() => setForm(EMPTY)}>Clear</button>
        </form>
        {error && <p role="alert" className="error">{error}</p>}
      </section>
    </>
  );
}