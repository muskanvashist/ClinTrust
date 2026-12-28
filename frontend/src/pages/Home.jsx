import { useEffect, useRef } from "react";
import "./Home.css";

const CHAPTERS = [
  ["First, the raw files", "PULLED APART.", "Four clinical files. Repeated rows, blank fields, mixed units."],
  ["Then, the cleaning", "STACKED CLEAN.", "Every record is checked. Rejected rows fall out, with a reason."],
  ["Then, the privacy", "NAMES OFF.", "Identities become keyed, made-up IDs before anyone can ask."],
  ["Then, your question", "FOUND.", "Diagnosis, drug, age and lab rules narrow the crowd."],
  ["Finally", "ONE NUMBER.", "You get a total. Never a person."],
];
const FIELDS = ["HbA1c 6.4 %", "SNOMED 44054006", "metformin", "LOINC 4548-4", "START 2015-02-28", "Glucose mg/dL"];
const CARDS = Array.from({ length: 36 }, (_, i) => i);
const rand = (i, n) => (((Math.sin(i * 91.7 + n * 47.3) * 43758.5) % 1) + 1) % 1;

// Position of card i in chapter k: [x, y, z, rotateX, rotateY, rotateZ, opacity]
function pose(i, k) {
  const angle = (i / 36) * Math.PI * 2;
  if (k === 0) return [(rand(i, 1) - 0.5) * 620, (rand(i, 2) - 0.5) * 520, (rand(i, 3) - 0.5) * 500,
    rand(i, 4) * 120 - 60, rand(i, 5) * 160 - 80, rand(i, 6) * 80 - 40, 1];
  if (k === 1) return i % 9 === 0
    ? [(i / 9 - 1.5) * 150, 320, 100, 70, 0, 40, 0.35]
    : [((i % 3) - 1) * 10, 170 - i * 10, 0, 68, 0, -28, 1];
  if (k === 2) return [Math.sin(angle * 3) * 210, (i - 18) * 14, Math.cos(angle * 3) * 210, 0, (angle * 3 * 180) / Math.PI, 0, 1];
  if (k === 3) {
    const hit = i % 4 === 0;
    return hit ? [((i / 4) % 3 - 1) * 150, (Math.floor(i / 12) - 1) * 100, 160, 0, 0, 0, 1]
      : [Math.sin(angle) * 420, (rand(i, 2) - 0.5) * 460, -300, 0, 40, 0, 0.18];
  }
  return [Math.cos(angle) * 250, Math.sin(angle) * 250, -80, 0, 0, (angle * 180) / Math.PI, 0.45];
}

export default function Home() {
  const story = useRef(null);
  const stage = useRef(null);
  const world = useRef(null);
  const cards = useRef([]);
  const words = useRef([]);

  useEffect(() => {
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const mouse = { x: 0, y: 0 };
    let smooth = 0;
    let frame;
    const move = (e) => {
      mouse.x = e.clientX / window.innerWidth - 0.5;
      mouse.y = e.clientY / window.innerHeight - 0.5;
    };
    const draw = (time) => {
      const box = story.current.getBoundingClientRect();
      const goal = Math.min(4, Math.max(0, (-box.top / (box.height - window.innerHeight)) * 4));
      smooth += (goal - smooth) * (calm ? 1 : 0.08);
      const from = Math.min(3, Math.floor(smooth));
      const t = smooth - from;
      const ease = t * t * (3 - 2 * t);
      const chapter = Math.round(smooth);

      cards.current.forEach((card, i) => {
        const a = pose(i, from);
        const b = pose(i, from + 1);
        const [x, y, z, rx, ry, rz, o] = a.map((v, n) => v + (b[n] - v) * ease);
        const float = calm ? 0 : Math.sin(time / 900 + i) * 7;
        card.style.transform = `translate3d(${x}px, ${y + float}px, ${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)`;
        card.style.opacity = o;
        card.classList.toggle("masked", chapter >= 2);
      });
      words.current.forEach((el, i) => {
        const gap = i - smooth;
        el.style.opacity = Math.max(0, 1 - Math.abs(gap) * 2.2);
        el.style.transform = `translateY(${gap * 160}px)`;
        el.style.visibility = Math.abs(gap) < 0.6 ? "visible" : "hidden";
      });
      const spin = calm ? 0 : Math.max(0, 1 - Math.abs(smooth - 2)) * (time / 60);
      world.current.style.transform = `rotateX(${-mouse.y * 14}deg) rotateY(${mouse.x * 20 + spin}deg)`;
      stage.current.dataset.chapter = chapter;
      frame = requestAnimationFrame(draw);
    };
    window.addEventListener("pointermove", move);
    frame = requestAnimationFrame(draw);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("pointermove", move);
    };
  }, []);

  return (
    <div className="story" ref={story}>
      <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Fraunces:ital,wght@1,500&family=Inter:wght@400;600&display=swap" />
      <div className="stage" ref={stage} data-chapter="0">
        <b className="brand">CLINTRUST</b>
        <div className="scene" aria-hidden="true">
          <div className="world" ref={world}>
            {CARDS.map((i) => (
              <div key={i} className="card" ref={(el) => (cards.current[i] = el)}>
                <small>PATIENT</small>
                <strong />
                <em>{FIELDS[i % FIELDS.length]}</em>
              </div>
            ))}
          </div>
          <div className="orb">Σ</div>
        </div>
        {CHAPTERS.map(([kicker, title, text], i) => (
          <div key={title} className="words" ref={(el) => (words.current[i] = el)}>
            <i>{kicker}</i>
            <h1>{title}</h1>
            <p>{text}</p>
            <a className="button cursor-target" href="#upload">Add a dataset</a>
          </div>
        ))}
        <p className="hint">Scroll to follow your data ↓</p>
      </div>
    </div>
  );
}
