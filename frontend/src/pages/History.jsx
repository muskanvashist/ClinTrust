import { useState } from "react";
import { clearHistory, readHistory } from "../history.js";
import Table from "../Table.jsx";

export default function History() {
  const [items, setItems] = useState(readHistory);

  function clear() {
    clearHistory();
    setItems([]);
  }

  return (
    <>
      <h1>History</h1>
      <section>
        {items.length ? (
          <Table head={["When", "Work", "Result"]} rows={items.map((i) => [i.time, i.work, i.result])} />
        ) : <p>No work yet.</p>}
      </section>
      {items.length > 0 && <button className="cursor-target" onClick={clear}>Clear history</button>}
    </>
  );
}