"""Run with: python -m streamlit run streamlit_app.py."""

import os

import streamlit as st

from src.configuration import project_key, read_local_settings, usable_key
from src.interpreter import DEFAULT_MODEL, GeminiInterpreter, interpret_request
from src.profiles import GENRES, MOODS, PRESETS
from src.recommender import load_songs
from src.workflow import ROOT, EventLog, confirmed_recommendations


@st.cache_data
def catalog() -> list[dict]:
    return load_songs(str(ROOT / "data" / "songs.csv"))


def clear_results() -> None:
    st.session_state.results = None


def invalidate_confirmation() -> None:
    st.session_state.confirmed = False
    clear_results()


def reset_request() -> None:
    invalidate_confirmation()
    st.session_state.interpretation = None
    st.session_state.review_open = False


def apply_preset() -> None:
    selected = st.session_state.preset_id
    if selected not in PRESETS:
        selected = "custom"
        st.session_state.preset_id = selected
    for field, value in PRESETS[selected].preferences.model_dump().items():
        st.session_state[f"pref_{field}"] = value
    invalidate_confirmation()


def open_review(preset_id: str) -> None:
    st.session_state.preset_id = preset_id
    st.session_state.review_open = True
    apply_preset()


st.set_page_config(page_title="RythmResonator", page_icon=":material/music_note:", layout="centered")
for key, value in {
    "interpretation": None, "review_open": False, "results": None,
    "confirmed": False, "original_profile": None,
}.items():
    st.session_state.setdefault(key, value)

st.title("Music for your moment")
st.caption("RythmResonator · Describe it. Review it. Find your next track.")
st.markdown("Turn a listening idea into a profile you control, then explore songs with clear reasons for each match.")

with st.sidebar:
    st.header("About this demo")
    st.markdown("18 catalog tracks · 5 listening presets · editable preferences")
    st.caption("Gemini proposes settings. You confirm them. A fixed scoring rule ranks the songs.")
    st.caption("AI suggestions can be mistaken. Scores measure feature matches, not your likelihood of enjoying a song.")
    logging_enabled = st.toggle("Save minimal event records locally", value=False, key="logging")
    st.caption("Records contain timestamps, validation outcomes and correction flags—not requests or AI text.")

events = EventLog(ROOT / "logs" / "events.jsonl" if logging_enabled else None)
st.subheader("1. Describe your listening moment")
st.text_area("What would you like to listen to?", key="request", max_chars=2000,
             placeholder="Quiet lofi to help me focus while studying", on_change=reset_request)
st.text_input("Optional context", key="context", max_chars=1000,
              placeholder="For example: winding down after a busy day", on_change=reset_request)
st.caption("Selecting ‘Suggest a profile’ sends these two fields to Google's Gemini API. Avoid personal or sensitive details. Manual selection sends nothing.")

try:
    local_settings = read_local_settings()
except ValueError as exc:
    local_settings = {}
    st.error(str(exc))
api_key = project_key(local_settings)
model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
model = local_settings.get("GEMINI_MODEL", model)
# Retain support for deployment-managed Streamlit secrets. Project-local settings
# above are re-read each run and do not depend on the terminal's working folder.
if not api_key:
    try:
        api_key = usable_key(st.secrets.get("GEMINI_API_KEY", ""))
        model = st.secrets.get("GEMINI_MODEL", model)
    except FileNotFoundError:
        pass

if api_key:
    st.caption("Gemini key loaded locally. Authentication is checked when you request a suggestion.")
    previous = st.session_state.interpretation
    if previous is not None and previous.code == "not_configured":
        st.session_state.interpretation = None
else:
    st.info("AI suggestions need a locally configured Gemini key. You can use manual selection now.")

with st.container(horizontal=True):
    suggest = st.button("Suggest a profile", key="suggest", type="primary")
    manual = st.button("Choose manually", key="manual")

