"""Validate the small YAML checklist used for manual Retell setup."""
from __future__ import annotations

from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "agent-config" / "agent_settings.yaml"


def validate_config(path: Path = CONFIG_PATH) -> List[str]:
    """Return human-readable errors without changing the configuration file."""
    try:
        import yaml
    except ImportError:
        return ["PyYAML is required for YAML validation; install requirements.txt"]

    try:
        with path.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError) as exc:
        return [f"cannot parse {path}: {exc}"]

    errors: List[str] = []
    if not isinstance(data, dict):
        return ["agent_settings.yaml must contain a mapping"]

    agent = data.get("agent")
    if not isinstance(agent, dict):
        errors.append("agent_settings.yaml: missing mapping 'agent'")
        return errors

    for key in ("name", "languages", "system_prompt_source", "knowledge_base_source", "variables"):
        if key not in agent:
            errors.append(f"agent_settings.yaml: missing agent.{key}")

    languages = agent.get("languages")
    if not isinstance(languages, list) or not {"English", "Hindi"}.issubset(languages):
        errors.append("agent_settings.yaml: agent.languages must include English and Hindi")

    variables = agent.get("variables")
    if not isinstance(variables, dict) or not isinstance(variables.get("required"), list):
        errors.append("agent_settings.yaml: agent.variables.required must be a list")

    budget = data.get("budget")
    if not isinstance(budget, dict) or budget.get("rupees") != 0:
        errors.append("agent_settings.yaml: budget.rupees must be 0 for this assignment")
    if isinstance(budget, dict) and budget.get("recharge") != "never":
        errors.append("agent_settings.yaml: budget.recharge must be 'never'")

    return errors
