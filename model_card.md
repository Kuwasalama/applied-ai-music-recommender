# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

**VibeMatch 1.0**


---

## 2. Intended Use  

VibeMatch is a small app that takes what a listener says they like and hands back a
short list of songs that fit. You describe your taste — a favorite genre, a mood, and
how energetic, happy, danceable, or acoustic you want the music — and it gives you its
top 5 picks, plus a short "why" for each one.

- **What it gives you:** a ranked list of 5 songs, each with a plain-English reason it
  was picked (like "matches your favorite genre" or "energy is close to what you
  wanted").
- **What it assumes about you:** that you can put your taste into a few simple numbers
  and words, and that the words you use (like your genre or mood) match the words the
  app already knows.
- **Who it's for:** this is a classroom project, not a real product. It's built to
  learn *how* a recommender turns data into picks, not to actually run someone's music
  app. There are no real users and no real listening history behind it.

---

## 3. How the Model Works  

Think of it like a matching game. Every song in the list is described by a few
features: its genre, its mood, how much energy it has, its tempo (how fast it is),
how happy or sad it feels, how easy it is to dance to, and how acoustic (unplugged) it
sounds. The listener describes themselves using those same features.

Then, for every single song, the app asks: *how close is this song to what the listener
asked for?* It gives out points for closeness:

- For **genre and mood**, it's all-or-nothing — the song either matches your favorite
  or it doesn't. A match earns points; a miss earns zero.
- For the **number features** (energy, tempo, happy/sad, danceable, acoustic), it's
  about how close the song is. The closer the song is to your target, the more points
  it gets. Being a little off loses a few points; being way off loses a lot.
- Some features count for more than others. Matching your **genre** is worth the most,
  **mood** is next, and each number feature is worth a little less.

The app adds up all those points into one score for each song, sorts every song from
highest to lowest, and hands you the top 5.

**What I changed from the starter:** I added new songs to the list so hip-hop and drill
are actually represented (the starter barely had them), and I added hip-hop and drill
listener profiles so the demo shows off more than just pop and lofi. I also spent time
testing the app with weird and conflicting inputs to see where it breaks (more on that
in the Evaluation and Limitations sections).

The biggest change is that I added a second, smarter engine that runs alongside the
original one: a **RAG (retrieval-augmented) recommender**. The original matches only on
exact words and closeness in the numbers. The RAG engine instead turns each song *and*
each taste profile into a short sentence, converts those sentences into **embeddings**
(lists of numbers that capture *meaning*, not just spelling), and finds the closest
matches by meaning. That's what lets it connect words like "sad" and "melancholy"
instead of treating them as unrelated — one of the weaknesses I noticed in the original.
Both engines run side by side so I can compare their picks directly.

I also built it with **scalability** in mind, since a real version wouldn't stop at 24
songs. The song embeddings are calculated once and saved to a file, so the app doesn't
redo that work every time it runs, and the "find the closest songs" step is kept in its
own separate piece. That means if the catalog ever grew to millions of songs, I could
swap in a proper high-speed search tool (a vector database) without rewriting the rest
of the app.

---

## 4. Data  

The app uses a small list of **24 songs**. Each song has 7 features: genre, mood,
energy, tempo, how happy/sad it feels, how danceable it is, and how acoustic it is.

- **Genres included:** pop, indie pop, lofi, hip-hop, drill, rock, metal, edm,
  synthwave, jazz, classical, reggae, country, r&b, folk, and ambient.
- **Moods included:** happy, chill, intense, relaxed, moody, focused, confident,
  melancholy, energetic, angry, nostalgic, romantic, and hopeful.
- **What I added:** I added 6 songs myself — 3 hip-hop and 3 drill — because those
  genres were barely in the starter list and they're the music I actually listen to.
  I made up realistic-sounding feature values for them.
- **What's missing:** a ton. 24 songs is tiny, so most genres only have one or two
  songs, which isn't enough to really represent them. There's also no info about
  lyrics, language, the year a song came out, the artist's background, or anything
  about who actually listens to it. So big parts of what makes people love a song just
  aren't in the data at all.

---

## 5. Strengths  

- **It clearly separates different listeners.** When I ran four very different tastes
  (pop, lofi, hip-hop, drill) through the same app, it gave four genuinely different
  lists. The chill listener got calm music and the drill listener got fast, dark
  music — it didn't mix them up.
- **It even tells apart genres that are close.** Hip-hop and drill are cousins (both
  have strong beats and sound produced), but the app still kept them separate by
  noticing drill is faster and darker. That surprised me in a good way.
- **The picks match my gut.** For every listener, the top songs were ones I'd
  actually expect that person to like. Nothing felt random or out of place at the top.
- **It explains itself.** Every recommendation comes with a short reason, so you're
  not just trusting a mystery number — you can see *why* a song made the list.
- **The semantic engine understands *meaning*, not just exact words.** The newer RAG
  engine connects words that mean similar things, so a taste like "sad" can match a
  "melancholy" song — something the original engine would have missed completely. It can
  also surface a song from a *different* genre when the overall vibe fits (for example,
  a moody synthwave track showing up for a drill listener) instead of staying locked to
  one genre.
- **It doesn't crash.** Even when I fed it weird stuff (made-up genres, impossible
  energy values, or nothing at all), it never broke. It still ran and gave an answer.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

