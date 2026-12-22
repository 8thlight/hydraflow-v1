"""The image pipeline moved from the T-rav namespace to 8thlight.

The old packages are being deleted, so a surviving reference is a broken pull.
The new packages are private, so a job that inspects the base image without
credentials would skip its build and smoke test while staying green.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parents[2]
_OLD_NAMESPACE = "ghcr.io/" + "t-rav/"
_WORKFLOWS = _ROOT / ".github" / "workflows"


def test_no_tracked_file_references_the_old_namespace() -> None:
    result = subprocess.run(
        ["git", "grep", "-nIiF", _OLD_NAMESPACE],
        cwd=_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    # git grep: 0 = matches, 1 = none, anything else = it could not look.
    assert result.returncode == 1, result.stdout or result.stderr


def test_image_builds_can_read_the_private_base() -> None:
    for name in ("build-factory-image.yml", "build-agent-image.yml"):
        job = yaml.safe_load((_WORKFLOWS / name).read_text())["jobs"]["build"]
        uses = [step.get("uses", "") for step in job["steps"]]

        assert job["permissions"]["packages"] == "read", name
        assert any(u.startswith("docker/login-action@") for u in uses), name
