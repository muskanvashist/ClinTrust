# Design (one page)
**Flow:** CSV -> validate and log -> pseudonymize and shift -> SQLite -> API -> dashboard.

**Original feature:** Answer Stress Test, taken from sensitivity analysis in research. It shows how the
count moves when one rule changes. Every number passes the privacy guard.

**Several queries that reveal one person:** asking "all patients on drug X" and then "all on drug X except
one trait" exposes that person by subtraction. The guard remembers each answered patient set (and the whole
population) and refuses a new set differing from one by 1-9 patients.

**Limits**
- Guard memory resets on restart and does not stop attacks combining three or more answers.
  Production needs per-user audit logs, query budgets and added noise.
- Adding a dataset again resets the guard memory.
- No login or rate limit. Local use only.
- Same key gives stable IDs; losing it changes them. Date shift keeps intervals, so it is not anonymity.
- Drug names are derived from RxNorm description text, not a drug dictionary.
- Same column meanings and code systems are required.

**Left out:** ML, LLMs, cloud, Docker (not needed to answer the question correctly).

**AI log** (edit so it matches what you really did)
- Used Claude for planning, code and tests.
- Changed: AI proposed plain HTML instead of React; I rejected it and kept React + Vite.
- AI wrote the code without seeing the real CSV files; column names were assumed. Result of my check: ____
- AI got wrong / I changed: ____
