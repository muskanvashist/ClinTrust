import { useState } from "react";

const ICONS = {
  menu: "M4 6h16M4 12h16M4 18h16",
  home: "M3 11l9-8 9 8M5 10v10h14V10",
  upload: "M12 16V4M7 9l5-5 5 5M4 20h16",
  cleaned: "M5 4h14v16H5zM8 12l3 3 5-6",
  ask: "M11 4a7 7 0 100 14 7 7 0 000-14zM16 16l5 5",
  result: "M4 20V10M12 20V4M20 20v-7",
  history: "M12 8v5l3 2M12 3a9 9 0 100 18 9 9 0 000-18z"
};
const LINKS = [["home", "Home"], ["upload", "Add dataset"], ["cleaned", "Cleaned data"], ["ask", "Ask a query"], ["result", "Result"], ["history", "History"]];

function Icon({ name }) {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
      <path d={ICONS[name]} />
    </svg>
  );
}

export default function Sidebar({ page, ready }) {
  const [open, setOpen] = useState(window.innerWidth > 800);
  return (
    <nav className={open ? "side" : "side closed"}>
      <button className="item cursor-target" onClick={() => setOpen(!open)} aria-label="Toggle menu" aria-expanded={open}>
        <Icon name="menu" />
      </button>
            {LINKS.map(([id, label]) => {
        const off = !ready && id !== "home" && id !== "upload" && id !== "history";
        const style = off ? "item off" : page === id ? "item active cursor-target" : "item cursor-target";
        return (
          <a key={id} href={off ? undefined : `#${id}`} className={style} aria-disabled={off}
            title={off ? "Add a dataset first" : label} aria-label={label}>
            <Icon name={id} />
            {open && <span>{label}</span>}
          </a>
        );
      })}
    </nav>
  );
}