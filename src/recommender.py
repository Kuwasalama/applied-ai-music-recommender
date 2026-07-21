import csv
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

# ---------------------------------------------------------------------------
# Algorithm Recipe (shared by both the OOP and functional implementations)
#
#   - Content-based: score each song by how CLOSE it sits to the taste profile,
#     never by which raw values are highest.
#   - Categorical features (genre, mood) score by exact match.
#   - Numeric features score by closeness: similarity = 1 - |target - value|,
#     so a smaller gap earns a higher score.
#   - tempo_bpm is normalized by TEMPO_SPAN so it shares the 0-1 scale of the
#     other numeric features and cannot dominate the total.
#   - The total score is the weighted sum of every part.
# ---------------------------------------------------------------------------

# Weights (the tunable "knobs" of the recipe).
GENRE_WEIGHT = 2.0
MOOD_WEIGHT = 1.5
NUMERIC_WEIGHT = 1.0

# Numeric features that live on a 0-1 scale.
UNIT_FEATURES = ("energy", "valence", "danceability", "acousticness")

# tempo_bpm is not on a 0-1 scale, so we normalize its gap by this span
# (roughly the range of tempos in the catalog, ~60-170 bpm).
TEMPO_SPAN = 110.0


def _similarity(gap: float) -> float:
    """Turn an absolute gap (already on a 0-1 scale) into a 0-1 similarity."""
    return max(0.0, 1.0 - gap)


def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file into a list of dicts, converting numeric
    columns to numbers so they can be scored.
    Required by src/main.py
    """
    numeric_fields = {
        "energy", "tempo_bpm", "valence", "danceability", "acousticness",
    }
    songs: List[Dict] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            song = dict(row)
            song["id"] = int(song["id"])
            for field in numeric_fields:
                song[field] = float(song[field])
            songs.append(song)
    return songs


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song against a taste profile using the Algorithm Recipe.
    Only features present in user_prefs contribute, so partial profiles work.
    Returns (score, reasons).
    """
    score = 0.0
    reasons: List[str] = []

    # --- Categorical features: exact-match bonuses ---
    if "genre" in user_prefs and song.get("genre") == user_prefs["genre"]:
        score += GENRE_WEIGHT
        reasons.append(f"matches favorite genre ({song['genre']})")

    if "mood" in user_prefs and song.get("mood") == user_prefs["mood"]:
        score += MOOD_WEIGHT
        reasons.append(f"matches favorite mood ({song['mood']})")

    # --- Numeric features: closeness ---
    for feature in UNIT_FEATURES:
        if feature in user_prefs and feature in song:
            gap = abs(user_prefs[feature] - song[feature])
            sim = _similarity(gap)
            score += NUMERIC_WEIGHT * sim
            if sim >= 0.85:
                reasons.append(f"{feature} is very close to target")

    if "tempo_bpm" in user_prefs and "tempo_bpm" in song:
        gap = abs(user_prefs["tempo_bpm"] - song["tempo_bpm"]) / TEMPO_SPAN
        sim = _similarity(gap)
        score += NUMERIC_WEIGHT * sim
        if sim >= 0.85:
            reasons.append("tempo is very close to target")

    if not reasons:
        reasons.append("weak overall match to your taste profile")

    return score, reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Scores and ranks every song, returning the top k as
    (song_dict, score, explanation) tuples.
    Required by src/main.py
    """
    scored = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        explanation = "; ".join(reasons)
        scored.append((song, score, explanation))

    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:k]


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        """Store the catalog of songs this recommender ranks against."""
        self.songs = songs

    def _score(self, user: UserProfile, song: Song) -> Tuple[float, List[str]]:
        """Score a Song against a UserProfile using the same recipe."""
        score = 0.0
        reasons: List[str] = []

        if song.genre == user.favorite_genre:
            score += GENRE_WEIGHT
            reasons.append(f"matches favorite genre ({song.genre})")

        if song.mood == user.favorite_mood:
            score += MOOD_WEIGHT
            reasons.append(f"matches favorite mood ({song.mood})")

        energy_sim = _similarity(abs(user.target_energy - song.energy))
        score += NUMERIC_WEIGHT * energy_sim
        if energy_sim >= 0.85:
            reasons.append("energy is very close to target")

        # likes_acoustic is a preference direction, not a target value:
        # if the user likes acoustic, reward high acousticness, else reward low.
        acoustic_sim = song.acousticness if user.likes_acoustic else (1.0 - song.acousticness)
        score += NUMERIC_WEIGHT * acoustic_sim
        if acoustic_sim >= 0.85:
            reasons.append(
                "acoustic sound as preferred" if user.likes_acoustic
                else "produced (non-acoustic) sound as preferred"
            )

        if not reasons:
            reasons.append("weak overall match to your taste profile")

        return score, reasons

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Return the top k songs ranked by score for the given user."""
        ranked = sorted(
            self.songs,
            key=lambda song: self._score(user, song)[0],
            reverse=True,
        )
        return ranked[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Return a human-readable sentence explaining why a song was recommended."""
        _, reasons = self._score(user, song)
        return f"Recommended because it {', '.join(reasons)}."
