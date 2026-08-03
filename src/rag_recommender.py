"""
RAG (semantic) recommender — a second engine that sits *beside* the baseline
scorer in recommender.py, so the two can be compared directly.

Where the baseline in recommender.py matches by exact category + numeric
closeness, this version matches by *meaning*: every song is turned into a short
sentence, embedded into a vector, and compared to the taste profile's vector by
cosine similarity. That's what lets "sad" find "melancholy" and lets a great
song in a different genre surface — the two weaknesses called out in the README.

The pipeline, and how each stage scales:

    song_to_text()   describe a song in words        (per-row; scales for free)
        |
    embed + cache    turn text into a vector, saved   (run once; incremental)
        |            to disk so we don't recompute
        |
    search()         find the closest vectors         (THE swappable piece:
        |                                               brute-force numpy now,
        |                                               FAISS / vector DB later)
        v
    (song, score, explanation)   same shape recommender.py returns
"""

import hashlib
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import numpy as np

# Small, fast, fully-local embedding model (~90MB, no API key, runs offline).
# Anthropic has no native embeddings endpoint, so embeddings are done locally;
# Claude can be layered on later just to write the explanations.
_MODEL_NAME = "all-MiniLM-L6-v2"

# Where cached song embeddings live, next to the catalog.
_CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "song_embeddings.npz"

# Lazily-loaded singleton so we only pay the model load once per process.
_model = None


