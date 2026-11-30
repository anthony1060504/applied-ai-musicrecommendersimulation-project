# Model Card: RythmResonator

## Model identity and implementation status

RythmResonator extends the original **Music Recommender Simulation** with a Gemini-powered listening-request interpreter. Google AI Studio's Gemini API selects a supported preset; a separate deterministic, content-based scoring algorithm ranks the local catalog after human confirmation. No model was trained or fine-tuned for this project.

[The architecture diagram](diagrams/architecture.mmd) describes the implemented AI-assisted flow: interpretation, presets, output validation, human confirmation, profile validation, fallback, and optional local event logging. The default model identifier is `gemini-3.1-flash-lite`, overridable through `GEMINI_MODEL`; the prompt version is `preset-interpreter-v1`. The adapter uses google-genai 3.6.1, structured JSON output, temperature 0, a 2,048-token output limit, a 20-second SDK timeout, and one attempt. These settings do not guarantee determinism or correct understanding. The project author has now manually tested live suggestions and reported the expected checklist behavior. The [Stage 4 report](reports/stage4_evaluation.md) distinguishes those reports from automated evidence. The exact model identifier used in the manual trials was not recorded.

## Intended use

The application supports classroom exploration and portfolio demonstrations of explainable recommendation. Users can describe a listening goal, inspect the AI's proposed preset and stated-versus-inferred explanation, correct each preference, and compare how genre, mood, energy, tempo, valence, danceability, and acousticness affect rankings. Manual preset selection works without an AI service.

It is not a production music service, an assessment of a person's emotional state, or a reliable measure of their full musical taste. A score expresses compatibility with the selected formula, not a calibrated probability that a listener will enjoy a song.

## Data and assumptions

[The catalog](data/songs.csv) contains 18 song records with titles, artists, genre and mood labels, and numeric audio features. The system uses these records as supplied; this documentation does not establish their provenance, licensing, or whether their features were measured or assigned.

The catalog includes no listening history, lyrics, or listener feedback. Sparse genre and mood coverage limits generalization. The algorithm assumes labels are comparable and numeric features meaningfully represent user preferences; those assumptions have not been validated with listeners.

## How recommendations work

The command-line application uses the function-based implementation in [the recommendation module](src/recommender.py). Exact genre and mood matches earn 2 and 1 points respectively. Energy similarity receives weight 2; acousticness, tempo, valence, and danceability each receive weight 1. Missing targets contribute nothing. Songs are sorted by total score, with catalog order breaking ties, and the demo returns the top five.

For non-tempo features, similarity is `1 - abs(song_value - target)`. Tempo similarity is `max(0, 1 - abs(song_bpm - target_bpm) / 108)`. Acoustic preference selects a target of 1 or 0. Explanations show positive contributions rounded to one decimal place; totals use full precision.

The separate class-based API now uses the same scoring function and explanation rules. The legacy command-line demo still calls the core directly; the new UI adds strict input validation and mandatory confirmation around that core.

## Strengths and evaluation evidence

The baseline is reproducible and its scoring rules are inspectable. The low-energy, serene, acoustic example ranks Glasshouse Waltz first, while the high-energy example ranks fast, energetic songs near the top.

On November 29, 2026, **65 automated tests passed** using Python 3.14.7, and type checking passed. Coverage includes the original scoring rules plus response validation, provider failures, rejected input values, confirmation enforcement, UI corrections, No preference behavior, minimal logging, and evaluation reporting. The two weak starter tests were strengthened and the class-based placeholders were implemented. A running-app check verified the manual flow, confirmation gate, and invalidation of results after an edit.