**Bias I noticed — genre lock-in ("filter bubble").** The scoring gives genre the
heaviest weight (2.0), more than any other single feature. That means a song in the
user's favorite genre gets a big head start, and a song in a *different* genre has to
be a near-perfect match on everything else just to compete. In practice the top
results almost always stay inside the one genre the user already chose. When I tested
the drill and hip-hop listeners, the entire top 3 was locked to that exact genre even
though there were sonically similar tracks in neighboring genres (for example a moody
synthwave track) that a listener might have enjoyed. So the system keeps people inside
what they already like instead of helping them discover across genres.

This is made worse by the catalog being small and uneven: some genres have several
songs (hip-hop and lofi have three or four each) while others have only one. A genre
with more entries can fill more of the top 5 slots, so which genres are
*over-represented in the data* quietly shapes the recommendations.

This is a small-scale version of a real bias in commercial recommenders. On a platform
like Spotify the same effect shows up as a **popularity bias** — songs that already get
a lot of plays (often pop) get recommended more, which pushes them even higher. My
system has no play-count data so it can't do that directly, but the mechanism is the
same idea: the scoring rule amplifies whatever is already favored (here, the chosen
genre) rather than balancing it against variety.

The newer RAG engine softens this a little. Because it matches on overall *meaning*
instead of a heavy genre bonus, it will sometimes pull in a fitting song from a
neighboring genre (like the moody synthwave track that showed up for the drill
listener). But it still only rewards *similarity* and doesn't deliberately push for
variety, so the pull toward the music you already like is reduced, not gone.

**Other biases and limitations I think the system has:**

- **Exact-match / vocabulary bias.** Genre and mood only count if the user's word
  matches the dataset's label *exactly*. A user who asks for a "sad" or "relaxed"
  song gets nothing from the mood feature even though the catalog has "melancholy"
  and "chill" tracks that mean almost the same thing. This quietly favors users who
  happen to describe music using the same vocabulary the dataset was labeled with, and
  penalizes everyone else — without ever telling them their preference was ignored.
  *(The RAG engine mostly fixes this: because it compares meaning, "sad" and
  "melancholy" land close together. This limitation now applies mainly to the original
  baseline engine.)*

- **Silent failure on unknown or out-of-range input.** If a user gives a genre that
  isn't in the catalog, or an energy value outside 0–1, the system doesn't warn them
  — it just scores that part as zero and still returns a confident "top 5." The
  recommendations look just as authoritative whether the input made sense or not.

- **Hand-tuned weights are arbitrary.** The weights (genre 2.0, mood 1.5, each
  numeric 1.0) were chosen by me, not learned from anyone's real listening. Because
  there are five numeric features, they can add up to more than the genre weight, so
  sometimes a wrong-genre song that happens to match all the numbers closely beats a
  right-genre song. Which feature "wins" a close call is really just an artifact of
  the numbers I picked.

- **The labels themselves are subjective.** Someone decided that a given song is
  "intense" or "confident" or belongs to "drill" versus "hip-hop." Those judgments
  carry cultural assumptions, and the model treats them as hard facts. Any bias in how
  the songs were labeled gets baked straight into the recommendations.

- **No sense of novelty or discovery.** The system only rewards *similarity* to what
  the user already said they like. It has no way to occasionally surface something new
  or surprising, so it reinforces existing taste rather than broadening it. The RAG
  engine helps a bit by matching on vibe across genres, but it's still similarity-based
  at heart — neither engine goes out of its way to surprise you.

**New limitations that came with the RAG engine:**

- **The embedding model is general-purpose, not music-trained.** It understands
  language in general, so it's inferring musical meaning from the sentences I write
  about each song rather than truly knowing music. A model trained on real music data
  would judge similarity better.
- **Its scores are harder to read than the original's.** The baseline gives a clear
  point breakdown (genre match + energy closeness + …). The RAG engine gives one
  similarity number, which is less transparent about exactly *why* two songs are close.
- **With only 24 songs, the two engines usually agree.** The semantic engine's real
  advantage — finding non-obvious, cross-genre matches — mostly shows up on harder
  cases, so on this tiny catalog its edge over the simple baseline is small.

---

## 7. Evaluation  

How you checked whether the recommender behaved as expected. 

**Who I tested.** I ran four different listeners through the same recommender:

- **Pop listener** — likes happy, upbeat, easy-to-dance-to songs.
- **Lofi listener** — likes slow, calm, quiet songs, good for studying or relaxing.
- **Hip-hop listener** — likes confident songs with a strong beat you can move to.
- **Drill listener** — likes fast, dark, hard-hitting songs.

