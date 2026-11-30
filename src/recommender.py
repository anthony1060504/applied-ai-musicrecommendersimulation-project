from typing import List, Dict, Tuple
from dataclasses import asdict, dataclass
import csv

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

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        return sorted(
            self.songs,
            key=lambda song: score_song(asdict(user), asdict(song))[0],
            reverse=True,
        )[:max(k, 0)]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        _, reasons = score_song(asdict(user), asdict(song))
        return "; ".join(reasons) or "No matching preferences"

def load_songs(csv_path: str) -> List[Dict]:
    """Load song dictionaries from a CSV file with numeric fields converted."""
    print(f"Loading songs from {csv_path}...")
    songs = []
    float_fields = ("energy", "tempo_bpm", "valence", "danceability", "acousticness")

    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            row["id"] = int(row["id"])
            for field in float_fields:
                row[field] = float(row[field])
            songs.append(row)

    return songs

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score a song against user preferences and explain its positive matches."""
    score = 0.0
    reasons = []

    favorite_genre = user_prefs.get("favorite_genre", user_prefs.get("genre"))
    if favorite_genre is not None and song.get("genre") == favorite_genre:
        score += 2.0
        reasons.append("genre match (+2.0)")

    favorite_mood = user_prefs.get("favorite_mood", user_prefs.get("mood"))
    if favorite_mood is not None and song.get("mood") == favorite_mood:
        score += 1.0
        reasons.append("mood match (+1.0)")

    energy_target = user_prefs.get("target_energy", user_prefs.get("energy"))
    numeric_targets = [
        ("energy", energy_target),
        ("tempo_bpm", user_prefs.get("target_tempo_bpm")),
        ("valence", user_prefs.get("target_valence")),
        ("danceability", user_prefs.get("target_danceability")),
    ]
    if "likes_acoustic" in user_prefs:
        acoustic_target = 1.0 if user_prefs["likes_acoustic"] else 0.0
        numeric_targets.insert(1, ("acousticness", acoustic_target))

    for feature, target in numeric_targets:
        song_value = song.get(feature)
        if target is None or song_value is None:
            continue

        if feature == "tempo_bpm":
            similarity = max(0.0, 1.0 - abs(song_value - target) / 108.0)
        else:
            similarity = 1.0 - abs(song_value - target)

        weighted_similarity = similarity * 2.0 if feature == "energy" else similarity
        score += weighted_similarity
        if similarity > 0:
            reasons.append(
                f"{feature.removesuffix('_bpm')} similarity (+{weighted_similarity:.1f})"
            )

    return score, reasons

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Return the top k songs ranked by score with explanations."""
    scored_songs = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        explanation = "; ".join(reasons) or "No matching preferences"
        scored_songs.append((song, score, explanation))

    return sorted(
        scored_songs,
        key=lambda recommendation: recommendation[1],
        reverse=True,
    )[:max(k, 0)]
