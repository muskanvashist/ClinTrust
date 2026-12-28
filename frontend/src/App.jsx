import { useEffect, useState } from "react";
import Sidebar from "./Sidebar.jsx";
import Home from "./pages/Home.jsx";
import Upload from "./pages/Upload.jsx";
import Cleaned from "./pages/Cleaned.jsx";
import Ask from "./pages/Ask.jsx";
import Result from "./pages/Result.jsx";
import TargetCursor from "./TargetCursor.jsx";
import { request } from "./api.js";
import History from "./pages/History.jsx";
import GhostFibers from "./GhostFibers.jsx";

const PAGES = { home: Home, upload: Upload, cleaned: Cleaned, ask: Ask, result: Result, history: History};
const currentPage = () => (location.hash.slice(1) in PAGES ? location.hash.slice(1) : "home");
export const goTo = (page) => (location.hash = page);

export default function App() {
  const [page, setPage] = useState(currentPage);
  const [result, setResult] = useState(null);

  useEffect(() => {
    const onChange = () => {
      setPage(currentPage());
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);

    const [ready, setReady] = useState(false);
  useEffect(() => {
    request("/api/report").then(() => setReady(true)).catch(() => setReady(false));
  }, [page]);
  const Page = ready || page === "home" || page === "upload"|| page === "history" ? PAGES[page] : Upload;
  return (
    <div className="layout">
      {page !== "home" && (
  <div className="fibers">
    <GhostFibers lightMode glowColor="#0b6b62" secondaryColor="#7b2fb5" layers={2} />
  </div>
)}
      <TargetCursor spinDuration={4} hideDefaultCursor parallaxOn size={25} cornerSize={8} dotSize={3} />
      <Sidebar page={page} ready={ready} />
      <main>
        <Page result={result} setResult={setResult} />
      </main>
    </div>
  );
}
