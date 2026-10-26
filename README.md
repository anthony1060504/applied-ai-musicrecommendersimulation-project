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

Explain your design in plain language.

Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo
- What information does your `UserProfile` store
- How does your `Recommender` compute a score for each song
- How do you choose which songs to recommend

You can include a simple diagram or bullet list if helpful.

Real-world music recommenders use listening behavior, song characteristics, and patterns across listeners to estimate what someone may enjoy next. This project focuses on a simple, explainable content-based approach: each `Song` has genre, mood, energy, tempo, valence, danceability, and acousticness features, while a `UserProfile` stores a favorite genre and mood, target energy, and acoustic preference. The `Recommender` will compare each song's features with the user's preferences using a weighted scoring rule that rewards closer matches, then rank the songs and return the highest-scoring recommendations.

### Algorithm Recipe

The user profile contains a `favorite_genre`, `favorite_mood`, and numeric targets for energy, acousticness (`likes_acoustic`), tempo in BPM, valence, and danceability. The recommender evaluates every song in `data/songs.csv` and adds these points:

- **+2 points** when the song's genre matches `favorite_genre`.
- **+1 point** when the song's mood matches `favorite_mood`.
- **Up to +1 similarity point each** for energy, acousticness, tempo, valence, and danceability.

For energy, acousticness, valence, and danceability, similarity is `1 - abs(song_value - target_value)`. For tempo, similarity is `max(0, 1 - abs(song_tempo_bpm - target_tempo_bpm) / 108)`, using the current catalog's 60–168 BPM span. The scores are added, all songs are sorted from highest to lowest, and the top `K` songs are returned.

### Potential Biases

Genre receives twice as many points as a mood match or any single numeric feature, so the system may over-prioritize a favorite genre and miss a great match from another genre. It also represents taste with one favorite genre and mood and a small set of audio features, so it may overlook preferences that are not captured by these fields.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   pyth -m venv .venvon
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

Paste a sample of your recommender's output here as a text block so a reader can see what it produces:

```
Loaded songs: 18
User profile: genre=pop, mood=happy, energy=0.8

Top recommendations:

1. Sunrise City - Score: 3.98
Because: genre match (+2.0); mood match (+1.0); energy similarity (+1.0)

2. Gym Hero - Score: 2.87
Because: genre match (+2.0); energy similarity (+0.9)

3. Rooftop Lights - Score: 1.96
Because: mood match (+1.0); energy similarity (+1.0)

4. Pocket Parade - Score: 0.99
Because: energy similarity (+1.0)

5. Night Drive Loop - Score: 0.95
Because: energy similarity (+0.9)

```

```
Loading songs from data/songs.csv...
Loaded songs: 18

Profile: High-Energy Melancholic
Preferences: favorite_mood=melancholic, target_energy=0.95, target_tempo_bpm=160
Top recommendations:

1. Iron Bloom - Score: 1.92
Because: energy similarity (+1.0); tempo similarity (+0.9)

2. Storm Runner - Score: 1.89
Because: energy similarity (+1.0); tempo similarity (+0.9)

3. Gym Hero - Score: 1.72
Because: energy similarity (+1.0); tempo similarity (+0.7)

4. Blue Hour - Score: 1.64
Because: mood match (+1.0); energy similarity (+0.4); tempo similarity (+0.2)

5. Sunrise City - Score: 1.48
Because: energy similarity (+0.9); tempo similarity (+0.6)


Profile: Unseen Preferences, Extreme Targets
Preferences: favorite_genre=hyperpop, favorite_mood=euphoric, target_energy=1.2, target_tempo_bpm=240, target_valence=-0.5, target_danceability=1.4
Top recommendations:

1. Iron Bloom - Score: 1.33
Because: energy similarity (+0.8); tempo similarity (+0.3); valence similarity (+0.1); danceability similarity (+0.1)

2. Storm Runner - Score: 1.18
Because: energy similarity (+0.7); tempo similarity (+0.2); valence similarity (+0.0); danceability similarity (+0.3)

3. Gym Hero - Score: 0.94
Because: energy similarity (+0.7); danceability similarity (+0.5)

4. Night Drive Loop - Score: 0.89
Because: energy similarity (+0.6); valence similarity (+0.0); danceability similarity (+0.3)

5. Pocket Parade - Score: 0.72
Because: energy similarity (+0.6); danceability similarity (+0.5)


Profile: Metal, Serene, Low-Energy Acoustic
Preferences: favorite_genre=metal, favorite_mood=serene, target_energy=0.2, likes_acoustic=True, target_tempo_bpm=60
Top recommendations:

1. Glasshouse Waltz - Score: 3.82
Because: mood match (+1.0); energy similarity (+1.0); acousticness similarity (+0.9); tempo similarity (+0.9)

2. Spacewalk Thoughts - Score: 2.84
Because: energy similarity (+0.9); acousticness similarity (+0.9); tempo similarity (+1.0)

3. Library Rain - Score: 2.60
Because: energy similarity (+0.9); acousticness similarity (+0.9); tempo similarity (+0.9)

4. Coffee Shop Stories - Score: 2.44
Because: energy similarity (+0.8); acousticness similarity (+0.9); tempo similarity (+0.7)

5. Focus Flow - Score: 2.39
Because: energy similarity (+0.8); acousticness similarity (+0.8); tempo similarity (+0.8)

```

