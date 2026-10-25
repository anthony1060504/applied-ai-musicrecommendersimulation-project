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

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



