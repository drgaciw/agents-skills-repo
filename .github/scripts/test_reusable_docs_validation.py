"""Offline conformance fixtures; never invoked by a pull request workflow."""

import os
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/reusable-docs-validation.yml"
MATCH = re.search(r"<<'PY'\n(.*?)\n          PY(?:\n|$)", WORKFLOW.read_text(encoding="utf-8"), re.S)
if MATCH is None:
    raise RuntimeError("Cannot identify embedded validator")
VALIDATOR = textwrap.dedent(MATCH.group(1))
BOOTSTRAP = "# Base docs\n"
SKILL = "---\nname: sample\ndescription: Read-only project helper\n---\n# Use it\n"
AGENT = "---\nname: sample\ndescription: Read-only project helper\n---\n# Review\n"
NORMAL = "ordinary code review path"
DOCS = "docs-only paths"
PURE_GIT = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)


def fake_repo(workdir, writes, index_link=False):
    def git(*args, data=None):
        return subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            cwd=workdir, input=data, env=PURE_GIT, check=True, capture_output=True,
        ).stdout.decode().strip()

    def write(key, value):
        target = workdir / key
        if value is None:
            target.unlink()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(value.encode() if isinstance(value, str) else value)

    git("init", "--initial-branch=main", "-q")
    write("README.md", BOOTSTRAP)
    write("docs/moved.md", BOOTSTRAP)
    git("add", "README.md", "docs/moved.md")
    git("commit", "-qm", "base")
    base = git("rev-parse", "HEAD")
    git("checkout", "-qb", "candidate")
    for path, value in writes.items():
        write(path, value)
        git("add", "--", path)
    if index_link:
        blob = git("hash-object", "-w", "--stdin", data=b"README.md")
        git("update-index", "--add", "--cacheinfo", f"120000,{blob},docs/link.md")
    git("commit", "--allow-empty", "-qm", "candidate")
    head = git("rev-parse", "HEAD")
    git("checkout", "-q", "main")
    git("merge", "--no-ff", "-m", "PR preview", head)
    return dict(EVENT_NAME="pull_request", BASE_SHA=base, HEAD_SHA=head,
                MERGE_SHA=git("rev-parse", "HEAD"), DOCS_PATHS="README.md\ndocs/",
                SKILL_PATHS=".agents/skills/", AGENT_PATHS="team/agents/")


CASES = [
    ("markdown", {"docs/with space.md": "# Title\n"}, {}, DOCS, True, 1),
    ("matched nested skill", {".agents/skills/sample/SKILL.md": SKILL}, {}, DOCS, True, 1),
    ("skill reference markdown", {".agents/skills/sample/references/a.md": "# Reference\n"}, {}, DOCS, True, 1),
    ("exact agent", {"team/agents/reviewer.md": AGENT}, {"AGENT_PATHS": "team/agents/reviewer.md"}, DOCS, True, 1),
    ("agent readme", {"team/agents/README.md": "# Readme\n"}, {}, DOCS, True, 1),
    ("mixed", {"docs/guide.md": "# Guide\n", "src/app.txt": "code\n"}, {}, NORMAL, True, 1),
    ("deleted", {"docs/moved.md": None}, {}, NORMAL, True, 0),
    ("renamed", {"docs/moved.md": None, "docs/new.md": BOOTSTRAP}, {}, NORMAL, True, 1),
    ("empty PR", {}, {}, NORMAL, True, 0),
    ("binary extension", {"docs/file.png": b"\x00"}, {}, NORMAL, True, 0),
    ("invalid utf8", {"docs/file.md": b"\x81"}, {}, "not UTF-8", False, None),
    ("nul text", {"docs/file.md": b"# doc\0\n"}, {}, "empty or binary", False, None),
    ("conflict markers", {"docs/file.md": "# Intro\n<<<<<<< HEAD\nold\n>>>>>>> other\n"}, {}, "conflict marker", False, None),
    ("blank markdown", {"docs/file.md": " \n"}, {}, "empty or binary", False, None),
    ("oversize", {"docs/file.md": "#" * 2_097_153}, {}, "document exceeds", False, None),
    ("malformed yaml", {"team/agents/sample.md": "---\nname: [x\n---\n# Guide\n"}, {}, "malformed YAML", False, None),
    ("missing field", {"team/agents/sample.md": "---\nname: sample\n---\n# Guide\n"}, {}, "missing name or description", False, None),
    ("duplicate top key", {"team/agents/sample.md": AGENT.replace("name: sample", "name: sample\nname: another")}, {}, "duplicate key", False, None),
    ("type error", {"team/agents/sample.md": AGENT.replace("name: sample", "name: 42")}, {}, "must be nonempty strings", False, None),
    ("skill directory mismatch", {".agents/skills/other/SKILL.md": SKILL}, {}, "differs from directory", False, None),
    ("workflow constrained", {".github/experiment.md": "# workflow docs\n"}, {"DOCS_PATHS": ".github/"}, NORMAL, True, 0),
    ("instructions constrained", {"docs/AGENTS.md": "# Instructions\n"}, {}, NORMAL, True, 0),
    ("literal path only", {"docs/file.md": "# Guide\n"}, {"DOCS_PATHS": "docs/*"}, "expected a literal relative directory", False, None),
    ("relative path only", {"docs/file.md": "# Guide\n"}, {"DOCS_PATHS": "../docs/"}, "expected a literal relative directory", False, None),
    ("ambiguous classification", {".agents/skills/sample/SKILL.md": SKILL},
     {"AGENT_PATHS": ".agents/skills/"}, "path policies overlap", False, None),
    ("privileged caller", {"docs/file.md": "# Guide\n"}, {"EVENT_NAME": "pull_request_target"}, "requires a pull_request caller", False, None),
    ("invalid SHA", {"docs/file.md": "# Guide\n"}, {"BASE_SHA": "main"}, "missing trusted full PR SHAs", False, None),
    ("merge SHA mismatch", {"docs/file.md": "# Guide\n"}, {"MERGE_SHA": "f" * 40}, "checkout does not match", False, None),
    ("parent SHA mismatch", {"docs/file.md": "# Guide\n"}, {"HEAD_SHA": "e" * 40}, "parents do not match", False, None),
    ("non-regular link", {}, {}, NORMAL, True, 0),
]


def exercise():
    with tempfile.TemporaryDirectory(prefix="reusable-docs-conformance-") as temp:
        fixture = Path(temp).resolve()
        for i, (name, writes, overrides, signal, want_ok, count) in enumerate(CASES):
            repo = fixture / str(i)
            repo.mkdir()
            env = dict(PURE_GIT, **fake_repo(repo, writes, index_link=name == "non-regular link"))
            env.update(overrides)
            actual = subprocess.run(
                [sys.executable, "-I", "-c", VALIDATOR], cwd=repo, env=env,
                text=True, encoding="utf-8", capture_output=True,
            )
            observed = actual.stdout + actual.stderr
            if (actual.returncode == 0) != want_ok or signal not in observed:
                raise AssertionError(f"{name}: expected {want_ok}: {signal}; got {observed}")
            if count is not None and f"Checked {count} document(s)" not in observed:
                raise AssertionError(f"{name}: wrong checked count: {observed}")
            print("PASS", name)
    print(f"{len(CASES)} deterministic Git fixture cases passed")


if __name__ == "__main__":
    exercise()
