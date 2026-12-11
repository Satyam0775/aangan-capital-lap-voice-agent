import json

from src.cli import _load_answers


def test_cli_loads_inline_json():
    assert _load_answers('{"property_type":"agricultural"}') == {"property_type": "agricultural"}


def test_cli_loads_json_from_file(tmp_path):
    path = tmp_path / "answers.json"
    path.write_text(json.dumps({"property_type": "commercial"}), encoding="utf-8")
    assert _load_answers("@" + str(path)) == {"property_type": "commercial"}


def test_cli_rejects_non_object_json():
    try:
        _load_answers("[]")
    except ValueError as exc:
        assert "must be an object" in str(exc)
    else:
        raise AssertionError("expected ValueError")