**What surprised me.** Two things. First, I didn't change the code at all between the
four listeners — I only changed what the listener said they liked — and the system
still gave four totally different song lists. That showed me the "brain" of the app is
really just matching songs to what you asked for. Second, the top song for every
listener scored about the same (around 8.4), even though the songs were super
different. That made me realize the score doesn't mean "this is the best song ever" —
it means "this is the closest song to *you*." A high score for the pop fan and a high
score for the drill fan are pointing at completely different music.

**Comparing every pair of listeners** (what changed and why it makes sense):

- **Pop vs Lofi:** The pop list came back fast and happy (lots of energy, bright and
  cheerful songs). The lofi list came back slow, quiet, and calm, with more acoustic
  (unplugged-sounding) songs. This makes sense because one person wants to dance and
  the other wants to chill — total opposites, and the app noticed.

- **Pop vs Hip-hop:** These two were closer. Both got songs that are easy to dance to
  and sound produced (not acoustic). The difference is the pop songs felt happier and
  a little faster, while the hip-hop songs felt more confident and cool but not as
  bright and cheery. So they share a vibe but the mood is different, which is right.

- **Pop vs Drill:** Both got high-energy songs, but the *feeling* was opposite. Pop
  songs are happy and sunny; drill songs are dark and moody. And the drill songs were
  the fastest of everyone. So even though both people like energetic music, one wants
  happy energy and the other wants dark energy — and the app kept them apart.

- **Lofi vs Hip-hop:** Almost total opposites. Lofi got slow, soft, acoustic songs,
  and hip-hop got faster, punchier songs with a strong beat. Makes sense — one is for
  relaxing and the other is for hyping you up.

- **Lofi vs Drill:** This was the biggest difference of all. Lofi is the slowest,
  softest, calmest music, and drill is the fastest, hardest, darkest. If you put their
  two lists side by side, they don't share a single song. That's exactly what you'd
  expect from the two most different listeners.

- **Hip-hop vs Drill:** These are like cousins — both got songs with a strong beat
  that sound produced, not acoustic. The cool part is the app still told them apart:
  the drill songs were noticeably faster and much darker (sadder, angrier mood), while
  the hip-hop songs were a bit slower and more confident than dark. So even for two
  styles that are close, the app picked up on the small differences.

All of this shows the app actually understands what each listener asked for, instead of
just giving everyone the same popular songs.

---

## 8. Future Work  

If I kept working on this, here's what I'd try next:

- **Warn the user instead of failing quietly.** Right now if you type a genre or mood
  the app doesn't know, it just ignores it and still gives you an answer. I'd make it
  say "hey, I don't know that mood" so you know your request didn't fully count.
- **Train the semantics on real music.** My RAG engine already connects similar words
  like "sad" and "melancholy," but it leans on a general-purpose language model. I'd try
  an embedding model trained on real music data — or let a user type a full sentence
  like "something chill for studying" — so it understands *musical* meaning, not just
  language in general.
- **Mix in a little variety.** Since the app locks you into your favorite genre, I'd
  add an option to slip one or two songs from a different-but-similar genre into the
  list, so you can discover new stuff instead of hearing the same lane every time.
- **Add more songs and more features.** A bigger, more balanced song list would make
  every genre fair. And features like the release year or the language could help it
  understand taste better.
- **Better explanations.** Instead of just "energy is close to target," I'd have it
  say something friendlier like "this one's got the same hype level you asked for."

---

## 9. Personal Reflection  

The biggest thing I learned is that a recommender isn't magic — it's really just
matching. It takes what you say you like, checks how close each song is, and picks the
closest ones. Once I saw that, music apps felt way less mysterious.

The most interesting part was testing it with weird inputs and watching *how* it broke.
It never crashed, but it would quietly ignore stuff it didn't understand and still act
super confident, which taught me that "it gave an answer" doesn't mean "it gave a good
answer." I also noticed how easy it is to accidentally build bias in — just by making
genre worth the most points, I basically trapped people in the music they already like.
That changed how I think about my own apps like Spotify: the picks I see aren't the
"best" songs, they're just the songs some scoring rule decided were closest to me, and
whoever wrote that rule made choices that shape what I hear every day.

**How AI tools helped, and how I checked them.** I used an AI assistant to help me add
new songs, write and run little tests, and put my ideas into clear writing. It sped
things up a lot, but I didn't just trust whatever it said. I ran the app myself to make
sure the recommendations actually made sense, and I caught things that were off — for
example, it first described drill as slower than hip-hop, but when I looked at my own
data drill was actually the faster one, so I had it fix that. Another time it started
to talk about a "bass" feature that my songs don't even have, and I told it to take
that out. So the AI was like a helper that does a lot of the work fast, but I still had
to be the one checking that everything was true and matched my project.

**What I'd do to extend this project.** Right now you have to describe your taste with
numbers and exact words, which is kind of clunky. If I took this further, I'd want to
add something like natural language processing (NLP), so a user could just type a
normal sentence — like "I want something chill for studying" — and the app would figure
out the right settings on its own. I'd also want it to learn from lots of users instead
of just one person's settings, kind of like how Spotify notices that people who like
one song tend to like another and uses that to make better guesses. That would make it
feel a lot more like a real music app instead of a school project.