def _get_model():
    """Load the embedding model on first use (import kept local so the baseline
    recommender still works even if sentence-transformers isn't installed)."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover - environment guard
            raise ImportError(
                "The RAG recommender needs sentence-transformers.\n"
                "Install it with:  pip install sentence-transformers numpy"
            ) from exc
        _model = SentenceTransformer(_MODEL_NAME)
    return _model


# ---------------------------------------------------------------------------
# Describing songs and profiles in the SAME words
#
# Both a song and a taste profile go through _descriptors(), so they end up
# described in the same "language" before we compare them. The exact wording
# isn't critical — the embedding model reads meaning, not keywords.
# ---------------------------------------------------------------------------

def _descriptors(energy: float, valence: float, danceability: float,
                 acousticness: float, tempo_bpm: float) -> List[str]:
    """Turn the numeric features into plain-English tags shared by songs and
    profiles."""
    tags = []
    tags.append("high energy" if energy > 0.6 else "low energy" if energy < 0.4 else "medium energy")
    tags.append("upbeat and positive" if valence > 0.6 else "melancholy and downbeat" if valence < 0.4 else "emotionally neutral")
    tags.append("very danceable" if danceability > 0.6 else "not very danceable")
    tags.append("acoustic and organic" if acousticness > 0.6 else "produced and electronic")
    tags.append("fast tempo" if tempo_bpm > 120 else "slow tempo" if tempo_bpm < 90 else "mid tempo")
    return tags


def song_to_text(song: Dict) -> str:
    """Turn one song's fields into a sentence. Runs on every song — you never
    hand-write these."""
    tags = _descriptors(
        song["energy"], song["valence"], song["danceability"],
        song["acousticness"], song["tempo_bpm"],
    )
    return (
        f"{song['title']} by {song['artist']}. "
        f"A {song['mood']} {song['genre']} track. "
        f"{', '.join(tags)}, tempo around {int(song['tempo_bpm'])} bpm."
    )


def profile_to_text(user_prefs: Dict) -> str:
    """Turn the taste profile into a sentence, described the same way songs are."""
    genre = user_prefs.get("genre", "any genre")
    mood = user_prefs.get("mood", "any mood")
    tags = _descriptors(
        user_prefs.get("energy", 0.5),
        user_prefs.get("valence", 0.5),
        user_prefs.get("danceability", 0.5),
        user_prefs.get("acousticness", 0.5),
        user_prefs.get("tempo_bpm", 105),
    )
    return (
        f"A listener who wants {mood} {genre} music. "
        f"{', '.join(tags)}, tempo around {int(user_prefs.get('tempo_bpm', 105))} bpm."
    )


# ---------------------------------------------------------------------------
# Embedding + caching
#
# Embeddings are computed ONCE and saved to disk. On later runs we only
# recompute if the catalog changed (detected by hashing the song sentences).
# At scale this is the difference between embedding N songs every request and
# embedding only the ones that are new.
# ---------------------------------------------------------------------------

def _catalog_fingerprint(song_texts: List[str]) -> str:
    """A hash of all song sentences — changes whenever the catalog changes."""
    joined = "\n".join(song_texts).encode("utf-8")
    return hashlib.sha256(joined).hexdigest()


def _embed_songs(song_texts: List[str]) -> np.ndarray:
    """Return an (N, dim) array of song embeddings, reusing the on-disk cache
    when the catalog is unchanged."""
    fingerprint = _catalog_fingerprint(song_texts)

    if _CACHE_PATH.exists():
        cached = np.load(_CACHE_PATH, allow_pickle=True)
        if str(cached["fingerprint"]) == fingerprint:
            return cached["vectors"]

    # Cache miss (first run, or the catalog changed): embed and save.
    vectors = _get_model().encode(song_texts, convert_to_numpy=True)
    _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(_CACHE_PATH, vectors=vectors, fingerprint=fingerprint)
    return vectors


# ---------------------------------------------------------------------------
# search() — THE swappable piece
#
# Brute-force cosine similarity: exact, and instant for thousands of songs.
# At millions, replace ONLY the body of this function with an approximate
# nearest-neighbour index (faiss / hnswlib) or a vector DB (pgvector, Qdrant).
# Nothing above or below this function has to change.
# ---------------------------------------------------------------------------

def search(query_vec: np.ndarray, song_vecs: np.ndarray, k: int) -> List[Tuple[int, float]]:
    """Return the indices of the k most similar songs, with their similarity
    scores, as (index, score) pairs sorted best-first."""
    q = query_vec / (np.linalg.norm(query_vec) + 1e-12)
    s = song_vecs / (np.linalg.norm(song_vecs, axis=1, keepdims=True) + 1e-12)
    sims = s @ q  # cosine similarity against every song
    top = np.argsort(sims)[::-1][:k]
    return [(int(i), float(sims[i])) for i in top]


# ---------------------------------------------------------------------------
# Explanation
#
# Keeps the project's transparency: we say *why* a song matched by reporting
# the descriptors it shares with the taste profile, plus the raw similarity.
# ---------------------------------------------------------------------------

def _explain(user_prefs: Dict, song: Dict, similarity: float) -> str:
    reasons: List[str] = []

    if song.get("genre") == user_prefs.get("genre"):
        reasons.append(f"same genre ({song['genre']})")
    if song.get("mood") == user_prefs.get("mood"):
        reasons.append(f"same mood ({song['mood']})")

    profile_tags = set(_descriptors(
        user_prefs.get("energy", 0.5), user_prefs.get("valence", 0.5),
        user_prefs.get("danceability", 0.5), user_prefs.get("acousticness", 0.5),
        user_prefs.get("tempo_bpm", 105),
    ))
    song_tags = set(_descriptors(
        song["energy"], song["valence"], song["danceability"],
        song["acousticness"], song["tempo_bpm"],
    ))
    shared = profile_tags & song_tags
    reasons.extend(sorted(shared))

    if not reasons:
        reasons.append("close overall vibe to your taste")

    return f"semantic match {similarity:.2f} — " + "; ".join(reasons)


# ---------------------------------------------------------------------------
# Public entry point — same (song, score, explanation) shape as
# recommender.recommend_songs, so src/main.py can call either engine.
# ---------------------------------------------------------------------------

def recommend_songs_rag(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Rank songs by semantic similarity to the taste profile and return the
    top k as (song_dict, score, explanation) tuples."""
    song_texts = [song_to_text(s) for s in songs]
    song_vecs = _embed_songs(song_texts)

    query_vec = _get_model().encode([profile_to_text(user_prefs)], convert_to_numpy=True)[0]

    results = []
    for idx, similarity in search(query_vec, song_vecs, k):
        song = songs[idx]
        results.append((song, similarity, _explain(user_prefs, song, similarity)))
    return results
