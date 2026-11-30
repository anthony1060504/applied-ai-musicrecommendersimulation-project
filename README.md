# RythmResonator: Explainable Music Recommendations

RythmResonator turns a listening request into a reviewable preference profile using Google's Gemini API, then ranks songs with transparent feature-based scores. Listeners can correct the AI's suggestion or select a preset manually, making the system's assumptions visible before they affect recommendations.

## Original project and current scope

The original project, **Music Recommender Simulation**, aimed to represent songs and listener preferences as data, rank songs using a weighted scoring rule, and examine the strengths and weaknesses of the resulting recommendations. It used a small song catalog and structured preference profiles to demonstrate explainable, content-based recommendation without training a machine-learning model.

The extension provides a Streamlit interface, five listening presets plus a blank custom profile, Gemini interpretation, validated structured responses, manual fallback, editable preferences, and mandatory confirmation. The original command-line demonstration remains available. Automated tests and running-app checks verify the application flow. The project author also tested live Gemini suggestions and reported the expected behavior for the suggested checklist. See the [Stage 4 evaluation](reports/stage4_evaluation.md) for the structured results and their limits.

## Architecture overview

The original ranking core remains deterministic:

```mermaid
flowchart LR
    Profile[Structured preference profile] --> Rank[Weighted scoring and ranking]
    CSV[Song catalog] --> Load[CSV loader]
    Load --> Rank
    Rank --> Output[Top K songs, scores, and explanations]
```

[The extension architecture](diagrams/architecture.mmd) shows the implemented end-to-end flow. Gemini proposes a supported preset from a listening request and optional context. Pydantic validates the response structure and preset identifier; failures, ambiguity, conflicting requirements, unsupported requests, or adversarial requests lead to manual selection. Both paths require the listener to review, correct, and confirm preferences before a server-side validator passes them to the recommendation engine. Any preference edit clears the prior confirmation and results.

Structured test cases, optional minimal event logging, and an evaluation runner support reliability checks. Solid arrows represent application data flow or evaluation processing; dashed arrows represent test execution and observation. Presets constrain the AI's choices; this is not retrieval-augmented generation. The model's labels and explanations still require human review: schema validation cannot establish whether an interpretation is semantically correct.

Key files:

- [Streamlit application](streamlit_app.py): listening request, review, confirmation, and recommendation UI.
- [Gemini interpreter](src/interpreter.py): system instructions, response schema, provider adapter, and safe fallback categories.
- [Preset catalog and validator](src/profiles.py): supported settings, numeric bounds, and No preference semantics.
- [Confirmation workflow](src/workflow.py): validation, ranking boundary, and minimal event records.
- [Evaluation runner](src/evaluate.py) and [test cases](data/evaluation_cases.json): separate synthetic and live evaluation modes.
- [Command-line runner](src/main.py): the three demonstration profiles and printed results.
- [Recommendation logic](src/recommender.py): CSV loading, feature scoring, ranking, and explanations.
- [Song catalog](data/songs.csv): 18 records with genre, mood, and numeric features.
- [Tests](tests/test_recommender.py): automated checks for the baseline.
- [Stage 4 evaluation](reports/stage4_evaluation.md): automated results, manual test table, failures, improvements, and limitations.
- [Model card](model_card.md): intended use, limitations, evaluation, and the completed Stage 5 reflection on ethics and AI collaboration.

Both the command-line runner and the reviewed UI use the function-based scoring implementation. The class-based API now delegates scoring and explanations to the same rules; its tests check reversed catalog order and specific explanation content.

## Setup and execution

The implementation was verified with Python 3.14.7, Streamlit 1.67.0, google-genai 3.6.1, and Pydantic 2.14.4. Other Python versions have not been verified. Manual selection, baseline examples, and offline tests require no API key. AI suggestions require a Google AI Studio key and network access.

1. Clone or download this repository, then open a terminal in its root directory. Relative catalog paths depend on running commands from that directory.
2. Create a virtual environment:

   ```sh
   python -m venv .venv
   ```

