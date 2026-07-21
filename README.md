# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

My understanding is that real-world recommenders like Spotify and YouTube mix both of the approaches I looked into: collaborative filtering (learning from what other people play) and content-based filtering (looking at the song itself). On top of that, I think they take a lot of extra things into account that my version can't — the artist, the location of the individual listener *and* the location of the artist, and millions and millions of plays of history, plus a bunch of other technical signals. My version doesn't have any of that: no huge play history, no location data, none of those extra technical pieces. So what I'm prioritizing instead is a simple **content-based** approach — I describe each song using only the features I actually have (like genre, mood, energy, and tempo) and recommend songs by how *close* they are to the user's taste, not by which values are highest. It's a smaller, more transparent version of the same core idea.

### The Algorithm Recipe

Every song is scored against the user's taste profile, and the scoring uses two different rules depending on the kind of feature:

- **Categorical features (genre, mood)** score by *exact match* — the song either matches the user's favorite or it doesn't. A match earns a fixed bonus; no match earns nothing.
- **Numeric features (energy, valence, danceability, acousticness)** score by *closeness*. For each one the gap between the target and the song is measured, and the similarity is `1 - gap`, so a smaller gap earns more points.
- **Tempo** is numeric too, but it isn't on a 0–1 scale (it's in beats per minute), so its gap is divided by a span of ~110 bpm first. This puts it on the same 0–1 footing as everything else so it can't dominate the total just because its raw numbers are bigger.
- **The total score is the weighted sum of all the parts**, and each part carries a weight (a "knob") that decides how loud that feature is in the final number:

  | Feature | Weight | How it scores |
  |---|---|---|
  | Genre | **2.0** | exact match (all-or-nothing) |
  | Mood | **1.5** | exact match (all-or-nothing) |
  | Each numeric feature | **1.0** | closeness (`1 - gap`) |

The whole thing in one sentence: **reward closeness, weight the parts, add them up, then sort high-to-low and take the top 5.**

### A Known Bias (By Design)

I deliberately gave **genre the highest weight (2.0)**, higher than any other single feature. That's a design choice, not an accident — it means a song in the user's favorite genre gets a head start that a wrong-genre song has to work hard to overcome. The effect is that recommendations lean strongly toward the listener's favorite genre, which can make the results feel a little narrow: a great song in a *different* genre may get buried even if it's an excellent match on energy, mood, and tempo. In other words, my recommender is biased toward keeping people inside the genre they already like, rather than helping them discover across genres. That's a small-scale version of the same "filter bubble" effect real recommenders are often criticized for.

Explain your design in plain language.

Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo
- What information does your `UserProfile` store
- How does your `Recommender` compute a score for each song
- How do you choose which songs to recommend

You can include a simple diagram or bullet list if helpful.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Sample Recommendation Output

Running `python -m src.main` scores every song against two contrasting taste
profiles, showing the same recommender separating two very different listeners:

```
============================================================
                    Upbeat pop listener
============================================================

1. Sunrise City — Neon Echo
   Score: 8.39
   Why:
     • matches favorite genre (pop)
     • matches favorite mood (happy)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

2. Gym Hero — Max Pulse
   Score: 6.50
   Why:
     • matches favorite genre (pop)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

3. Rooftop Lights — Indigo Parade
   Score: 6.24
   Why:
     • matches favorite mood (happy)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

4. Concrete Prophets — Blk Static
   Score: 4.46
   Why:
     • energy is very close to target
     • danceability is very close to target
     • acousticness is very close to target

5. Night Drive Loop — Neon Echo
   Score: 4.46
   Why:
     • energy is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target


============================================================
                    Chill lofi listener
============================================================

1. Library Rain — Paper Lanterns
   Score: 8.43
   Why:
     • matches favorite genre (lofi)
     • matches favorite mood (chill)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

2. Midnight Coding — LoRoom
   Score: 8.15
   Why:
     • matches favorite genre (lofi)
     • matches favorite mood (chill)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

3. Focus Flow — LoRoom
   Score: 6.77
   Why:
     • matches favorite genre (lofi)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

4. Spacewalk Thoughts — Orbit Bloom
   Score: 6.03
   Why:
     • matches favorite mood (chill)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

5. Coffee Shop Stories — Slow Stereo
   Score: 4.68
   Why:
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target
```

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or demo video link here -->

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



