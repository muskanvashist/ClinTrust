import Table from "../Table.jsx";

const LABELS = {
  diagnosis: "Diagnosis", drug: "Drug", min_age: "Minimum age", lab: "Lab test",
  compare: "Comparison", value: "Lab value", after_drug: "Only after first drug date",
};
const show = (r) => (r.refused ? "Hidden" : r.count.toLocaleString());

export default function Result({ result }) {
  if (!result) return <><p>No result yet.</p><a className="button" href="#ask">Ask a query</a></>;

  return (
    <>
      <div className="bar">
        <h1>Result</h1>
        <a className="button cursor-target" href="#ask">New query</a>
      </div>
      <section className="answer">
        <p>Matching patients</p>
        <p className="big">{show(result)}</p>
        {result.refused && <p>{result.reason}</p>}
      </section>
      <section>
        <h2>Your question</h2>
        <Table head={["Filter", "Value"]} rows={result.filled.map(([k, v]) => [LABELS[k], String(v)])} />
      </section>
      {result.stress.length > 0 && (
        <section>
          <h2>Answer stress test</h2>
          <p>The count when one rule is removed. Unsafe numbers stay hidden.</p>
          <Table head={["Change", "Patients"]} rows={result.stress.map((s) => [s.rule, show(s)])} />
        </section>
      )}
      <p>Individual patients are never listed, to protect their privacy.</p>
    </>
  );
}
