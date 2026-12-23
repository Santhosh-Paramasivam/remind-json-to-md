from remind_json_to_md.remind_json_to_md import get_config
from pathlib import Path
import pytest


def test_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError) as e:
        get_config((tmp_path / "nonexistentfile").as_posix())

    assert "Config file not found" in str(e.value)


def test_invalid_json(tmp_path: Path):
    config_path = tmp_path / "test.json"
    config_path.touch()
    with open(config_path, "w") as tmp_file:
        tmp_file.write("{")

    with pytest.raises(ValueError) as e:
        get_config(config_path.as_posix())

    assert "Invalid JSON in config file" in str(e.value)


def test_missing_keys_in_config(tmp_path: Path):
    config_path = tmp_path / "test.json"
    config_path.touch()
    with open(config_path, "w") as tmp_file:
        tmp_file.write("{\"test\":\"test\"}")

    with pytest.raises(ValueError) as e:
        get_config(config_path.as_posix())
    assert "Missing option md_folder_path in config file" in str(e.value)


def test_happy_path(tmp_path: Path):
    config_path = tmp_path / "test.json"
    config_path.touch()
    with open(config_path, "w") as tmp_file:
        tmp_file.write("{\"md_folder_path\":\"test\"}")

    config_values = get_config(config_path.as_posix())
    assert "test" in config_values.as_posix()

