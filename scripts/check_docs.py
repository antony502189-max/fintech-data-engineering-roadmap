"""Check the local Markdown navigation, curriculum, examples and SQL pairs."""
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".venv", "work", "node_modules"}


def anchors(body):
    """Match simple GitHub heading links used in this curriculum."""
    for title in re.findall(r"^#{1,6}\s+(.+)$", body, re.M):
        yield re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")


def check_links(pages):
    sections = {path: set(anchors(body)) for path, body in pages.items()}
    for path, body in pages.items():
        for link in re.findall(r"\]\(([^)]+)\)", body):
            target = urlsplit(link)
            if target.scheme or target.netloc:
                continue
            dest = (path.parent / unquote(target.path)).resolve() if target.path else path
            if not dest.is_relative_to(ROOT) or not dest.exists():
                yield f"{path.relative_to(ROOT)}: missing {link}"
            elif dest in pages and target.fragment and unquote(target.fragment) not in sections[dest]:
                yield f"{path.relative_to(ROOT)}: missing heading in {link}"


def check_lessons(pages):
    manifest = json.loads((ROOT / "curriculum.json").read_text(encoding="utf-8"))
    directory = ROOT / "roadmap"
    index = pages[directory / "README.md"]
    if [row["id"] for row in manifest] != list(range(1, 101)):
        yield "Curriculum IDs must be 1..100"
    listed = {ROOT / row["path"] for row in manifest}
    if len(listed) != 100 or listed != {p for p in pages if directory in p.parents and p.name != "README.md"}:
        yield "The curriculum must name every lesson exactly once"
    checklist = []
    for row in manifest:
        path = ROOT / row["path"]
        body = pages.get(path, "")
        title = f"{row['id']:03d}. {row['title']}"
        if path.parent != directory / row["module"] or not body.startswith(f"# {title}\n"):
            yield f"{row['path']}: check module, ID and lesson title"
        if len(re.findall(r"^## .+$", body, re.M)) != 10 or len(body.split()) < 180:
            yield f"{row['path']}: expected ten sections and at least 180 words"
        checklist.append(f"- [ ] [{title}]({row['path'].removeprefix('roadmap/')})")
    if [line for line in index.splitlines() if line.startswith("- [ ] ")] != checklist:
        yield "roadmap/README.md: checklist and curriculum order, titles or paths differ"


def check_collection(pages, folder, prefix, count):
    directory = ROOT / folder
    cases = json.loads((directory / "cases.json").read_text(encoding="utf-8"))
    if set(cases) != {f"{prefix}{i:02d}" for i in range(1, count + 1)}:
        yield f"{folder}: expected {prefix}01 through {prefix}{count:02d}"
    for key, entry in cases.items():
        for kind in ("starters", "solutions"):
            if not (directory / kind / f"{key}.py").is_file():
                yield f"Missing {folder}/{kind}/{key}.py"
        guide = pages.get(directory / f"{key}.md", "")
        examples = re.findall(r"^```json\n(.*?)^```", guide, re.S | re.M)
        checks = entry["cases"] if isinstance(entry, dict) else entry
        if not checks or not examples or not guide.startswith(f"# {key}. "):
            yield f"{folder}/{key}.md: expected a guide, a JSON example and at least one test"
            continue
        try:
            example = json.loads(examples[0])
        except json.JSONDecodeError as error:
            yield f"{folder}/{key}.md: {error}"
            continue
        # JSON encoding distinguishes true from 1, even in nested examples.
        if json.dumps(example, sort_keys=True) != json.dumps(checks[0], sort_keys=True):
            yield f"{folder}/{key}.md: JSON example differs from the first graded case"


def main():
    pages = {
        path: path.read_text(encoding="utf-8") for path in ROOT.rglob("*.md")
        if SKIP.isdisjoint(path.relative_to(ROOT).parts)
    }
    errors = list(check_links(pages))
    errors.extend(check_lessons(pages))
    errors.extend(check_collection(pages, "practice", "E", 40))
    errors.extend(check_collection(pages, "challenges", "C", 8))
    starters = {p.name for p in (ROOT / "sql/exercises").glob("*.sql")}
    solutions = {p.name for p in (ROOT / "sql/solutions").glob("*.sql")}
    for name in sorted(starters ^ solutions):
        errors.append(f"Missing SQL starter or solution for {name}")
    if errors:
        sys.exit("\n".join(errors))
    print(f"Checked {len(pages)} Markdown files, 100 lessons, 48 examples and {len(starters)} SQL pairs")


if __name__ == "__main__":
    main()