if suggest:
    with st.spinner("Interpreting your listening request…"):
        result = interpret_request(st.session_state.request, st.session_state.context,
                                   GeminiInterpreter(api_key=api_key, model=model))
    st.session_state.interpretation = result
    events.record("interpretation", success=result.ready)
    if not result.ready:
        events.record("fallback", success=True)
    selected = result.proposal.preset_id if result.ready and result.proposal else "custom"
    st.session_state.original_profile = PRESETS[selected or "custom"].preferences if result.ready else None
    open_review(selected or "custom")

if manual:
    st.session_state.interpretation = None
    st.session_state.original_profile = None
    open_review("custom")

result = st.session_state.interpretation
if result is not None:
    if result.ready:
        st.success(result.message)
        proposal = result.proposal
        st.text(proposal.explanation)
        st.markdown("**What the AI identified as stated**")
        for statement in proposal.stated_preferences:
            st.text(f"• {statement}")
        st.markdown("**What the AI inferred**")
        for inference in proposal.inferred_preferences:
            st.text(f"• {inference}")
        if not proposal.inferred_preferences:
            st.caption("No additional inferences reported by the AI.")
    else:
        st.warning(result.message)

if st.session_state.review_open:
    st.subheader("2. Review and adjust")
    st.selectbox("Starting preset", options=list(PRESETS), key="preset_id",
                 format_func=lambda key: PRESETS[key].name, on_change=apply_preset)
    st.caption("Preset numbers are defaults, not exact facts extracted from your request. Clear any numeric field to choose No preference.")
    values = {}
    for field, label, options in [
        ("favorite_genre", "Genre", GENRES), ("favorite_mood", "Mood", MOODS),
    ]:
        values[field] = st.selectbox(
            label, [None, *options], key=f"pref_{field}",
            format_func=lambda value: "No preference" if value is None else value,
            on_change=invalidate_confirmation,
        )
    values["likes_acoustic"] = st.selectbox(
        "Acoustic preference", [None, True, False], key="pref_likes_acoustic",
        format_func=lambda value: {None: "No preference", True: "More acoustic", False: "Less acoustic"}[value],
        on_change=invalidate_confirmation,
    )
    for field, label in [
        ("target_energy", "Energy"), ("target_valence", "Valence (low to positive mood)"),
        ("target_danceability", "Danceability"), ("target_tempo_bpm", "Tempo (BPM)"),
    ]:
        tempo = field == "target_tempo_bpm"
        values[field] = st.number_input(
            label, min_value=40.0 if tempo else 0.0, max_value=220.0 if tempo else 1.0,
            value=None, step=1.0 if tempo else 0.05, placeholder="No preference",
            key=f"pref_{field}", on_change=invalidate_confirmation,
        )
    k = st.number_input("Number of recommendations", min_value=1, max_value=10,
                        value=5, step=1, key="top_k", on_change=invalidate_confirmation)
    if all(value is None for value in values.values()):
        st.info("With no preferences, all scores are zero and tracks follow catalog order.")
    st.checkbox("I reviewed these settings and confirm my preferences", key="confirmed",
                on_change=clear_results)
    if st.button("Find my songs", type="primary", key="recommend"):
        try:
            st.session_state.results = confirmed_recommendations(
                values, catalog(), confirmed=st.session_state.confirmed, k=k,
                original=st.session_state.original_profile, events=events,
            )
        except ValueError as exc:
            st.error(str(exc))
        except (OSError, KeyError):
            st.error("The song catalog could not be loaded. Check the local data file.")

if st.session_state.results is not None:
    st.subheader("3. Your recommendations")
    st.caption("Scores are feature-match totals. Displayed contributions are rounded.")
    for rank, (song, score, explanation) in enumerate(st.session_state.results, start=1):
        with st.container(border=True):
            st.subheader(f"{rank}. {song['title']}")
            st.caption(f"{song['artist']} · {song['genre']} · {song['mood']} · Score {score:.2f}")
            st.text(explanation)

if events.write_failed:
    st.warning("Local event records could not be saved. Recommendations remain available.")