The [offline report](reports/offline_evaluation.md) records **11/11 synthetic fixture checks passed**. These fixtures test application handling, not real Gemini behavior. The [evaluation runner](src/evaluate.py) also supports live requests and repetitions and saves expected versus actual results in JSON and Markdown. The author reported successful manual checks for clear, vague, unsupported, conflicting, adversarial, and empty requests, along with preference-edit and No preference behavior. These observations are recorded in the [manual evaluation table](reports/stage4_evaluation.md#manual-evaluation-record), separately from the fixtures. Exact response transcripts and individual trial counts were not supplied. Broad interpretation accuracy, repeated-run consistency, and the faithfulness of stated/inferred explanations remain unmeasured; simulated confirmation is not a human evaluation.

The earlier weight experiment documented in the original project reduced the genre bonus and doubled energy's contribution. Blue Hour dropped out of the high-energy melancholic top five, while the other profiles retained their ordering. Genre has since been restored to 2 points; energy remains doubled. The historical comparison was not rerun during this documentation update.

## Limitations, bias, and failure modes

- **Limited representation:** Eighteen songs cannot represent diverse listeners, genres, moods, or cultural contexts. Sparse mood coverage can make a stated preference difficult to satisfy.
- **Designer-selected weights:** Energy can contribute twice as much as a mood match. Recommendations may favor energy over the mood the listener intended to prioritize.
- **No learning or personalization over time:** The system does not incorporate feedback, listening history, or multiple preferred genres and moods.
- **Legacy core bypasses validation:** The old command-line examples can still pass unsupported labels and extreme values directly to the scoring core. The new review workflow rejects unsupported genres and moods, numeric values outside 0–1, tempo outside 40–220 BPM, and nonfinite numbers. Code that calls the core directly must enforce its own validation.
- **Explanation precision:** Rounded contributions can appear as `+0.0` or fail to sum visibly to the displayed score. Explanations describe formula contributions, not proof of user satisfaction.
- **Preset approximation:** Five listening presets cannot represent every request, genre, or combination of preferences. The model selects defaults rather than extracting exact numeric preferences. Users must edit defaults that do not match their intent.
- **Semantic errors remain possible:** A schema-valid response can still choose the wrong preset, mislabel an inference as stated, or miss a conflicting or adversarial request. Guardrails constrain output structure and values, not truth or semantic correctness. The model has no tools or access to the key through its prompt, and its text is displayed as plain text.
- **Evaluation limits:** Mocked responses and authored rubrics are not listener feedback. Live manual evaluation is limited to a small checklist reported by one evaluator. No fairness study or production reliability assessment has been completed. Human confirmation helps only when the person meaningfully reviews the settings.

## Privacy and safeguards

The legacy demo and manual UI path make no AI-service calls. Selecting **Suggest a profile** sends the listening request and optional context to Google's Gemini API along with system instructions, preset settings, and supported catalog labels. The API key is read locally from an environment variable or Streamlit secrets; it is not included in the model prompt. No raw requests or responses are intentionally persisted by application logging. Session state temporarily retains the current interaction.

Response validation checks required fields, allowed statuses, supported preset identifiers, text bounds, and usable structure. Missing credentials, provider errors, unusable output, and unclear requests lead to manual selection. Both AI and manual paths require confirmation; edits clear the old confirmation and recommendations. API exceptions are replaced with fixed messages so provider error text cannot reveal keys or request content in the UI or event records.

Optional local event logging is off by default. When enabled, it records only timestamps, event categories, success flags, and correction flags to an ignored local file. A write failure produces a visible warning without blocking recommendations. Synthetic and live evaluation reports deliberately retain the authored test inputs and validated model responses for review; use only nonsensitive test cases. Local logging choices do not control Google's storage or use of API inputs: consult the [Gemini API terms](https://ai.google.dev/gemini-api/terms) for the applicable account/service terms. No zero-retention guarantee is made.

## Responsible-AI reflection — submission draft

### How I collaborated with AI

I used an AI coding assistant to review the original documentation, implementation, and architecture, then help implement the extension and its tests. I selected Google AI Studio as the provider. The assistant added structured-output validation, manual fallback, human review, and evaluation records, and checked the code using automated tests and the running interface. I then tested the suggested requests and controls in the local app and reported that they behaved as expected after resolving the configuration issue. I remain responsible for reviewing these changes and completing this reflection with my own experience.

### One suggestion I accepted

I accepted the suggestion to rewrite the documentation while preserving the original project's name and useful experimental findings. This gives readers a clear account of the project's foundation and makes the effects of earlier scoring decisions visible.

### One suggestion I rejected or revised — author input required

**Before submission, replace this paragraph with a real example:** What did the AI suggest? What did you reject or change, why, and what did you do instead? The available conversation does not establish a specific rejected or revised AI suggestion, so one has not been invented here.

### What the system's limitations taught me

The weight experiment shows that a recommendation can follow its rules correctly while missing an important preference. Higher energy weighting displaced a melancholic match, and unsupported legacy inputs still generated plausible-looking results. These behaviors reinforce the need to inspect examples, validate inputs, and distinguish a convincing explanation from evidence that the system understood the listener. The language-model integration adds a separate interpretation problem: passing schema checks and mock tests does not show that Gemini understood a real request. Meaningful user correction and live evaluation are both necessary.

## Next steps

Extend the completed manual checklist with recorded live trials, including the model identifier, exact responses, and repeated-run outcomes. Record model failures and any resulting prompt or preset changes rather than replacing failed evidence. Evaluate a broader catalog with listener feedback and review whether the supported presets are sufficiently expressive. Complete the personal reflection above before treating this model card as submission-ready.