---

## Experiments You Tried

I tested a weight shift that changed the genre-match bonus from +2 to +1 and doubled energy similarity. The top three songs for the High-Energy Melancholic profile stayed the same, but Sunrise City and Rooftop Lights moved above Blue Hour. Blue Hour still matched the requested melancholic mood, but the higher energy weight favored tracks whose energy was closer to the high target. This shows how changing feature weights can change rankings even when the user's preferences stay fixed.

For the Unseen Preferences, Extreme Targets profile, none of the songs matched the requested genre or mood, so the genre weight change had no effect. Doubling energy increased the scores and kept the same five songs in the same order. For the Metal, Serene, Low-Energy Acoustic profile, Glasshouse Waltz remained first and the top-five order was unchanged; the stronger energy weight raised scores but did not outweigh its mood, acousticness, and tempo matches. These profiles show that a weight change can alter scores without necessarily changing every ranking.

Tempo and valence were already part of the scoring logic before this experiment, so I did not add them or change their weights. Tempo continued to contribute to the profiles that specified a tempo target, while valence contributed to the extreme-target profile. The experiment specifically tested the relative importance of energy and genre.


```

Loading songs from data/songs.csv...
Loaded songs: 18

Profile: High-Energy Melancholic
Preferences: favorite_mood=melancholic, target_energy=0.95, target_tempo_bpm=160
Top recommendations:

1. Iron Bloom - Score: 2.91
Because: energy similarity (+2.0); tempo similarity (+0.9)

2. Storm Runner - Score: 2.85
Because: energy similarity (+1.9); tempo similarity (+0.9)

3. Gym Hero - Score: 2.70
Because: energy similarity (+2.0); tempo similarity (+0.7)

4. Sunrise City - Score: 2.35
Because: energy similarity (+1.7); tempo similarity (+0.6)

5. Rooftop Lights - Score: 2.29
Because: energy similarity (+1.6); tempo similarity (+0.7)


Profile: Unseen Preferences, Extreme Targets
Preferences: favorite_genre=hyperpop, favorite_mood=euphoric, target_energy=1.2, target_tempo_bpm=240, target_valence=-0.5, target_danceability=1.4
Top recommendations:

1. Iron Bloom - Score: 2.09
Because: energy similarity (+1.5); tempo similarity (+0.3); valence similarity (+0.1); danceability similarity (+0.1)

2. Storm Runner - Score: 1.89
Because: energy similarity (+1.4); tempo similarity (+0.2); valence similarity (+0.0); danceability similarity (+0.3)

3. Gym Hero - Score: 1.67
Because: energy similarity (+1.5); danceability similarity (+0.5)

4. Night Drive Loop - Score: 1.44
Because: energy similarity (+1.1); valence similarity (+0.0); danceability similarity (+0.3)

5. Pocket Parade - Score: 1.31
Because: energy similarity (+1.2); danceability similarity (+0.5)


Profile: Metal, Serene, Low-Energy Acoustic
Preferences: favorite_genre=metal, favorite_mood=serene, target_energy=0.2, likes_acoustic=True, target_tempo_bpm=60
Top recommendations:

1. Glasshouse Waltz - Score: 4.80
Because: mood match (+1.0); energy similarity (+2.0); acousticness similarity (+0.9); tempo similarity (+0.9)

2. Spacewalk Thoughts - Score: 3.76
Because: energy similarity (+1.8); acousticness similarity (+0.9); tempo similarity (+1.0)

3. Library Rain - Score: 3.45
Because: energy similarity (+1.7); acousticness similarity (+0.9); tempo similarity (+0.9)

4. Coffee Shop Stories - Score: 3.27
Because: energy similarity (+1.7); acousticness similarity (+0.9); tempo similarity (+0.7)

5. Focus Flow - Score: 3.19
Because: energy similarity (+1.6); acousticness similarity (+0.8); tempo similarity (+0.8)

```
---

## Limitations and Risks

- The catalog contains only 18 songs, and some moods, such as melancholic, have very few examples.
- In our experiment, doubling the energy weight pushed the only melancholic match out of the High-Energy Melancholic profile's top five, so energy can outweigh a user's mood preference.
- The recommender uses song metadata and audio features; it does not consider lyrics, listening history, or context such as why someone wants a particular mood.
- The numeric similarity formulas assume reasonable target values, so extreme or out-of-range preferences may produce rankings that do not reflect a user's actual taste.

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



