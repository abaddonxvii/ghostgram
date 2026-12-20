"""Run python3 -IB tools/check_context.py at the repository root, offline."""
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
import time
from urllib.parse import unquote

DOCS_ONLY = False
DOCS = Path("docs/ai")
CONTEXT = DOCS / "PROJECT_CONTEXT.json"
REQUIRED = {
    "AI_START_HERE.md", "AI_BOOTSTRAP_PROMPT.md", "AI_CURRENT_TASKS.md",
    "AI_MEMORY.md", "AI_SESSION_HANDOFF.md", "AI_WORKFLOWS.md",
    "CONTEXT_GUIDE.md", "DECISION_LOG.md",
}
LINK = re.compile(r'\]\(\s*(?:<([^>\n]+)>|((?:[^\s()]|\([^()]*\))+))'
                  r'''(?:\s+["'][^\n]*?["'])?\s*\)|^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)''',
                  re.MULTILINE)


def git(*args):
    return subprocess.run(
        ["git", "--literal-pathspecs", *args], stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, env=dict(os.environ, GIT_NO_LAZY_FETCH="1",
                                          GIT_ALLOW_PROTOCOL=""),
        timeout=30, check=True,
    ).stdout.strip()


def read_doc(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path}: missing or not a regular file")
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"{path}: empty file")
    return text


def context():
    data = json.loads(read_doc(CONTEXT))
    if not isinstance(data, dict):
        raise ValueError("expected an object")
    for key in ("schema_version", "project.name", "snapshot.source_commit"):
        value = data
        for part in key.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"missing or invalid {key}")
    sha = data["snapshot"]["source_commit"]
    if not re.fullmatch(r"[a-fA-F0-9]{40}(?:[a-fA-F0-9]{24})?", sha):
        raise ValueError("invalid snapshot.source_commit")
    return data["project"]["name"], sha


def links(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = None
            continue
        if fence:
            continue
        for match in LINK.finditer(re.sub(r"(`+).*?\1", "", line)):
            href = next(group for group in match.groups() if group)
            if re.match(r"^(?:[a-zA-Z][\w+.-]*:|//)", href):
                continue
            path = unquote(re.split(r"[?#]", href, maxsplit=1)[0])
            if path:
                base = "" if path.startswith("/") else DOCS.as_posix()
                yield number, posixpath.normpath(posixpath.join(base, path.lstrip("/")))


def main():
    if DOCS.parent.is_symlink() or DOCS.is_symlink() or not DOCS.is_dir():
        raise ValueError("expected a regular docs/ai directory")
    if git("rev-parse", "--show-prefix"):
        raise ValueError("run from the repository root")
    try:
        name, sha = context()
    except ValueError as exc:
        raise ValueError(f"{CONTEXT}: {exc}") from exc
    restricted = DOCS_ONLY or "obsidian" in name.casefold()
    errors = []
    targets = {}
    files = {DOCS / filename for filename in REQUIRED} | set(DOCS.glob("*.md"))
    for path in sorted(files):
        try:
            text = read_doc(path)
        except (ValueError, OSError) as exc:
            errors.append(str(exc))
            continue
        for line, target in links(text):
            where = f"{path}:{line}"
            if target == ".." or target.startswith("../") or "\0" in target:
                errors.append(f"{where}: invalid repository path")
            elif restricted and target != "docs/ai" and not target.startswith("docs/ai/"):
                errors.append(f"{where}: link outside docs/ai")
            elif target != ".":
                targets.setdefault(target, where)

    # Literal, targeted index queries support directories and sparse checkouts.
    for target, where in targets.items():
        if not git("ls-files", "-z", "--", target):
            errors.append(f"{where}: untracked or missing link target {target}")

    try:
        timestamp = int(git("show", "-s", "--format=%ct", sha + "^{commit}"))
    except subprocess.CalledProcessError:
        print("WARN: snapshot commit unavailable locally, possibly shallow history")
    else:
        if time.time() - timestamp > 90 * 86400:
            print("WARN: snapshot is over 90 days old, review documentation")
    for error in errors:
        print("ERROR:", error, file=sys.stderr)
    if errors:
        return 1
    print(f"OK: {len(files)} Markdown files, PROJECT_CONTEXT.json, {len(targets)} local targets")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print("ERROR:", error, file=sys.stderr)
        sys.exit(1)
