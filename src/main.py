"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from .recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv") 
    print(f"Loaded songs: {len(songs)}")

    profiles = [
        (
            "High-Energy Melancholic",
            {
                "favorite_mood": "melancholic",
                "target_energy": 0.95,
                "target_tempo_bpm": 160,
            },
        ),
        (
            "Unseen Preferences, Extreme Targets",
            {
                "favorite_genre": "hyperpop",
                "favorite_mood": "euphoric",
                "target_energy": 1.2,
                "target_tempo_bpm": 240,
                "target_valence": -0.5,
                "target_danceability": 1.4,
            },
        ),
        (
            "Metal, Serene, Low-Energy Acoustic",
            {
                "favorite_genre": "metal",
                "favorite_mood": "serene",
                "target_energy": 0.2,
                "likes_acoustic": True,
                "target_tempo_bpm": 60,
            },
        ),
    ]

    for profile_name, user_prefs in profiles:
        preferences = ", ".join(
            f"{key}={value}" for key, value in user_prefs.items()
        )
        print(f"\nProfile: {profile_name}")
        print(f"Preferences: {preferences}")
        print("Top recommendations:\n")

        recommendations = recommend_songs(user_prefs, songs, k=5)
        for rank, (song, score, explanation) in enumerate(recommendations, start=1):
            print(f"{rank}. {song['title']} - Score: {score:.2f}")
            print(f"Because: {explanation}")
            print()


if __name__ == "__main__":
    main()
