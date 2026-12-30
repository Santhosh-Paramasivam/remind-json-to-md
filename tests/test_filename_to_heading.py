from remind_json_to_md.remind_json_to_md import filename_to_heading
import pytest

@pytest.mark.parametrize("test_string,expected", [('test.rem','TEST'), ('test', 'TEST'), ('','') ,('test.abc','TEST'), ('test_abc.abc', 'TEST_ABC')])
def test_filename_to_heading(test_string, expected):
    assert expected == filename_to_heading(test_string)

