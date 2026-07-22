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


def print_recommendations(label: str, user_prefs: dict, songs: list) -> None:
    width = 60
    print()
    print("=" * width)
    print(f" {label} ".center(width))
    print("=" * width)

    for rank, (song, score, explanation) in enumerate(
        recommend_songs(user_prefs, songs, k=5), start=1
    ):
        print(f"\n{rank}. {song['title']} — {song['artist']}")
        print(f"   Score: {score:.2f}")
        print("   Why:")
        for reason in explanation.split("; "):
            print(f"     • {reason}")
    print()


def main() -> None:
    songs = load_songs("data/songs.csv")

    # The same recommender, very different tastes, to show it separating them.
    print_recommendations("Upbeat pop listener", UPBEAT_POP, songs)
    print_recommendations("Chill lofi listener", CHILL_LOFI, songs)
    print_recommendations("Hip-hop listener", HIP_HOP, songs)
    print_recommendations("Drill listener", DRILL, songs)


if __name__ == "__main__":
    main()
