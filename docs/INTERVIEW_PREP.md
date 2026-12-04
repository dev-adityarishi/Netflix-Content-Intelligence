# Interview Prep — Netflix Content Intelligence Dashboard

This is your prep sheet, not documentation for the app. Read it once, then skim it again the morning of an interview. It's organized in three layers: what to say depending on how much time/interest you're given, a deep Q&A on the two hardest decisions in this project, and a diagram you can pull up on screen share.

The architecture diagram lives at `docs/architecture-diagram.svg` — open it in a browser tab before the call so it's one click away.

---

## Layer 1: The 30-second answer

Use this when asked "tell me about a project" cold, with no follow-up room yet.

> "I took a Netflix EDA notebook I'd already built and turned it into an 11-page interactive BI dashboard. The interesting engineering part wasn't the charts — it was catching a data integrity bug where cleaning had inflated the row count 20x, and later adding a live SQL query engine with crash isolation so arbitrary user input couldn't take down the app. It's deployed publicly on Streamlit Community Cloud."

Stop there. Let them ask a follow-up rather than continuing to talk — the pause signals you have more, without dumping it all at once.

---

## Layer 2: The 2-minute answer

Use this when they say "go on" or "walk me through it."

**Structure: what it is → the one bug you caught → the one system you designed → where it lives now.**

1. **What it is**: "A Netflix content analytics dashboard — Streamlit and Plotly on top of a pandas-cleaned dataset of about 8,800 titles. Filterable by country, genre, actor, director, rating, year, runtime, seasons."

2. **The bug**: "While building it, I noticed the cleaned CSV had 201,991 rows for only 8,807 actual titles. The cleaning step had unnested cast, country, and genre into one row per value — so one title with 5 cast members and 3 countries became 15 rows. If I'd built KPIs directly on that, every count would have been wrong by a huge factor. I built a data-loading layer with two explicit views — one deduplicated for counting titles, one exploded for counting genre/actor/country combinations — and every page picks the right one on purpose."

3. **The system**: "Later I added a SQL Explorer page — real SQL against the dataset via DuckDB, since SQL's on my resume but the dashboard was pure pandas. While testing it I hit an actual native engine crash. Since that page takes arbitrary user input, I couldn't just hope it wouldn't happen again — so I moved query execution into an isolated worker process with a timeout, so a bad query kills only itself, not the app."

4. **Where it lives**: "It's on GitHub with a live Streamlit Cloud deployment, so it's a real link, not just a repo."

---

## Layer 3: The 5-minute deep dive

Use this when they explicitly want depth (system design round, or "let's go deeper on that"). Pull up `docs/architecture-diagram.svg` here if you're screen-sharing.

Walk the diagram left to right / top to bottom:

- **Notebook** — stays the single source of truth for cleaning and EDA. Never touched by the dashboard, never re-run by it.
- **data/** — the interface. Three cleaned CSVs. This boundary matters: the dashboard doesn't know or care how the notebook produced them, it just consumes a stable contract.
- **Streamlit dashboard app**, broken into three folders with one job each:
  - `utils/` — no UI code at all. Data loading (`loader.py`), filtering (`preprocessing.py`), formatting/theming (`helpers.py`), and the SQL engine (`sql_engine.py`).
  - `components/` — reusable UI: the sidebar (used identically on all 11 pages), KPI cards, chart builders, table rendering.
  - `pages/` — intentionally thin. Every page just composes `utils` + `components`; there's no logic duplicated 11 times.
- **Deployed** — Streamlit Community Cloud, so there's a real URL to hand someone.

Then land on the two decisions worth explaining in depth — go to Layer 4 for the actual Q&A content on these.

---

## Layer 4: Deep Q&A on the two hardest decisions

### Decision 1 — the exploded/deduplicated data split

**Q: Walk me through the data problem you found.**
A: The notebook's cleaning step took `cast`, `country`, and `listed_in` — each a comma-separated multi-value field — and exploded them into one row per value, as prep for per-value analysis (which genres are most common, which countries produce the most content, etc). That's a completely reasonable thing to do for that kind of analysis. The problem is that it's a bad shape to build a dashboard directly on top of, because it silently breaks anything that counts titles.

**Q: How did you find it?**
A: Before writing any dashboard code, I checked `df.shape` against `df["show_id"].nunique()`. Row count was ~202,000, unique titles were 8,807. That 20x gap made it obvious something structural was going on, and tracing it back showed it was the explode step.

**Q: How did you fix it, concretely?**
A: I didn't fix the notebook — that shape is correct for the notebook's own analysis. Instead, `utils/loader.py` exposes two read functions: `load_exploded_data()` returns the full 202K-row frame, for anything that needs one row per genre/actor/country combination. `load_unique_titles()` deduplicates on `show_id` and is used for anything counting titles — KPI cards, ratings distribution, timelines. Every one of the 11 pages picks one or the other deliberately, and the choice is commented in the code, not left implicit.

**Q: What would you have missed if you hadn't caught this?**
A: The "Total Titles" KPI would have shown 201,991 instead of 8,807 — off by more than 20x. Genre and country charts would have been fine by coincidence (since one row per genre-value is actually what you want there), but ratings distribution, runtime distribution, and any release-year timeline would have wildly overcounted specific titles based on how many cast members or countries they happened to have.

**Q: How would you generalize this lesson?**
A: Before building anything downstream of a cleaned dataset, check whether "number of rows" and "number of real-world entities" are the same number. If they're not, that gap has to be handled explicitly and early, not patched per-chart later.

### Decision 2 — SQL Explorer crash isolation

**Q: Why add a SQL page at all?**
A: My resume lists SQL as a skill, but the entire dashboard was pandas-only — there was a gap between what I claimed and what the project demonstrated. So I added a page where you can run real SQL against the same dataset, via DuckDB, which can query pandas DataFrames directly without a separate database file.

**Q: What went wrong, and what did you do about it?**
A: While testing it, a query reliably crashed the underlying database engine — a native-code segfault, not a Python exception. That distinction matters: `try/except` cannot catch a segfault, because the entire process dies, not just the current function call. Since this page accepts arbitrary user-typed SQL, I had no guarantee some input, some day, wouldn't hit a similar crash — and I didn't want one bad query taking down the whole dashboard for every other user's session.

**Q: What's the actual fix?**
A: Query execution runs inside a `ProcessPoolExecutor` with a single worker and a 15-second timeout. If the worker process crashes, Python's `concurrent.futures` surfaces that as a `BrokenExecutor` exception in the *parent* process — which I catch, show the user a clean error message, and rebuild a fresh worker for the next query. The main Streamlit process never goes down.

**Q: What's the tradeoff?**
A: Every query now pays a small cost: the worker process can't share the parent's in-memory state, so it rebuilds its own DuckDB connection from the CSVs on first use. In exchange, a crash is contained to a single query instead of the whole session. For a page whose entire purpose is running untrusted, arbitrary input, that's the right trade.

**Q: How did you verify the isolation actually works, rather than just hoping?**
A: I deliberately reproduced the crash and confirmed, across repeated runs, that the parent process stayed alive, returned a clean error, and successfully served the next query afterward. I also tested the same query logic completely outside any isolation layer to confirm it worked correctly in normal conditions — so I know the isolation is doing its job specifically around the failure case, not just always failing.

**Q: Why not just catch the exception normally?**
A: Because a segfault isn't a Python exception — it's the OS terminating the process. There's no `except` clause that intercepts that from inside the same process. Isolating the risky work in a separate process is the standard pattern for exactly this situation: contain a crash you can't prevent, rather than trying to prevent every possible crash.

---

## If they push on weaknesses

Don't claim it's finished. Say this:

- "Business Insights text is currently static, written from the notebook's findings — not recomputed live from whatever the user has filtered. That's the next thing I'd make dynamic."
- "Error handling exists around the SQL engine specifically, but isn't uniform across the whole app yet — a missing data file elsewhere would still show a raw traceback."
- "There's no formal test suite yet — I verified every page with Streamlit's own `AppTest` harness during development, but that's manual verification, not CI-enforced tests."

This reads as more senior than insisting there are no gaps.

## The closing line, if asked what you learned

> "That the hardest part of a dashboard isn't the charts — it's making sure the numbers underneath are actually right, and that the failure modes you don't expect, like a database engine crashing on bad input, don't take the whole thing down with them."