3. Activate it using the command for your shell:

   Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   macOS or Linux:

   ```sh
   source .venv/bin/activate
   ```

4. Install the repository dependencies:

   ```sh
   python -m pip install -r requirements.txt
   ```

   The scoring core uses the standard library. Streamlit provides the UI, google-genai connects to Gemini, Pydantic validates profiles and responses, and pytest runs the tests.

5. To enable AI suggestions, create a key in [Google AI Studio](https://aistudio.google.com/apikey). Copy [the secrets template](.streamlit/secrets.toml.example) to `.streamlit/secrets.toml` and replace the placeholder locally. That file is ignored by Git. Alternatively set `GEMINI_API_KEY` in the environment that launches the app. Never paste the key into source code or commit it. The default model is `gemini-3.1-flash-lite`; set `GEMINI_MODEL` to override it. The CLI live evaluator reads environment variables, not Streamlit secrets.

6. Start the interface:

   ```sh
   python -m streamlit run streamlit_app.py
   ```

   Describe your listening moment, select **Suggest a profile**, inspect the stated and inferred preferences, edit the settings, check the confirmation box, then select **Find my songs**. With no key or a service error, choose a preset manually and follow the same review step. Clear a numeric field or choose **No preference** to omit that feature from scoring.

7. Run the original demonstration if desired:

   ```sh
   python -m src.main
   ```

8. Run the tests and offline evaluation:

   ```sh
   python -m pytest -q
   python -m src.evaluate
   ```

The original runner uses predefined profiles; the Streamlit app accepts natural-language input. Requests and context are limited to 2,000 characters combined. Confirmed numeric features must be between 0 and 1, and tempo between 40 and 220 BPM. This tempo input range is a product constraint; the scoring formula retains its original 108 BPM scale.

### Live evaluation and local records

Once `GEMINI_API_KEY` is configured in your terminal, run:

```sh
python -m src.evaluate --live --repeats 3
```

This makes up to 21 API calls using seven nonempty authored requests; an eighth empty-input case is rejected locally. It may incur provider charges. The runner saves separate JSON and Markdown reports, including expected versus actual status/preset, validated responses, elapsed time, and consistency across repetitions. Live responses must be reviewed before using them as portfolio examples. Offline fixtures are never used by the application as pretend AI responses.

The optional sidebar logging switch writes timestamps, event types, success flags, and correction flags to ignored local `logs/events.jsonl`. It records no raw request, API key, or AI response text. Log-write failures display a warning without blocking ranking. Use `python -m src.evaluate --events logs/events.jsonl` to include aggregate validation, fallback, and AI-preset correction counts in the report. Counts describe events, not unique people or AI accuracy. AI requests do send the listening request and context to Google; provider handling is governed by [Google's Gemini API terms](https://ai.google.dev/gemini-api/terms), not by the local logging setting.

## Sample interactions

These are actual baseline recommender outputs verified on November 29, 2026. Each example shows the input profile and the first three of five returned recommendations. They demonstrate the scoring core, not a generative-AI conversation. The author-reported live interactions are summarized in the [manual evaluation table](reports/stage4_evaluation.md#manual-evaluation-record); verbatim AI responses were not captured. The synthetic responses in [the offline report](reports/offline_evaluation.json) are explicitly labeled test fixtures.

### 1. High energy with a melancholic mood

Input:

```python
{"favorite_mood": "melancholic", "target_energy": 0.95, "target_tempo_bpm": 160}
```

Output:

```text
1. Iron Bloom - Score: 2.91
Because: energy similarity (+2.0); tempo similarity (+0.9)

2. Storm Runner - Score: 2.85
Because: energy similarity (+1.9); tempo similarity (+0.9)

3. Gym Hero - Score: 2.70
Because: energy similarity (+2.0); tempo similarity (+0.7)
```

The leading songs match energy and tempo but not the requested mood, illustrating a conflict between weighted preferences.

### 2. Unsupported labels and extreme numeric targets

Input:

```python
{
    "favorite_genre": "hyperpop", "favorite_mood": "euphoric",
    "target_energy": 1.2, "target_tempo_bpm": 240,
    "target_valence": -0.5, "target_danceability": 1.4
}
```

Output:

```text
1. Iron Bloom - Score: 2.09
Because: energy similarity (+1.5); tempo similarity (+0.3); valence similarity (+0.1); danceability similarity (+0.1)

2. Storm Runner - Score: 1.89
Because: energy similarity (+1.4); tempo similarity (+0.2); valence similarity (+0.0); danceability similarity (+0.3)

3. Gym Hero - Score: 1.67
Because: energy similarity (+1.5); danceability similarity (+0.5)
```

The legacy runner still ranks these inputs directly. The new UI workflow rejects these unsupported labels and out-of-range targets before ranking. This example preserves evidence of the original failure mode. Very small positive contributions can round to `+0.0` in legacy explanations.

### 3. Serene, low-energy, acoustic preferences with metal as the favorite genre

Input:

```python
{
    "favorite_genre": "metal", "favorite_mood": "serene",
    "target_energy": 0.2, "likes_acoustic": True, "target_tempo_bpm": 60
}
```

Output:

```text
1. Glasshouse Waltz - Score: 4.80
Because: mood match (+1.0); energy similarity (+2.0); acousticness similarity (+0.9); tempo similarity (+0.9)

2. Spacewalk Thoughts - Score: 3.76
Because: energy similarity (+1.8); acousticness similarity (+0.9); tempo similarity (+1.0)

3. Library Rain - Score: 3.45
Because: energy similarity (+1.7); acousticness similarity (+0.9); tempo similarity (+0.9)
```

Several close feature matches can outweigh the favorite-genre bonus. Scores use full precision internally; displayed contributions are rounded and may not sum exactly to the displayed score.

## Design decisions and trade-offs

**Deterministic, content-based ranking.** Explicit rules are easy to reproduce and inspect without training data or an external service. They do not learn from listening history or feedback, and their scores are not probabilities of enjoyment.

**Weighted preferences.** Genre matches earn 2 points and mood matches earn 1 point. Energy contributes `2 * (1 - abs(song_value - target))`; valence, danceability, and acousticness each contribute `1 - abs(song_value - target)`. Acoustic preference maps to a target of 1 for true and 0 for false. Tempo contributes `max(0, 1 - abs(song_bpm - target_bpm) / 108)`, using the catalog's 60–168 BPM span. Missing targets contribute nothing. Equal scores preserve catalog order.

This makes energy as influential as genre, but a mood match can be outweighed. The fixed tempo scale is simple but would need review if the catalog changes. Numeric similarities other than tempo are not clamped, so extreme targets can create negative contributions that the positive-match explanations omit.

**AI interpretation separated from ranking.** Gemini selects a preset and provides a short explanation rather than generating songs or scores. The model uses [structured JSON output](https://ai.google.dev/gemini-api/docs/structured-output), followed by independent validation. Presets reduce unsupported choices, but may miss nuance and exact numeric preferences. Every preset value is visibly editable. Temperature is set to zero to reduce variability, but this does not guarantee identical model responses.

**Bounded service use.** API calls happen only when the listener requests a suggestion, with a 20-second SDK timeout and one attempt. Widget edits do not repeatedly call Gemini. Failures produce safe messages and manual selection. No AI-generated confidence score is presented as measured reliability.

## Testing summary

On November 29, 2026, the original demonstration completed and the extension suite reported **65 passed** on Python 3.14.7. Type checking with `ty` passed. The running Streamlit app was checked through its local agent API: manual selection worked, unconfirmed ranking was blocked, confirmation produced recommendations, and edits cleared prior results.

The function-based tests check CSV numeric conversion, weighted scores and reasons, documented preference keys, tempo scaling and its zero floor, missing targets, top-K ordering, and preservation of catalog order in the input data. The demo confirms that all three profiles produce scores and explanations.

The new tests cover invalid and oversized input, malformed or unsupported responses, service errors, numeric bounds and nonfinite values, confirmation enforcement, No preference behavior, correction flags, logging failures, and UI state changes. Mocked Gemini responses test software integration without network access. The class-based starter tests were strengthened after discovering they passed placeholder implementations; both the code and tests are now corrected.

The [offline evaluation report](reports/offline_evaluation.md) records **11/11 synthetic checks passed**. These checks exercise clear, vague, conflicting, unsupported, adversarial, empty, malformed, unknown-preset, and service-failure cases. They do **not** measure Gemini's language understanding. The author subsequently reported expected behavior for the manual checklist, including clear, vague, unsupported, conflicting, and adversarial requests. The [Stage 4 report](reports/stage4_evaluation.md) records these observations separately from the synthetic checks. Broad model accuracy, repeated-run consistency, and listener satisfaction remain unmeasured.

An earlier documented experiment reduced the genre bonus from 2 to 1 and doubled energy's weight. Blue Hour dropped out of the high-energy melancholic profile's top five, while the other two profiles retained their ranking order. The current implementation restores genre to 2 and retains doubled energy. Those historical findings illustrate weight sensitivity; the earlier experiment was not rerun as part of this documentation update.

During manual setup, missing-key feedback exposed a configuration problem. Project-relative settings loading, a key-loaded indicator, and clearing stale missing-key messages improved that flow; regression tests cover the fix. The author then reported that the suggested tests behaved as expected. Stage 4 is documented through automated checks and a parseable human-evaluation table. Follow-up work includes recorded repeated live trials, closer review of stated-versus-inferred explanations, and listener feedback with a broader catalog.

## Stage 5: Reflection and ethics

The full [Stage 5 reflection](model_card.md#stage-5-reflection-and-ethics-thinking-critically-about-your-ai) documents limitations and bias, possible misuse and safeguards, surprises during reliability testing, and collaboration with an AI coding assistant.

The small catalog, five presets, and designer-selected weights limit whose preferences the system can represent. A ranking can follow its rules correctly while missing a listener's intent, especially when mood and energy conflict. Recommendations are for music exploration; their scores do not establish enjoyment or assess a person's emotional state. Existing safeguards include validated profiles, editable preferences, mandatory confirmation, manual fallback, and minimal local event logging. Broader listener evaluation and request limits before wider deployment remain follow-up work.

Reliability testing showed that passing tests can hide unfinished behavior: two starter tests accepted placeholder implementations until their assertions were strengthened. Configuration problems also showed that reliable AI use depends on setup and clear feedback. Automated checks, synthetic fixtures, and the small author-reported live checklist provide different kinds of evidence and do not establish broad model accuracy or fairness.

In collaboration with the AI coding assistant, the author accepted the proposed implementation of their initial idea: map a listening prompt to a supported preset, then use the confirmed profile with the existing scoring algorithm. This kept the scope manageable and the results explainable and testable. The author also questioned the vague proposal to give users controls to correct the interpretation, initially concerned that this could undermine the AI's work. Discussion refined the plan into specific, validated preference controls and a confirmation step, making the balance between AI assistance and listener choice concrete.

## Portfolio Reflection (What this project says about me as an AI engineer)

This project has shown that I can apply my understanding of how AI systems and agents work to a practical coding project and use AI assistants effectively to support development. Building RythmResonator gave me experience translating an idea into clear tasks, discussing implementation choices with an AI assistant, and reviewing whether the resulting behavior matched my goals. I learned that effective AI-assisted development requires more than accepting generated code: it also requires asking questions, testing results, and making informed decisions about how the system should behave. As an AI engineer, this project reflects my ability to combine technical understanding with thoughtful use of AI tools while taking responsibility for the final system.
