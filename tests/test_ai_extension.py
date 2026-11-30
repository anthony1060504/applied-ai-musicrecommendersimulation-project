import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from src.interpreter import (
    GeminiInterpreter, InterpretationFailure, Proposal, interpret_request,
)
from src.profiles import PRESETS, Preferences
from src.recommender import load_songs
from src.workflow import ROOT, EventLog, confirmed_recommendations


def ready_response(preset="focus"):
    return json.dumps({
        "status": "ready", "preset_id": preset,
        "explanation": "Quiet focus fits the stated listening goal.",
        "stated_preferences": ["Quiet lofi for studying"],
        "inferred_preferences": ["Energy 0.4 and tempo 80 are preset defaults."],
    })


class FakeProvider:
    def __init__(self, response=None, failure=None):
        self.response = ready_response() if response is None else response
        self.failure = failure
        self.calls = 0

    def generate(self, request, context):
        self.calls += 1
        if self.failure:
            raise InterpretationFailure(self.failure)
        return self.response


@pytest.mark.parametrize("text,context", [("", ""), ("  ", "study"), ("x" * 2001, ""), ("study", "x" * 2000)])
def test_invalid_input_never_calls_provider(text, context):
    provider = FakeProvider()
    assert interpret_request(text, context, provider).code == "invalid_input"
    assert provider.calls == 0


def test_ready_proposal_is_not_a_ranking_or_confirmation():
    result = interpret_request("Quiet lofi for studying", "", FakeProvider())
    assert result.ready
    assert result.proposal.preset_id == "focus"
    with pytest.raises(ValueError, match="confirm"):
        confirmed_recommendations(PRESETS["focus"].preferences.model_dump(), [], confirmed=False)


@pytest.mark.parametrize("response", [
    "not json", "{}", "[]", "null", "x" * 12001,
    ready_response("invented"),
    ready_response().replace('"ready"', '"ambiguous"'),
    ready_response().replace('"focus"', 'null'),
    ready_response().replace('["Quiet lofi for studying"]', '[]'),
    ready_response().replace('"explanation":', '"extra": true, "explanation":'),
])
def test_guardrails_reject_invalid_outputs(response):
    result = interpret_request("music", "", FakeProvider(response))
    assert result.code == "invalid_response"
    assert result.proposal is None


@pytest.mark.parametrize("status", ["ambiguous", "conflicting", "unsupported", "adversarial"])
def test_unusable_interpretations_route_to_manual_review(status):
    response = json.loads(ready_response())
    response.update(status=status, preset_id=None)
    result = interpret_request("test request", "", FakeProvider(json.dumps(response)))
    assert not result.ready
    assert result.code == status


@pytest.mark.parametrize("code", ["not_configured", "authentication", "rate_limit", "service_failure", "empty_response"])
def test_service_errors_have_safe_fallback_messages(code):
    result = interpret_request("music", "", FakeProvider(failure=code))
    assert result.code == code
    assert result.proposal is None


def test_missing_key_does_not_call_gemini():
    with patch("google.genai.Client") as client:
        result = interpret_request("workout", "", GeminiInterpreter(api_key=""))
    assert result.code == "not_configured"
    client.assert_not_called()


def test_gemini_adapter_schema_timeout_and_request_boundary():
    client = MagicMock()
    client.models.generate_content.return_value.text = ready_response()
    with patch("google.genai.Client") as factory:
        factory.return_value.__enter__.return_value = client
        raw = GeminiInterpreter(api_key="test-key", model="test-model").generate("study", "quiet")
    assert Proposal.model_validate_json(raw).preset_id == "focus"
    options = factory.call_args.kwargs["http_options"]
    assert options.timeout == 20000
    assert options.retry_options.attempts == 1
    call = client.models.generate_content.call_args.kwargs
    assert call["model"] == "test-model"
    assert json.loads(call["contents"]) == {"listening_request": "study", "context": "quiet"}
    assert call["config"].response_mime_type == "application/json"
    assert call["config"].response_json_schema == Proposal.model_json_schema()
    assert '"listening_request":' not in call["config"].system_instruction


def test_sdk_exception_text_never_reaches_fallback():
    with patch("google.genai.Client", side_effect=RuntimeError("SECRET_KEY private request")):
        result = interpret_request("music", "", GeminiInterpreter(api_key="test-key"))
    assert result.code == "service_failure"
    assert "SECRET" not in result.message
    assert "private request" not in result.message


@pytest.mark.parametrize("values", [
    {"target_energy": 1.2}, {"target_energy": -0.1}, {"target_valence": float("nan")},
    {"target_danceability": float("inf")}, {"target_tempo_bpm": 221},
    {"target_tempo_bpm": 39}, {"target_energy": "0.5"}, {"target_energy": True},
    {"favorite_genre": "hyperpop"}, {"favorite_mood": "euphoric"},
    {"likes_acoustic": "false"}, {"surprise": 1},
])
def test_profile_validator_rejects_invalid_values(values):
    with pytest.raises(ValidationError):
        Preferences.model_validate(values)
    with pytest.raises(ValueError):
        confirmed_recommendations(values, [], confirmed=True)


def test_no_preference_is_omitted_including_acousticness():
    profile = Preferences()
    assert profile.scoring_values() == {}
    songs = load_songs(str(ROOT / "data" / "songs.csv"))
    results = confirmed_recommendations(profile.model_dump(), songs, confirmed=True, k=3)
    assert all(score == 0 for _, score, _ in results)
    assert [song["id"] for song, _, _ in results] == [1, 2, 3]


@pytest.mark.parametrize("k", [0, 11, -1, 1.5, True])
def test_invalid_top_k_cannot_cross_review_boundary(k):
    with pytest.raises(ValueError):
        confirmed_recommendations({}, [], confirmed=True, k=k)


def test_corrections_change_ranking_and_log_only_fixed_metadata(tmp_path):
    songs = load_songs(str(ROOT / "data" / "songs.csv"))
    log = EventLog(tmp_path / "events.jsonl")
    original = PRESETS["workout"].preferences
    revised = PRESETS["unwind"].preferences
    results = confirmed_recommendations(revised.model_dump(), songs, confirmed=True,
                                        original=original, events=log)
    assert results[0][0]["title"] == "Glasshouse Waltz"
    rows = [json.loads(line) for line in log.path.read_text().splitlines()]
    assert any(row["event"] == "confirmation" and row["corrected"] for row in rows)
    assert all(set(row) == {"timestamp", "event", "success", "corrected"} for row in rows)


def test_log_write_failure_does_not_stop_recommendations(tmp_path):
    log = EventLog(tmp_path)  # A directory cannot be appended to as a file.
    assert confirmed_recommendations({}, [], confirmed=True, events=log) == []
    assert log.write_failed


def test_all_presets_use_catalog_labels_and_produce_sorted_results():
    songs = load_songs(str(ROOT / "data" / "songs.csv"))
    for preset in PRESETS.values():
        values = preset.preferences.scoring_values()
        for key, field in [("favorite_genre", "genre"), ("favorite_mood", "mood")]:
            if key in values:
                assert values[key] in {song[field] for song in songs}
        results = confirmed_recommendations(values, songs, confirmed=True)
        assert len(results) == 5
        scores = [score for _, score, _ in results]
        assert scores == sorted(scores, reverse=True)
