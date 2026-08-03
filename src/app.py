"""
Streamlit web UI for VibeMatch.

A thin front-end over the two existing engines — it does NOT reimplement any
recommendation logic. It loads the catalog, lets you build a taste profile with
sliders, and calls recommender.py / rag_recommender.py to show live picks.

Run it from the project root (the folder containing src/ and data/):

    streamlit run src/app.py
"""

import os
import sys

# Make the sibling modules importable no matter how Streamlit launches the file.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
for _p in (_HERE, _ROOT):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import streamlit as st

from recommender import load_songs, recommend_songs

# RAG is optional — if sentence-transformers isn't installed we still run the
# baseline and just disable the semantic engine in the UI.
try:
    from rag_recommender import recommend_songs_rag
    _RAG_AVAILABLE = True
except ImportError:
    _RAG_AVAILABLE = False

_CSV = os.path.join(_ROOT, "data", "songs.csv")


@st.cache_data
def get_catalog():
    """Load songs once and cache them across reruns."""
    return load_songs(_CSV)


# Preset taste profiles (same four the CLI demo uses) for one-click filling.
PRESETS = {
    "Upbeat pop": dict(genre="pop", mood="happy", energy=0.80, tempo_bpm=120,
                       valence=0.80, danceability=0.80, acousticness=0.20),
    "Chill lofi": dict(genre="lofi", mood="chill", energy=0.35, tempo_bpm=75,
                       valence=0.60, danceability=0.55, acousticness=0.85),
    "Hip-hop": dict(genre="hip-hop", mood="confident", energy=0.78, tempo_bpm=95,
                    valence=0.55, danceability=0.86, acousticness=0.12),
    "Drill": dict(genre="drill", mood="moody", energy=0.87, tempo_bpm=142,
                  valence=0.28, danceability=0.80, acousticness=0.06),
}


def render_results(title, results):
    st.subheader(title)
    for rank, (song, score, explanation) in enumerate(results, start=1):
        with st.container(border=True):
            st.markdown(f"**{rank}. {song['title']} — {song['artist']}**  \n"
                        f"`{song['genre']} · {song['mood']}`")
            st.caption(f"Score: {score:.2f}")
            for reason in explanation.split("; "):
                st.markdown(f"- {reason}")


def main():
    st.set_page_config(page_title="VibeMatch", page_icon="🎵", layout="wide")
    st.title("🎵 VibeMatch — Music Recommender")
    st.write("Describe your taste on the left, and see the top picks from each engine.")

    songs = get_catalog()
    genres = sorted({s["genre"] for s in songs})
    moods = sorted({s["mood"] for s in songs})

    # ---- Sidebar: build the taste profile ----
    with st.sidebar:
        st.header("Your taste")

        preset_name = st.selectbox("Start from a preset", list(PRESETS.keys()))
        p = PRESETS[preset_name]

        genre = st.selectbox("Favorite genre", genres, index=genres.index(p["genre"]))
        mood = st.selectbox("Favorite mood", moods, index=moods.index(p["mood"]))
        energy = st.slider("Energy", 0.0, 1.0, p["energy"])
        valence = st.slider("Positivity (happy vs. sad)", 0.0, 1.0, p["valence"])
        danceability = st.slider("Danceability", 0.0, 1.0, p["danceability"])
        acousticness = st.slider("Acousticness", 0.0, 1.0, p["acousticness"])
        tempo_bpm = st.slider("Tempo (bpm)", 60, 170, p["tempo_bpm"])

        engine_choices = ["Baseline"] + (["RAG (semantic)"] if _RAG_AVAILABLE else [])
        engine = st.radio("Engine", ["Both"] + engine_choices if _RAG_AVAILABLE else engine_choices)
        if not _RAG_AVAILABLE:
            st.info("RAG engine disabled — install it with:\n\n"
                    "`pip install sentence-transformers numpy`")

    prefs = dict(genre=genre, mood=mood, energy=energy, valence=valence,
                 danceability=danceability, acousticness=acousticness, tempo_bpm=tempo_bpm)

    show_base = engine in ("Both", "Baseline")
    show_rag = _RAG_AVAILABLE and engine in ("Both", "RAG (semantic)")

    columns = st.columns(2 if (show_base and show_rag) else 1)

    col_i = 0
    if show_base:
        with columns[col_i]:
            render_results("Baseline — exact match + closeness",
                           recommend_songs(prefs, songs, k=5))
        col_i += 1

    if show_rag:
        with columns[col_i]:
            with st.spinner("Embedding & searching… (first run downloads the model)"):
                rag_results = recommend_songs_rag(prefs, songs, k=5)
            render_results("RAG — semantic similarity", rag_results)


if __name__ == "__main__":
    main()
