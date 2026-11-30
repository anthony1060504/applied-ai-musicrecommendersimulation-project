from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.interpreter import Interpretation, Proposal
from src.workflow import ROOT


def app():
    return AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=15).run()


def test_manual_flow_requires_confirmation_and_edits_clear_results():
    at = app()
    assert not at.exception
    at.button("manual").click().run()
    at.selectbox("preset_id").select("unwind").run()
    at.button("recommend").click().run()
    assert at.error
    assert at.session_state.results is None
    at.checkbox("confirmed").check().run()
    at.button("recommend").click().run()
    assert not at.exception
    assert at.session_state.results[0][0]["title"] == "Glasshouse Waltz"
    at.number_input("pref_target_energy").set_value(0.9).run()
    assert at.session_state.results is None
    assert not at.checkbox("confirmed").value


def test_ai_proposal_can_be_replaced_and_new_request_resets_review():
    proposal = Proposal(
        status="ready", preset_id="focus", explanation="Quiet lofi fits studying.",
        stated_preferences=["Quiet lofi"], inferred_preferences=["Tempo uses the preset default."],
    )
    with patch("src.interpreter.GeminiInterpreter.generate", return_value=proposal.model_dump_json()) as generate:
        at = app()
        at.text_area("request").set_value("Quiet lofi for studying").run()
        at.button("suggest").click().run()
        assert not at.exception
        assert at.selectbox("preset_id").value == "focus"
        assert at.session_state.results is None
        at.selectbox("preset_id").select("upbeat").run()
        at.selectbox("pref_likes_acoustic").select(None).run()
        at.checkbox("confirmed").check().run()
        at.button("recommend").click().run()
        assert at.session_state.results[0][0]["title"] == "Sunrise City"
        assert generate.call_count == 1  # Widget reruns must not call the API again.
        at.text_area("request").set_value("Different request").run()
        assert not at.session_state.review_open
        assert at.session_state.results is None
        assert not at.exception


def test_failure_falls_back_without_exposing_raw_response():
    with patch("src.interpreter.interpret_request", return_value=Interpretation(None, "service_failure")):
        at = app()
        at.text_area("request").set_value("music").run()
        at.button("suggest").click().run()
    assert at.warning
    assert at.selectbox("preset_id").value == "custom"
    assert not at.checkbox("confirmed").value
    at.checkbox("confirmed").check().run()
    at.button("recommend").click().run()
    assert not at.exception
    assert all(score == 0 for _, score, _ in at.session_state.results)


def test_saved_key_clears_stale_missing_key_message_without_network_call():
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=15)
    at.session_state["interpretation"] = Interpretation(None, "not_configured")
    with patch("src.configuration.read_local_settings", return_value={"GEMINI_API_KEY": "test-local"}), \
         patch("src.interpreter.GeminiInterpreter.generate") as generate:
        at.run()
    assert not at.exception
    assert at.session_state.interpretation is None
    assert any("Gemini key loaded locally" in caption.value for caption in at.caption)
    generate.assert_not_called()
