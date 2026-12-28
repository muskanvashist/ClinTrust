import { useEffect, useState } from "react";
import { request } from "../api.js";
import Table from "../Table.jsx";

const DECISIONS = [
  ["Dates and timestamps", "Keep the calendar date as written", "The question compares days, and time zone conversion could move a day."],
  ["Repeated rows", "Remove exact copies", "A copy is the same event recorded twice."],
  ["Blank STOP date", "Keep the row", "It usually means the condition or medicine is ongoing."],
  ["Blank code, value or drug", "Reject the row", "The record cannot be used without it."],
  ["STOP before START", "Clear STOP, keep the row", "The start date is still useful."],
  ["Impossible, future or pre-birth date", "Reject the row", "The event cannot have happened then."],
  ["Unknown patient", "Reject the row", "It cannot be linked to anyone."],
  ["Lab units", "Convert known units, reject unknown ones", "Each test must be comparable."],
  ["Names, addresses, ID numbers", "Replace with keyed HMAC IDs", "Stable links without exposing identity."],
  ["All dates", "Shift by the same days per patient", "Hides real dates and keeps the time between events."],
];

export default function Cleaned() {
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    request("/api/report").then(setReport).catch((e) => setError(e.message));
  }, []);

  if (error) return <><p role="alert">{error}</p><a className="button" href="#upload">Add a dataset</a></>;
  if (!report) return <p>Loading…</p>;

  const files = Object.entries(report.files);
  const total = (key) => files.reduce((sum, [, f]) => sum + f[key], 0);
  const stats = [
    ["Rows read", total("read")],
    ["Accepted", total("accepted")],
    ["Rejected", total("rejected")],
    ["Quality", `${((100 * total("accepted")) / (total("read") || 1)).toFixed(2)}%`],
  ];

  return (
    <>
      <div className="bar">
        <h1>Cleaned data</h1>
        <a className="button cursor-target" href="#ask">Ask a query</a>
      </div>
      <div className="grid">
        {stats.map(([label, value]) => (
          <section key={label}><p>{label}</p><p className="stat">{value.toLocaleString()}</p></section>
        ))}
      </div>
      <section>
        <h2>Files</h2>
        <Table head={["File", "Read", "Accepted", "Rejected"]}
          rows={files.map(([name, f]) => [name, f.read, f.accepted, f.rejected])} />
      </section>
      <section>
        <h2>What was removed and why</h2>
        {report.rejections.length ? (
          <Table head={["File", "Reason", "Rows"]} rows={report.rejections.map((r) => [r.file, r.reason, r.rows])} />
        ) : <p>No rows were rejected.</p>}
      </section>
      <section>
        <h2>What was changed</h2>
        <Table head={["Change", "Rows"]} rows={Object.entries(report.changes)} />
      </section>
      <section>
        <h2>How we decided</h2>
        <Table head={["Case", "Decision", "Why"]} rows={DECISIONS} />
      </section>
    </>
  );
}
