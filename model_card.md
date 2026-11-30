# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

**RythmResonator 1.0**

---

## 2. Intended Use  

RythmResonator ranks up to five songs from its small catalog using a listener's stated genre, mood, and audio-feature preferences. It assumes those preferences are known and that the catalog's song labels and numeric features are accurate indicators of what the listener may enjoy. This recommender is intended for classroom exploration of simple, explainable scoring, not as a production music service or a reliable measure of a person's full taste.

---

## 3. How the Model Works  

RythmResonator compares each song's genre and mood, along with its energy, tempo, valence, danceability, and acousticness, to the preferences provided by the user. An exact genre match earns two points and an exact mood match earns one point, while numeric features earn more points when their values are closer to the user's targets; energy similarity counts twice, and each other numeric feature can contribute up to one point. The acoustic preference sets a target for more or less acoustic songs. The recommender adds these points, ranks the songs, and returns the top five with brief explanations of their matching features. In our earlier weight experiment, we reduced the genre-match bonus from two points to one and doubled the energy contribution. The genre-match bonus has since been restored to two points; energy similarity remains doubled. The experiment results below describe the historical comparison.

---

## 4. Data  

The catalog contains 18 song records with genre, mood, energy, tempo, valence, danceability, and acousticness fields. It spans genres including pop, rock, lofi, jazz, classical, metal, country, and blues, with moods such as happy, chill, intense, serene, and melancholic. No songs were added or removed for these experiments. This small catalog has sparse representation for some moods, and it does not include listening histories, lyrics, cultural context, or direct feedback from listeners, so it cannot represent the full range of musical taste.

---

## 5. Strengths  

The recommender works most clearly when a user's preferences match features represented in the catalog. For the low-energy, serene, acoustic profile, Glasshouse Waltz ranked first, matching the requested mood and closely matching energy, acousticness, and tempo. The high-energy profile also placed energetic, fast-tempo songs near the top, and the explanations make it possible to see which preferences contributed to each recommendation.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

In the High-Energy Melancholic experiment, doubling the energy weight caused Blue Hour, the only melancholic song in the original top five, to drop out of the top five. Energy similarity can now contribute up to two points, while a mood match contributes only one, so a close energy match can outweigh a user's stated mood preference. This may give users whose mood and energy preferences conflict recommendations that match only one side of their taste, narrowing what they see. The small catalog, with only one melancholic song, limits how much we can conclude about this effect or its prevalence in a larger music collection.

---

## 7. Evaluation  

I tested High-Energy Melancholic, Unseen Preferences with Extreme Targets, and Metal, Serene, Low-Energy Acoustic profiles. I reviewed the top five songs, scores, and explanations, then compared the results before and after reducing the genre bonus and doubling energy's weight. The most noticeable change was Blue Hour dropping out of the High-Energy Melancholic top five, while the unsupported genre and mood profile still received recommendations based on numeric features and kept the same ranking order. Glasshouse Waltz remained first for the low-energy, serene, acoustic profile; this was a qualitative check of expected behavior, not a measured accuracy test against listener feedback.

---

## 8. Future Work  

Future work could expand the catalog, especially for underrepresented moods and genres, and let users express more than one preferred mood or genre. The scoring could allow users to balance energy against mood, and the recommender could add a diversity rule to avoid filling the top five with very similar tracks. Explanations could show how each feature contributed to a song's score, while input validation could flag numeric targets outside the supported ranges. Finally, testing with listener feedback and a larger catalog would help determine whether these changes improve recommendations in practice.

---

## 9. Personal Reflection  

I learned that a recommender's output depends not only on the user's preferences, but also on how the system weights each feature. I was surprised that doubling the energy weight pushed Blue Hour out of the High-Energy Melancholic top five, even though it was the only melancholic match there before the change. This experiment made me more cautious about assuming music apps understand someone's full taste; their recommendations reflect design choices and the data they have available.
