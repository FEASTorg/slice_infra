"""Tests for the reusable workflows. Run: python3 -m unittest discover tests"""

import os
import re
import unittest
from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
RUN = "${{ github.run_id }}"


def cache_steps() -> list[tuple[str, str, dict]]:
    """Every actions/cache step: (workflow, job, the step's `with`)."""
    found = []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for job_id, job in yaml.safe_load(path.read_text())["jobs"].items():
            for step in job.get("steps", []):
                if step.get("uses", "").startswith("actions/cache@"):
                    found.append((path.name, job_id, step["with"]))
    return found


class TestCaches(unittest.TestCase):
    def test_3d_model_caches_save_every_run(self):
        # actions/cache never overwrites a key: a fixed key saves once, and an empty first entry stays
        # empty for good (#89). Key each run, and restore the newest entry of the same prefix.
        steps = cache_steps()
        self.assertIn(("build-case.yml", "board-step"), {(wf, job) for wf, job, _ in steps})
        for wf, job, step in steps:
            with self.subTest(workflow=wf, job=job):
                key = step["key"]
                self.assertTrue(key.endswith(RUN), key)
                prefix = key.removesuffix(RUN)
                self.assertEqual(step["restore-keys"].split(), [prefix])
                self.assertFalse("cache_3d-v1".startswith(prefix), "would restore the empty cache_3d-v1 entry")

    def test_fab_keeps_no_3d_model_cache(self):
        # Fab's outputs are all 2D, so it downloads no model: a cache there only saves an empty entry.
        self.assertNotIn(("kibot-ci.yml", "Fab"), {(wf, job) for wf, job, _ in cache_steps()})
        self.assertNotIn("KIBOT_3D_MODELS", (WORKFLOWS / "kibot-ci.yml").read_text())


def run_steps() -> list[tuple[str, dict]]:
    """Every step with a `run`: (workflow, step)."""
    return [
        (path.name, step)
        for path in sorted(WORKFLOWS.glob("*.yml"))
        for job in yaml.safe_load(path.read_text())["jobs"].values()
        for step in job.get("steps", [])
        if "run" in step
    ]


class TestScripts(unittest.TestCase):
    def test_python_runs_on_locked_packages(self):
        for workflow, step in run_steps():
            with self.subTest(workflow=workflow, step=step.get("name")):
                if re.search(r"\bpip3? install\b|\buvx\b|--with\b", step["run"]):
                    # validate-manifest.yml keeps one fallback, for refs older than the lock.
                    self.assertEqual(step.get("if"), "steps.lock.outputs.present != 'true'")
                for command in re.findall(r"\buv (?:run|sync)\b.*", step["run"]):
                    self.assertIn(" --locked ", command + " ")

    def test_scripts_the_workflows_call_exist(self):
        root = WORKFLOWS.parent.parent
        called = {
            (command, script)
            for _, step in run_steps()
            for command, script in re.findall(r"(\S*)\s+_(?:bread-)?infra/(scripts/[\w./-]+)", " " + step["run"])
        }
        self.assertIn("scripts/retry.sh", {script for _, script in called})
        for command, script in called:
            with self.subTest(script=script):
                self.assertTrue((root / script).is_file())
                if "python" not in command:
                    self.assertTrue(os.access(root / script, os.X_OK), "called directly, so it must be executable")


if __name__ == "__main__":
    unittest.main()
