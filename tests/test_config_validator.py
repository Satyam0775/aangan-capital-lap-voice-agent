from pathlib import Path

from src.config_validator import validate_config


def test_agent_settings_yaml_is_valid():
    assert validate_config() == []


def test_config_validator_reports_bad_budget(tmp_path):
    path = tmp_path / "agent_settings.yaml"
    path.write_text("agent:\n  name: demo\nbudget:\n  rupees: 1\n  recharge: never\n", encoding="utf-8")
    errors = validate_config(path)
    assert any("languages" in error for error in errors)
    assert any("budget.rupees" in error for error in errors)
