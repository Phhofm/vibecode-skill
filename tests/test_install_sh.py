"""Tests for install.sh --check — verifies installed skill version and
instruction-block presence per agent target.

Runs the real script via bash with a sandboxed HOME; no network, no agent
processes involved.
"""

import shutil

import os
import subprocess
from pathlib import Path

REPO = Path(__file__).parent.parent
INSTALL = REPO / "install.sh"

AGENT_ROOTS = (".kilo", ".claude", ".config/opencode", ".pi/agent", ".codex")

ALL_TARGETS = ("kilo", "claude", "opencode", "pi", "codex")

REPO_VERSION = (
    (REPO / "vibecode" / "SKILL.md").read_text().split("version: ")[1].splitlines()[0]
)


def run_script(home: Path, *args: str, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    env = {"HOME": str(home), "PATH": os.environ["PATH"]}
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        ["bash", str(INSTALL), *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def make_agent_dirs(home: Path) -> None:
    for root in AGENT_ROOTS:
        (home / root).mkdir(parents=True)


def test_check_passes_after_fresh_install(tmp_path: Path):
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    check = run_script(tmp_path, "--check")
    assert check.returncode == 0, check.stdout + check.stderr
    for name in ALL_TARGETS:
        assert name in check.stdout
    assert "block" in check.stdout
    assert REPO_VERSION in check.stdout  # installed version matches repo version


def test_codex_skills_land_in_agent_skills_standard_dir(tmp_path: Path):
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    assert (tmp_path / ".agents" / "skills" / "vibecode" / "SKILL.md").is_file()


def test_pi_instruction_block_lands_in_pi_agent_agents_md(tmp_path: Path):
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    instr = tmp_path / ".pi" / "agent" / "AGENTS.md"
    assert instr.is_file()
    assert "vibecode skill >>>" in instr.read_text()


def test_check_fails_when_skill_not_installed(tmp_path: Path):
    make_agent_dirs(tmp_path)
    check = run_script(tmp_path, "--check")
    assert check.returncode == 1, check.stdout + check.stderr


def test_check_fails_when_installed_version_is_stale(tmp_path: Path):
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    stale = tmp_path / ".kilo" / "skills" / "vibecode" / "SKILL.md"
    stale.write_text(stale.read_text().replace(f"version: {REPO_VERSION}", "version: 0.9"))
    check = run_script(tmp_path, "--check")
    assert check.returncode == 1, check.stdout + check.stderr


def test_check_fails_when_instruction_block_missing(tmp_path: Path):
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    instr = tmp_path / ".claude" / "CLAUDE.md"
    instr.write_text("unrelated content, no installer block")
    check = run_script(tmp_path, "--check")
    assert check.returncode == 1, check.stdout + check.stderr


def test_check_skips_agents_without_install_dir(tmp_path: Path):
    check = run_script(tmp_path, "--check")
    assert check.returncode == 0, check.stdout + check.stderr
    for name in ALL_TARGETS:
        assert f"{name}: agent not installed - skipped" in check.stdout


def test_check_fails_for_present_agent_with_missing_skill(tmp_path: Path):
    (tmp_path / ".kilo").mkdir()
    check = run_script(tmp_path, "--check")
    assert check.returncode == 1, check.stdout + check.stderr
    assert "kilo: skill missing" in check.stdout
    assert "claude: agent not installed - skipped" in check.stdout


def test_check_accepts_explicit_targets(tmp_path: Path):
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    check = run_script(tmp_path, "--check", "kilo")
    assert check.returncode == 0, check.stdout + check.stderr
    assert "kilo" in check.stdout and "opencode" not in check.stdout


LOG_POINTER = "Read its progress/decision log"


def test_instruction_block_carries_log_pointer_and_refreshes_on_reinstall(tmp_path: Path):
    """Fresh install writes the log-pointer line; re-install over a stale block
    (e.g. from an older installer version) must refresh it, not skip."""
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path).returncode == 0
    instr = tmp_path / ".kilo" / "AGENTS.md"
    assert LOG_POINTER in instr.read_text()
    instr.write_text(instr.read_text().replace(LOG_POINTER, "OLD-BLOCK-LINE"))
    assert run_script(tmp_path).returncode == 0
    assert LOG_POINTER in instr.read_text()


def test_friendly_error_when_required_tool_missing(tmp_path: Path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    make_agent_dirs(tmp_path)
    for tool in ("grep", "cp", "rm", "mkdir", "dirname"):
        resolved = shutil.which(tool)
        assert resolved is not None, f"{tool} missing from PATH"
        (bin_dir / tool).symlink_to(resolved)
    env = {"HOME": str(tmp_path), "PATH": str(bin_dir)}
    bash = shutil.which("bash")
    assert bash is not None
    result = subprocess.run(
        [bash, str(INSTALL)], env=env, capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert "missing required tool" in result.stdout
    assert "WSL or Git Bash" in result.stdout


# --- version stamp (v2.14) ------------------------------------------------------


def test_instruction_block_carries_version_stamp(tmp_path: Path):
    """The block version line is the mechanical staleness detector: a
    session-start snapshot of the skill cannot announce its own age, but
    the block (refreshed by every ./install.sh run) can — a mismatch
    between the block's version and a loaded skill copy's self-report
    makes the stale copy visible in the same session."""
    make_agent_dirs(tmp_path)
    assert run_script(tmp_path, "kilo").returncode == 0
    agents_md = (tmp_path / ".kilo" / "AGENTS.md").read_text()
    assert f"vibecode skill: v{REPO_VERSION}" in agents_md


def test_check_fails_when_block_version_is_stale(tmp_path: Path):
    import re

    make_agent_dirs(tmp_path)
    assert run_script(tmp_path, "kilo").returncode == 0
    agents_md_path = tmp_path / ".kilo" / "AGENTS.md"
    text = agents_md_path.read_text()
    # Simulate an older installer's block: rewrite the version line.
    stale = re.sub(r"vibecode skill: v[\d.]+", "vibecode skill: v0.1.0", text)
    agents_md_path.write_text(stale)

    check = run_script(tmp_path, "--check", "kilo")

    assert check.returncode == 1, check.stdout + check.stderr
    assert "block" in (check.stdout + check.stderr).lower()
    assert "stale" in (check.stdout + check.stderr).lower()

# --- path probing (the laptop failure mode: kilo lives at
# ~/.config/kilo on real machines while ~/.kilo is the legacy default) ---


def test_kilo_probe_prefers_existing_skills_dir(tmp_path: Path):
    """Both locations exist: the one with an installed skills dir wins —
    an empty legacy dir must not shadow a real install."""
    (tmp_path / ".kilo").mkdir()
    real = tmp_path / ".config" / "kilo" / "skills" / "vibecode"
    real.mkdir(parents=True)
    (real / "SKILL.md").write_text("name: vibecode\n")

    assert run_script(tmp_path, "kilo").returncode == 0
    assert (tmp_path / ".config" / "kilo" / "skills" / "vibecode" / "SKILL.md").exists()
    assert not (tmp_path / ".kilo" / "skills" / "vibecode" / "SKILL.md").exists(), (
        "the empty legacy dir must not receive the install"
    )


def test_kilo_probe_falls_back_to_legacy_when_only_legacy_exists(tmp_path: Path):
    (tmp_path / ".kilo").mkdir()
    assert run_script(tmp_path, "kilo").returncode == 0
    assert (tmp_path / ".kilo" / "skills" / "vibecode" / "SKILL.md").exists()
    assert not (tmp_path / ".config" / "kilo").exists(), "no second location invented"


def test_kilo_probe_fresh_setup_creates_legacy_default(tmp_path: Path):
    assert run_script(tmp_path, "kilo").returncode == 0
    assert (tmp_path / ".kilo" / "skills" / "vibecode" / "SKILL.md").exists()


def test_kilo_dir_env_override_wins(tmp_path: Path):
    override = tmp_path / "custom" / "kilo"
    assert run_script(tmp_path, "kilo", env_extra={"KILO_DIR": str(override)}).returncode == 0
    assert (override / "skills" / "vibecode" / "SKILL.md").exists()
    assert not (tmp_path / ".kilo" / "skills").exists(), "the override beats the default"


def test_check_reports_probed_location(tmp_path: Path):
    (tmp_path / ".config" / "kilo").mkdir(parents=True)
    check = run_script(tmp_path, "--check", "kilo")
    assert check.returncode == 1, check.stdout + check.stderr  # nothing installed yet
    assert ".config/kilo" in check.stdout, "the check reports the probed location"
