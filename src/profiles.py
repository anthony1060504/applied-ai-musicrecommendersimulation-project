"""Supported presets and server-side validation for reviewed preferences."""

from typing import Annotated, Literal, get_args

from pydantic import BaseModel, ConfigDict, Field

Genre = Literal[
    "pop", "lofi", "rock", "ambient", "jazz", "synthwave", "indie pop",
    "country", "reggae", "classical", "metal", "folk", "funk", "R&B", "blues",
]
Mood = Literal[
    "happy", "chill", "intense", "relaxed", "moody", "focused", "hopeful",
    "playful", "serene", "defiant", "nostalgic", "romantic", "melancholic",
]
UnitValue = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Tempo = Annotated[float, Field(ge=40, le=220, allow_inf_nan=False)]
PresetId = Literal["focus", "workout", "unwind", "upbeat", "reflective", "custom"]
GENRES = sorted(get_args(Genre))
MOODS = sorted(get_args(Mood))


class Preferences(BaseModel):
    """None means no preference, including for acousticness."""

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    favorite_genre: Genre | None = None
    favorite_mood: Mood | None = None
    target_energy: UnitValue | None = None
    likes_acoustic: bool | None = None
    target_tempo_bpm: Tempo | None = None
    target_valence: UnitValue | None = None
    target_danceability: UnitValue | None = None

    def scoring_values(self) -> dict:
        return self.model_dump(exclude_none=True)


class Preset(BaseModel):
    model_config = ConfigDict(frozen=True)
    name: str
    description: str
    preferences: Preferences


PRESETS: dict[str, Preset] = {
    "focus": Preset(
        name="Quiet focus", description="Low-energy lofi for concentrating.",
        preferences=Preferences(favorite_genre="lofi", favorite_mood="focused",
                                target_energy=0.4, target_tempo_bpm=80),
    ),
    "workout": Preset(
        name="Workout momentum", description="Intense, energetic, fast-paced music.",
        preferences=Preferences(favorite_mood="intense", target_energy=0.95,
                                target_tempo_bpm=155, target_danceability=0.8),
    ),
    "unwind": Preset(
        name="Acoustic unwind", description="Serene, slow, acoustic music.",
        preferences=Preferences(favorite_mood="serene", target_energy=0.2,
                                likes_acoustic=True, target_tempo_bpm=65),
    ),
    "upbeat": Preset(
        name="Feel-good pop", description="Happy, energetic, danceable pop.",
        preferences=Preferences(favorite_genre="pop", favorite_mood="happy",
                                target_energy=0.8, target_valence=0.85,
                                target_danceability=0.8),
    ),
    "reflective": Preset(
        name="Reflective blues", description="Melancholic blues at a slower pace.",
        preferences=Preferences(favorite_genre="blues", favorite_mood="melancholic",
                                target_energy=0.4, target_tempo_bpm=75),
    ),
    "custom": Preset(
        name="No preference / custom", description="Start with all preferences unset.",
        preferences=Preferences(),
    ),
}
