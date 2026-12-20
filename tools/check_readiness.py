"""Offline review. Run with python3 -IB."""
import argparse
from pathlib import Path
import re
import subprocess

LIMITED = False
PATHS = ['Ghostgram/Strings', 'Ghostgram/GGSettingsUI/Sources/GGSettingsUI.swift', 'Ghostgram/Features/Sources/GGFeatures.swift', 'Ghostgram/GGCore']
ROOT = Path(__file__).absolute().parents[3 if LIMITED else 1]
DOC = "docs/ai"
ADR = DOC + "/DECISION_LOG.md"


def git(*args):
    return subprocess.check_output(
        ["git", "--no-lazy-fetch", "--literal-pathspecs", *args],
        cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8", "replace")


def valid_adr(text):
    blocks = re.split(r"(?m)^## ", text)[1:]
    ids = set()
    for block in blocks:
        ident = re.match(r"ADR-(\d+)\s+\S.*", block)
        if not ident or ident[1] in ids:
            return False
        ids.add(ident[1])
        statuses = re.findall(r"(?m)^\*\*Статус\*\*.*$", block)
        if len(statuses) != 1 or not re.match(
                r"\*\*Статус\*\* — (предложено|принято|отклонено|заменено)\.", statuses[0]):
            return False
        for field in ("Контекст", "Риск", "Решение", "Следующая проверка"):
            if not re.search(r"(?m)^\*\*" + field + r"\.\*\* [^\s]", block):
                return False
        if not re.search(r"(?m)^### История статуса\s+[-*] \S", block):
            return False
    return bool(ids)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", action="store_true")
    review = parser.parse_args().review
    if git("rev-parse", "--show-prefix").strip():
        return 2
    if review:
        print("## Проверка готовности\n")
    for path in PATHS + [ADR, DOC + "/AI_SESSION_HANDOFF.md"]:
        if LIMITED and not re.fullmatch(r"docs/ai/[A-Za-z0-9_]+\.(md|json)", path):
            print("Недопустимый путь")
            return 1
        entries = git("ls-files", "--stage", "-z", "--", path).rstrip("\0").split("\0")
        if not all(row.startswith(("100644 ", "100755 ")) and " 0\t" in row for row in entries):
            print("- Проверьте индекс Git —", path)
            return 1
    if not valid_adr(git("show", ":" + ADR)):
        print("- Проверьте структуру и статус ADR")
        return 1
    head = git("rev-parse", "HEAD").strip()
    base = git("log", "-1", "--format=%H", "--", DOC).strip()
    print("- Пути и ADR в индексе проверены")
    print("- HEAD", head[:12], "· docs/ai", base[:12] or "нет истории")
    if not LIMITED:
        if base:
            count = subprocess.check_output(
                ["git", "--no-lazy-fetch", "rev-list", "--count", base + "..HEAD",
                 "--", ".", ":(exclude)docs/**"], cwd=ROOT, stderr=subprocess.DEVNULL)
            print("- Коммитов вне docs для сверки —", int(count))
        tags = git("tag", "--merged", "HEAD", "--format=%(objectname)").splitlines()
        print("- Доступных тегов в истории —", len(tags))
    if review:
        print("- Приёмка и ограничения — заполнить\n- Решение о выпуске и откат — заполнить")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.CalledProcessError):
        print("Не удалось проверить локальный Git")
        raise SystemExit(2)
