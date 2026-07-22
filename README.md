# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

My version, **VibeMatch 1.0**, takes a listener's taste (a favorite genre and mood,
plus how energetic, happy, danceable, and acoustic they want the music) and returns its
top 5 song picks from a small catalog, with a short plain-English reason for each one.
I added hip-hop and drill songs and listener profiles, and I spent time testing where
the system gets things right and where it quietly gets them wrong.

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

In plain terms:

- **What each song stores:** genre, mood, energy, tempo, how happy/sad it feels
  (valence), how danceable it is, and how acoustic it sounds.
- **What the taste profile stores:** the same set of features — a favorite genre and
  mood, plus target values for energy, tempo, happy/sad, danceability, and acousticness.
- **How a song gets scored:** genre and mood are all-or-nothing matches worth fixed
  bonuses; the number features earn points for how *close* the song is to the target
  (closer = more points). All the points add up into one score.
- **How songs get chosen:** every song is scored, the list is sorted high-to-low, and
  the top 5 are returned with a short reason for each.

For a fuller, friend-who-doesn't-code explanation, see section 3 of the
[Model Card](model_card.md).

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

Running `python -m src.main` scores every song against four contrasting taste
profiles, showing the same recommender separating very different listeners:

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


============================================================
                      Hip-hop listener
============================================================

1. Concrete Prophets — Blk Static
   Score: 8.40
   Why:
     • matches favorite genre (hip-hop)
     • matches favorite mood (confident)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

2. Late Night Bars — MC Vantage
   Score: 8.36
   Why:
     • matches favorite genre (hip-hop)
     • matches favorite mood (confident)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

3. Block Anthem — Kilo Grace
   Score: 6.69
   Why:
     • matches favorite genre (hip-hop)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

4. Rearview Regrets — Solo Vega
   Score: 6.42
   Why:
     • matches favorite genre (hip-hop)
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

5. Night Drive Loop — Neon Echo
   Score: 4.54
   Why:
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target


============================================================
                       Drill listener
============================================================

1. Cold Corners — Vex Mob
   Score: 8.44
   Why:
     • matches favorite genre (drill)
     • matches favorite mood (moody)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

2. Trench Code — Young Rell
   Score: 6.92
   Why:
     • matches favorite genre (drill)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

3. No Cap Winter — Dris K
   Score: 6.86
   Why:
     • matches favorite genre (drill)
     • energy is very close to target
     • valence is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target

4. Night Drive Loop — Neon Echo
   Score: 5.65
   Why:
     • matches favorite mood (moody)
     • energy is very close to target
     • danceability is very close to target

5. Storm Runner — Voltline
   Score: 4.49
   Why:
     • energy is very close to target
     • danceability is very close to target
     • acousticness is very close to target
     • tempo is very close to target
```

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or demo video link here -->

---

## Experiments You Tried

- **Four different listeners.** I ran pop, lofi, hip-hop, and drill profiles through
  the exact same code (only the taste profile changed) and got four genuinely
  different lists — see the Sample Recommendation Output above.
- **Turned off the mood match.** I temporarily commented out the mood scoring to see
  how much it mattered. The top picks barely moved for pop and hip-hop, but the lofi
  and drill lists reshuffled in the mid-pack. Takeaway: mood is a low-power
  tie-breaker, and removing it made results *different*, not more accurate.
- **Fed it broken input.** I tried made-up genres ("banana"), impossible energy values
  (5.0 and -3.0), a mood that isn't in the catalog ("sad"), and even empty preferences.
  It never crashed — but it also never warned me. It quietly scored the bad parts as
  zero and still returned a confident "top 5," which is a real weakness (more in the
  Model Card).

---

## Limitations and Risks

- **Tiny catalog.** Only 24 songs, so most genres have just one or two entries — not
  enough to really represent them.
- **Genre lock-in.** Because genre is worth the most points, the top picks stay stuck
  in the genre you already chose (a small "filter bubble").
- **Exact words only.** It treats "sad" and "melancholy" as unrelated, so it ignores
  preferences that don't match its exact vocabulary.
- **Silent failures.** Unknown genres or out-of-range numbers don't cause a warning —
  it just returns a confident answer anyway.
- **No lyrics, language, or history.** It only knows the handful of features in the
  data, so big parts of real musical taste are invisible to it.

I go deeper on all of these in the [Model Card](model_card.md).

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

The biggest thing I learned is that a recommender isn't magic — it's just matching. It
takes what you say you like, measures how close each song is, and hands back the
closest ones. Once I understood that, apps like Spotify felt a lot less mysterious: the
songs I see aren't the "best" songs, they're just the ones some scoring rule decided
were closest to me.

I also saw how easily bias sneaks in. Just by making genre worth the most points, I
basically trapped each listener in the music they already like, which is the same
"filter bubble" real apps get criticized for. And testing broken inputs showed me the
app would quietly ignore things it didn't understand while still acting confident —
which taught me that "it gave an answer" is not the same as "it gave a good answer."
That's the part I'll pay attention to whenever I build something like this again.



