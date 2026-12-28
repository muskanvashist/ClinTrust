import { useState } from "react";
import { request } from "../api.js";
import { goTo } from "../App.jsx";
import DodgeField from "../DodgeField.jsx";
import { addHistory } from "../history.js";

const NAMES = ["patients", "conditions", "medications", "observations"];

export default function Upload({ setResult }) {
  const [files, setFiles] = useState({});
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [caught, setCaught] = useState(0);
  function choose(event) {
    const chosen = {};
    for (const file of event.target.files) {
      const name = file.name.toLowerCase().replace(".csv", "");
      if (NAMES.includes(name)) chosen[name] = file;
    }
    setFiles(chosen);
    setError("");
  }

  async function start() {
    setError("");
    try {
      for (const name of NAMES) {
        setStatus(`Adding ${name}.csv…`);
        await request(`/api/upload/${name}`, { method: "PUT", body: files[name] });
      }
      setStatus("Cleaning data. Large datasets can take a minute…");
      await request("/api/process", { method: "POST" });
      addHistory("Dataset cleaned", "Success");
      setResult(null);
      goTo("cleaned");
    } catch (e) {
      setError(e.message);
      setStatus("");
    }
  }

  const ready = NAMES.every((name) => files[name]);
  return (
    <>
          <div className="upload-bg" />
      <h1>Add dataset</h1>
      <section>
        <label>
          Select all four CSV files together
          <input type="file" accept=".csv" multiple onChange={choose} disabled={!!status} />
        </label>
        <ul>
          {NAMES.map((name) => (
            <li key={name}>{name}.csv: <b>{files[name] ? "selected" : "missing"}</b></li>
          ))}
        </ul>
        <button className="cursor-target" onClick={start} disabled={!ready || !!status}>Clean this dataset</button>
        <p aria-live="polite">{status}</p>
        {error && <p role="alert" className="cursor-target">{error}</p>}
      </section>
          {status && (
        <section>
          <h2>While you wait, catch the button</h2>
          <p>Caught: <b>{caught}</b></p>
          <DodgeField inkColor="#0b6b62" contrastColor="#ffffff" fieldHeight={220}
            onCatch={() => setCaught((n) => n + 1)} />
        </section>
      )}
    </>
  );
}
