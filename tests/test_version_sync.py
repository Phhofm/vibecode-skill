"""Version-sync guard: the README badge must match the SKILL.md version.

Prevents the drift the v1.7 handoff called out (badge lagging the skill).
"""

from pathlib import Path

REPO = Path(__file__).parent.parent


def test_readme_badge_matches_skill_version():
    skill = (REPO / "vibecode" / "SKILL.md").read_text()
    version = skill.split("version: ")[1].splitlines()[0]
    readme = (REPO / "README.md").read_text()
    assert f"version-{version}-blue" in readme


def test_phips_label_rule_present():
    skill = (REPO / "vibecode" / "SKILL.md").read_text()
    assert "The label stays `Phips:` in any language" in skill
    deep = (REPO / "vibecode" / "references" / "phips-deep.md").read_text()
    assert "Phips:" in deep and "language" in deep.lower()
