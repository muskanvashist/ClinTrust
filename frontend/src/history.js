const KEY = "clintrust-history";

export function readHistory() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) || [];
  } catch {
    return [];
  }
}

export function addHistory(work, result) {
  const entry = { time: new Date().toLocaleString(), work, result };
  try {
    localStorage.setItem(KEY, JSON.stringify([entry, ...readHistory()].slice(0, 50)));
  } catch {
    // storage blocked: skip history, keep the app working
  }
}

export const clearHistory = () => localStorage.removeItem(KEY);