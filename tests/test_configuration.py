import pytest

from src.configuration import project_key, read_local_settings, usable_key


def test_local_settings_reload_after_file_is_created_or_changed(tmp_path):
    path = tmp_path / "secrets.toml"
    assert read_local_settings(path) == {}
    path.write_text('GEMINI_API_KEY = "test-first"', encoding="utf-8-sig")
    assert read_local_settings(path)["GEMINI_API_KEY"] == "test-first"
    path.write_text('GEMINI_API_KEY = "test-second"', encoding="utf-8")
    assert read_local_settings(path)["GEMINI_API_KEY"] == "test-second"


def test_blank_environment_does_not_mask_saved_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "  ")
    assert project_key({"GEMINI_API_KEY": "test-local"}) == "test-local"
    monkeypatch.setenv("GEMINI_API_KEY", "test-env")
    assert project_key({"GEMINI_API_KEY": "test-local"}) == "test-env"


def test_invalid_settings_never_expose_file_content(tmp_path):
    path = tmp_path / "secrets.toml"
    path.write_text('GEMINI_API_KEY = "secret-test-value', encoding="utf-8")
    with pytest.raises(ValueError) as error:
        read_local_settings(path)
    assert "secret-test-value" not in str(error.value)


def test_placeholder_and_wrong_type_are_not_credentials():
    assert usable_key("YOUR_GOOGLE_AI_STUDIO_KEY") == ""
    assert usable_key(None) == ""
    assert usable_key(123) == ""
