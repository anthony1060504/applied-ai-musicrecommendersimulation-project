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

## Stage 5. Reflection and Ethics: Thinking Critically About Your AI

### What are the limitations or biases in my system?

My system can only recommend from 18 songs and interpret requests through five presets. This narrow selection favors the genres, moods, and listening goals already represented in the catalog. It cannot represent everyone's musical taste or cultural understanding of a mood. The genre and mood labels and numeric features are taken as supplied, and their provenance and accuracy have not been established. Gemini may also interpret language through associations that do not match the listener's meaning; I have not measured that bias across languages or groups of listeners.

The ranking weights reflect design choices rather than learned listener preferences. The earlier weight experiment displaced a melancholic match when energy was emphasized, showing that a mathematically correct ranking can still miss what matters to a person. Catalog order also breaks ties, so selecting No preference for every field produces an ordering without evidence that those songs are better choices. Scores and explanations should therefore be read as descriptions of the formula, not objective judgments of music quality or predictions of enjoyment.

Human review, editable preferences, and manual fallback help users correct these limitations, but they do not remove them. A broader catalog, clearer data provenance, and feedback from diverse listeners would be needed before making stronger claims about usefulness or fairness.

### Could my AI be misused, and how would I prevent that?

Someone could present its recommendations as an assessment of a person's emotions or mental health, or treat its scores as proof of their taste. A future operator could also change the weights to promote particular songs while describing the results as neutral. I would limit claims to music exploration, keep ranking rules visible, and disclose any promotional influence. The current system is not designed or evaluated for diagnosis or consequential decisions about people.

A user could enter sensitive personal details into a listening request or try to make the model ignore its instructions. Requests sent through Suggest a profile go to Google's Gemini API. Existing safeguards keep the API key out of the prompt, validate responses against supported presets, display model text as plain text, require confirmation, and offer manual selection when interpretation fails. Optional application event logging excludes raw prompts, responses, and keys. The [configuration example](.streamlit/secrets.toml.example) contains a placeholder; real credentials belong in the ignored private configuration or an environment variable.

These measures reduce risk without guaranteeing prevention. Before wider deployment, I would add a clear reminder to avoid sensitive information, review provider data-handling terms, and introduce request limits to reduce API abuse and unexpected costs. Evaluation reports retain test inputs and validated responses, so I would continue using nonsensitive test cases. One successful adversarial test is not evidence that every prompt-injection attempt will fail.

### What surprised me while testing my AI's reliability?

 The most surprising finding was that passing tests could hide unfinished behavior. Two starter tests accepted catalog-order output and a placeholder explanation. Strengthening the assertions and implementing shared scoring made those tests meaningful. This taught me to ask whether a test would actually fail when the feature is broken.

The configuration problem was another useful lesson: a valid saved key did not immediately translate into a working experience in the earlier session. Clear configuration loading and status feedback mattered alongside model behavior. The [Stage 4 report](reports/stage4_evaluation.md) records 65 passing automated tests, 11 passing synthetic fixtures, and successful author-reported manual checks. Those are different kinds of evidence: synthetic fixtures check application handling, while the small manual checklist gives limited evidence about live interpretation. Neither proves broad accuracy, fairness, or consistency across repeated requests.

### How I collaborated with AI

I used an AI coding assistant to review the original documentation, implementation, and architecture, then help implement the extension and its tests. I selected Google AI Studio as the provider. The assistant added structured-output validation, manual fallback, human review, and evaluation records, and checked the code using automated tests and the running interface. I then tested the suggested requests and controls in the local app and reported that they behaved as expected after resolving the configuration issue. I remain responsible for reviewing these changes and completing this reflection with my own experience.

### One suggestion I accepted

My initial idea was to take a user's listening prompt and provide a preset profile. I accepted the AI coding assistant's suggestion for how to implement that idea: use Gemini to interpret the request and select from a small set of supported listening presets, then pass the confirmed profile to the existing recommendation algorithm. For example, a request for quiet lofi music for studying could lead to the Quiet focus preset, whose preference settings the user can review before generating recommendations.

I accepted this approach because it connected natural language input to the scoring system we already had and kept the project manageable. Predefined profiles gave us concrete outputs to validate and test, while the existing scoring rules kept song rankings explainable. This helped turn my idea into an implementable workflow, with the understood limitation that five presets cannot capture every listening request.

### One suggestion I revised through discussion

In Stage 1, the AI proposed: “The user sees the interpretation, its rationale, and controls to correct it.” I did not accept that part of the plan as written because it was unclear how much control the user would have. I asked, “For ‘4. The user sees the interpretation, its rationale, and controls to correct it.’, to what extent of control would the user have over the interpretation to correct it?” I was initially skeptical that giving users control over the interpretation might undermine the work of the AI.

Through conversation and further explanation, we revised this part of the plan to make the controls concrete. The AI proposes a listening preset and explains its interpretation; the user can review and edit the supported preferences, including genre, mood, energy, tempo, valence, danceability, and acoustic preference, before confirming the profile. Those edits stay within the application's supported labels and numeric ranges. The recommendation algorithm then ranks songs using the confirmed profile, and later edits require confirmation again.

This discussion clarified the purpose of user control for me. The AI still helps translate a natural-language request into a usable starting point, while the listener can correct assumptions that do not reflect their intent. I revised the suggestion because the original wording was too vague to judge how that balance would work. Making the controls explicit gave us a clearer plan to implement and test.

## Next steps

Extend the completed manual checklist with recorded live trials, including the model identifier, exact responses, and repeated-run outcomes. Record model failures and any resulting prompt or preset changes rather than replacing failed evidence. Evaluate a broader catalog with listener feedback and review whether the supported presets are sufficiently expressive.
