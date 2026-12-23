from remind_json_to_md.remind_json_to_md import get_md_file_path
from pathlib import Path
from tempfile import TemporaryDirectory
import pytest

from datetime import datetime

def test_correct_file_name(tmp_path: Path):
    assert str(datetime.now().date()) in str(get_md_file_path(tmp_path))

def test_missing_folder(tmp_path: Path):
    with pytest.raises(FileNotFoundError) as e:
        get_md_file_path(tmp_path / "nonexistentfolder")

    assert "Directory not found" in str(e.value)



