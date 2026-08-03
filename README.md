# 🎵 Music Recommender — VibeMatch

*A small, transparent music recommender that turns a listener's taste into its
top song picks — and can explain, in plain English, why it chose each one.*

---

## The Original Project (Modules 1–3)

**Name:** Music Recommender (my build is **VibeMatch**).

The project started as a way to understand how big apps like **Spotify** and
**TikTok** predict what you'll want to hear next. The original goal was to
simulate and explain how a basic recommendation system works — a modular Python
architecture that takes song data and a listener's **taste profile** and turns
them into personalized, ranked suggestions. Its core capability was
content-based scoring: describe each song by its features (genre, mood, energy,
tempo, and so on), measure how *close* each song sits to the listener's taste,
and return the top 5 with a short reason for each pick.

---

## What It Does & Why It Matters

VibeMatch takes information about a set of songs, puts them on a common scale,
and gives each one a score against what a listener tends to enjoy. It then
ranks the catalog and suggests the songs most likely to fit that listener — and
it tells you *why* each one was picked, instead of just handing you a black-box
list.

It matters because most people want to listen to music they'll actually enjoy,
and often they don't know exactly what they're in the mood for. A good
recommender helps someone discover songs they've never heard but are likely to
love, based on the patterns in what they already listen to. This project is a
smaller, transparent version of that same idea — built so you can see the
machinery, not just the result.

---

## Architecture Overview

The full diagram is a Mermaid source file at
[`diagrams/achitcture.mmd`](diagrams/achitcture.mmd). In
words, data flows through four stages:

1. **Input** — the song catalog (`data/songs.csv`) and a listener's taste
   profile (defined in `src/main.py`).
2. **Processing** — the catalog is loaded, then scored by **two engines that
   run side by side**:
   - a **baseline** engine (`recommender.py`) that matches by exact
     category + numeric closeness, and
   - a **RAG** engine (`rag_recommender.py`) that describes each song and the
     profile in words, embeds them into vectors, and **retrieves** the closest
     matches by cosine similarity.
3. **Output** — each engine returns a ranked top 5 as
   `(song, score, explanation)`, which `main.py` prints.
4. **Checking the AI results** — the output is verified two ways: **automated
   tests** (`tests/test_recommender.py`, run with `pytest`) and **human
   review** (bias, limitations, and experiments documented in
   `model_card.md`). That review feeds back to tune the scoring weights and the
   text descriptors — the loop shown by the dashed arrows in the diagram.

The whole design has one deliberate seam: the retrieval step (`search()`) is
isolated so that, at scale, it can be swapped from brute-force NumPy to an
approximate-nearest-neighbour index (FAISS) or a vector database — without
touching anything else in the pipeline.

---

## Setup Instructions

> Run everything from the folder that contains `src/` and `data/` (the inner
> `applied-ai-system-final` folder). If you see `No module named src`, you're in
> the wrong directory. That's what happened to me earlier lol.

1. (Optional) create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # macOS / Linux
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   > The first run downloads a small (~90 MB) local embedding model for the RAG
   > engine. It's cached afterward, so later runs start fast and need no
   > internet.

3. Run the app (both engines, four sample listeners):
   ```bash
   python -m src.main
   ```

4. **Run the tests:**
   ```bash
   pytest
   ```

If the embedding model isn't installed, the app still runs the baseline engine
and prints a one-line install hint for the RAG half instead of crashing.

---

## Sample Interactions

Each input is a **taste profile**; each output is the engine's **ranked top
picks**. These are real results from `python -m src.main`.

### Example 1 — Chill lofi listener (both engines agree, then re-rank)

**Input:** `genre: lofi, mood: chill, energy: 0.35, tempo: 75, acousticness: 0.85`

| # | Baseline (exact + closeness) | RAG (semantic) |
|---|------------------------------|----------------|
| 1 | Library Rain — Paper Lanterns (8.43) | Midnight Coding — LoRoom (0.70) |
| 2 | Midnight Coding — LoRoom (8.15) | Library Rain — Paper Lanterns (0.62) |
| 3 | Focus Flow — LoRoom (6.77) | Focus Flow — LoRoom (0.59) |

Both engines lock onto the same three lofi tracks — a good sign that the new
semantic engine agrees with the transparent baseline on the easy cases.

### Example 2 — Drill listener (semantic surfacing across genres)

**Input:** `genre: drill, mood: moody, energy: 0.87, tempo: 142, valence: 0.28`

