"""Smoke and invariant tests for the Personal layer-2 project template."""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TEMPLATE_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = TEMPLATE_ROOT / ".scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from lib import policy  # noqa: E402


def _load_module(name: str, path: Path):
    """Load a Python module directly from ``path`` without mutating ``sys.path``."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PersonalTemplateSmokeTests(unittest.TestCase):
    """Validate Personal/Template domain invariants, policy, and CI gates."""

    def test_policy_shebang_accepts_openrc_and_rejects_nonportable(self) -> None:
        cases = (
            ("svc.sh", "#!/sbin/openrc-run\ndepend() { need net; }\n", True),
            ("tool.sh", "#!/usr/bin/env sh\nset -eu\n", True),
            ("probe.lua", "#!/usr/libexec/flua\nprint('ok')\n", True),
            ("bad_bash.sh", "#!/bin/bash\necho hi\n", False),
            ("bad_sh.sh", "#!/bin/sh\necho hi\n", False),
            ("bad_prefix.sh", "#!/sbin/openrc-runner\necho hi\n", False),
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old_cwd = os.getcwd()
            try:
                os.chdir(root)
                for fname, body, expected_ok in cases:
                    with self.subTest(file=fname, expected_ok=expected_ok):
                        (root / fname).write_text(body, encoding="utf-8", newline="\n")
                        res = policy.audit_static_policy([fname], {}, {fname})
                        if expected_ok:
                            self.assertEqual(res["shebang"], [])
                        else:
                            self.assertEqual(len(res["shebang"]), 1)
                            self.assertIn(fname, res["shebang"][0])
            finally:
                os.chdir(old_cwd)

    def test_readme_and_todo_preserve_placeholders(self) -> None:
        readme = (TEMPLATE_ROOT / "README.md").read_text(encoding="utf-8")
        todo_lines = (TEMPLATE_ROOT / "TODO.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("{{PROJECT_NAME}}", readme)
        self.assertIn("{{PROJECT_DESCRIPTION}}", readme)
        self.assertEqual(len(todo_lines), 3)
        self.assertIn("{{PROJECT_NAME}}", todo_lines[0])
        self.assertEqual(todo_lines[1], "")
        self.assertTrue(todo_lines[2].startswith("> **Status:**"))

    def test_init_sh_is_portable_without_sed_inplace(self) -> None:
        init_path = TEMPLATE_ROOT / "init.sh"
        raw = init_path.read_bytes()
        self.assertNotIn(b"\r\n", raw)
        content = raw.decode("utf-8")
        lines = content.splitlines()
        self.assertEqual(lines[0], "#!/usr/bin/env sh")
        self.assertIn("set -eu", lines)
        self.assertIsNone(re.search(r"\bsed\s+-i\b", content))

    def test_personal_domain_rule_meets_skills_audit(self) -> None:
        rule_path = TEMPLATE_ROOT / ".agents" / "rules" / "personal-domain.md"
        self.assertTrue(rule_path.is_file())
        raw = rule_path.read_bytes()
        self.assertNotIn(b"\r\n", raw)
        text = raw.decode("utf-8")
        line_count = len(text.splitlines())
        self.assertGreaterEqual(line_count, 30)
        self.assertLessEqual(line_count, 60)

        audit_skills = _load_module("_personal_audit_skills", SCRIPTS_DIR / "audit" / "skills.py")
        present, fm, body, fm_err = audit_skills.parse_frontmatter(text)
        self.assertTrue(present)
        self.assertIsNone(fm_err)
        self.assertIsInstance(fm, dict)
        for key in ("description", "globs", "always_on"):
            self.assertIn(key, fm)
        self.assertFalse(audit_skills.has_octal_in_code(text))
        self.assertFalse(audit_skills.has_latex_in_prose(body))

    def test_agents_md_preserves_personal_local_block(self) -> None:
        agents = (TEMPLATE_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("<!-- template:sync:local:start repo -->", agents)
        self.assertIn("<!-- template:sync:local:end repo -->", agents)
        self.assertIn("Personal Hub", agents)

    def test_audit_ci_is_fail_closed_without_pyyaml_in_ci(self) -> None:
        ci_script = SCRIPTS_DIR / "audit" / "ci.py"
        probe = (
            "import runpy, sys\n"
            "class _BlockYaml:\n"
            "    def find_spec(self, fullname, path, target=None):\n"
            "        if fullname == 'yaml' or fullname.startswith('yaml.'):\n"
            "            raise ModuleNotFoundError('yaml blocked')\n"
            "        return None\n"
            "sys.meta_path.insert(0, _BlockYaml())\n"
            "sys.argv = [sys.argv[1], '--root', sys.argv[2]]\n"
            "runpy.run_path(sys.argv[0], run_name='__main__')\n"
        )
        env = dict(os.environ)
        env["CI"] = "1"
        env["PYTHONUTF8"] = "1"
        res = subprocess.run(
            [sys.executable, "-B", "-c", probe, str(ci_script), str(TEMPLATE_ROOT)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("PyYAML", res.stderr)

    def test_ci_workflow_bootstraps_python3_yaml(self) -> None:
        ci_yml = (TEMPLATE_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("python3-yaml", ci_yml)
        self.assertIn("python3 -B .scripts/audit/all.py", ci_yml)


if __name__ == "__main__":
    unittest.main()
