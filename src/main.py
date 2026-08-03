"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs


# Taste profiles: target values the recommender compares each song against.
# Categorical targets (genre, mood) are matched for equality; numeric targets
# are compared by closeness (each song feature is on a 0-1 scale, except tempo).

# An upbeat, danceable pop listener.
UPBEAT_POP = {
    "genre": "pop",          # preferred genre
    "mood": "happy",         # preferred mood
    "energy": 0.80,          # wants high-energy tracks (0-1)
    "tempo_bpm": 120,        # target tempo in beats per minute
    "valence": 0.80,         # wants positive/uplifting tracks (0-1)
    "danceability": 0.80,    # wants danceable tracks (0-1)
    "acousticness": 0.20,    # prefers produced over acoustic (0-1)
}

# A mellow, acoustic lofi listener (the contrast case).
CHILL_LOFI = {
    "genre": "lofi",
    "mood": "chill",
    "energy": 0.35,
    "tempo_bpm": 75,
    "valence": 0.60,
    "danceability": 0.55,
    "acousticness": 0.85,
}

# A confident, hard-hitting hip-hop listener.
HIP_HOP = {
    "genre": "hip-hop",
    "mood": "confident",
    "energy": 0.78,
    "tempo_bpm": 95,
    "valence": 0.55,
    "danceability": 0.86,
    "acousticness": 0.12,
}

# A dark, high-tempo drill listener.
DRILL = {
    "genre": "drill",
    "mood": "moody",
    "energy": 0.87,
    "tempo_bpm": 142,
    "valence": 0.28,
    "danceability": 0.80,
    "acousticness": 0.06,
}


def print_recommendations(label: str, user_prefs: dict, songs: list, recommender=recommend_songs) -> None:
    width = 60
    print()
    print("=" * width)
    print(f" {label} ".center(width))
    print("=" * width)

    for rank, (song, score, explanation) in enumerate(
        recommender(user_prefs, songs, k=5), start=1
    ):
        print(f"\n{rank}. {song['title']} — {song['artist']}")
        print(f"   Score: {score:.2f}")
        print("   Why:")
        for reason in explanation.split("; "):
            print(f"     • {reason}")
    print()


PROFILES = [
    ("Upbeat pop listener", UPBEAT_POP),
    ("Chill lofi listener", CHILL_LOFI),
    ("Hip-hop listener", HIP_HOP),
    ("Drill listener", DRILL),
]


def main() -> None:
    songs = load_songs("data/songs.csv")

    # Engine 1 — baseline: exact-match + numeric closeness (recommender.py).
    print("\n" + "#" * 60)
    print("#  BASELINE ENGINE — exact match + numeric closeness".ljust(59) + "#")
    print("#" * 60)
    for label, prefs in PROFILES:
        print_recommendations(label, prefs, songs)

    # Engine 2 — RAG: semantic similarity via embeddings (rag_recommender.py).
    # Imported here so a missing sentence-transformers install degrades to a
    # friendly note instead of breaking the baseline above.
    print("\n" + "#" * 60)
    print("#  RAG ENGINE — semantic similarity (embeddings)".ljust(59) + "#")
    print("#" * 60)
    try:
        import sentence_transformers  # noqa: F401  fail fast before any header prints
        from src.rag_recommender import recommend_songs_rag
    except ImportError:
        # sentence-transformers isn't installed — degrade to a note, don't crash.
        print("\n[RAG skipped] Install with:  pip install sentence-transformers numpy\n")
        return

    for label, prefs in PROFILES:
        print_recommendations(label, prefs, songs, recommender=recommend_songs_rag)


if __name__ == "__main__":
    main()