**RAG output:**
```
1. Cold Corners  — Vex Mob    0.64   same genre (drill); same mood (moody); fast tempo; melancholy
2. No Cap Winter — Dris K      0.55   same genre (drill); high energy; melancholy and downbeat
3. Night Drive Loop — Neon Echo 0.53  same mood (moody); high energy — a SYNTHWAVE track, not drill
4. Trench Code  — Young Rell   0.52   same genre (drill); fast tempo
5. Midnight Coding — LoRoom    0.51   close overall vibe
```
The interesting one is #3: **Night Drive Loop is synthwave, not drill**, but it
surfaces on shared *mood and energy* — the kind of cross-genre discovery the
exact-match baseline tends to bury.

### Example 3 — Upbeat pop listener (explanations you can read)

**Input:** `genre: pop, mood: happy, energy: 0.80, valence: 0.80, danceability: 0.80`

**RAG top pick:**
```
Sunrise City — Neon Echo   0.50
  semantic match 0.50 - same genre (pop); same mood (happy); high energy;
  upbeat and positive; very danceable; produced and electronic
```
Every recommendation comes with a human-readable reason, so the "why" is never
a mystery.

---

## Design Decisions

I wanted something I could actually build well at this stage of the project,
while still designing for where it might go — potentially millions of songs
someday, not 24.

- **RAG over fine-tuning.** My first instinct was to fine-tune a model, but
  fine-tuning needs a large amount of labeled training data (thousands of
  real "this listener liked these songs" examples), and I simply don't have
  that. RAG doesn't need it — it works by *retrieving* relevant items from the
  data I already have, and it keeps the whole system transparent, which is the
  point of this project. A fine-tuned model would have been a black box; RAG
  let me keep explaining every pick.
-Kept the baseline engine alongside RAG. Instead of replacing the original
  scorer, the RAG engine runs *next to* it. That makes the upgrade honest; you
  can compare the two side by side (see Sample Interactions) rather than take my
  word that the new approach helps.
- Local embeddings, no API key. I used a small local embedding model, so the
  app runs offline and there are no keys or logins to manage. A hosted embedding
  service could slot in later if the catalog grows.
- Built for scale from the start. Embeddings are computed once and cached to
  disk, and the search step is isolated behind a single `search()` function so
  it can later become a real vector database without rewriting the rest.

I go deeper on the trade-offs, the known bias, and the limitations in
[`model_card.md`](model_card.md).

---

## Testing Summary

**What worked.** The automated tests (`pytest`) confirm the recommender returns
the right number of results, ranks the best-fit song first, and always produces
a non-empty explanation. Running four very different listeners (pop, lofi,
hip-hop, drill) through the *same* code produced four genuinely different, sane
top-5 lists — and once I added the RAG engine, both engines independently agreed
on the obvious matches (the lofi example above), which gave me confidence the
new engine wasn't just returning noise.

**What didn't (and what I learned).** Earlier testing showed the system would
quietly accept broken input — made-up genres, out-of-range numbers — and still
return a confident "top 5" with no warning. That taught me the most important
lesson of the project: **"it gave an answer" is not the same as "it gave a good
answer."** With such a small catalog, I also learned that the two engines often
agree, so the semantic engine's real advantage only shows up on the harder,
cross-genre cases rather than everywhere.

---

## Reflection

The biggest thing I learned is that a recommender isn't magic; underneath, it's
just matching. It takes what you say you like, measures how close each song
is, and hands back the closest ones. Once that clicked, apps like Spotify felt a
lot less mysterious.

Adding RAG taught me a second lesson: choosing a technique is mostly about
matching the tool to your real constraints, not picking the fanciest one. I
started out wanting to fine-tune, but working through what each approach
actually needs; data, transparency, cost, led me to RAG instead, and the
project is better for it. I also learned to design with the future in mind:
isolating the search step so it can scale from 24 songs to millions without a
rewrite was a small decision that will matter a lot if this ever grows.

> My responsible-AI reflection — how I collaborated with AI, a helpful and a
> flawed AI suggestion, and the system's limitations — is in
> [`model_card.md`](model_card.md).

---

## Project Structure

```
applied-ai-system-final/
├── data/
│   ├── songs.csv               # the song catalog (input)
│   └── song_embeddings.npz     # cached RAG embeddings (auto-generated)
├── src/
│   ├── main.py                 # entry point — runs both engines
│   ├── recommender.py          # baseline engine: exact match + closeness
│   └── rag_recommender.py      # RAG engine: embeddings + semantic search
├── tests/
│   └── test_recommender.py     # pytest tests
├── model_card.md               # responsible-AI reflection, bias, limitations
├── requirements.txt
└── README.md
```
