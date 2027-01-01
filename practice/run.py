"""Grade trusted local exercises and show progress without running saved answers."""
import argparse
import copy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def canonical(value):
    """Distinguish JSON booleans, integers and floats, including in nested input."""
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def grade(identity, path, cases):
    try:
        # Read current source even after two same-length edits within one second.
        solve = runpy.run_path(str(path), run_name="submission").get("solve")
        if not callable(solve):
            raise ValueError("Define a function named solve(data)")
    except Exception as exc:
        print(f"{identity} could not load {path.name} ({type(exc).__name__}) {exc}")
        return len(cases) or 1
    if not cases:
        raise ValueError(f"{identity} has no test cases")
    failed = 0
    for n, case in enumerate(cases, 1):
        argument = copy.deepcopy(case["input"])
        label = f"{identity} case {n}:"
        try:
            actual = solve(argument)
            unchanged = canonical(argument) == canonical(case["input"])
            if unchanged and canonical(actual) == canonical(case["expected"]):
                continue
            print(f"{label} expected {case['expected']!r}, got {actual!r}. Input unchanged={unchanged}")
        except Exception as exc:
            print(f"{label} {type(exc).__name__}: {exc}")
        failed += 1
    print(f"{identity}: {len(cases)-failed}/{len(cases)} passed")
    return failed


def fingerprint(path, cases):
    content = path.read_bytes() + b"\0" + canonical(cases).encode("utf-8")
    return sha256(content).hexdigest()


def show_status(answers, cases, command):
    passed = 0
    pending = []
    unstarted = []
    for identity, checks in cases.items():
        path = answers / f"{identity}.py"
        if not path.is_file():
            unstarted.append(identity)
            continue
        receipt = answers / f"{identity}.passed"
        if receipt.is_file() and receipt.read_bytes() == fingerprint(path, checks).encode("ascii"):
            passed += 1
        else:
            pending.append(identity)
    print(f"Passed {passed}/{len(cases)} | To grade {len(pending)} | Not started {len(unstarted)}")
    if pending:
        print("To grade: " + ", ".join(pending))
        print(f"Next: python {command} grade {pending[0]}")
    elif unstarted:
        print(f"Next: python {command} init {unstarted[0]}")
    else:
        print("All saved answers passed their last checks. Try a new boundary case.")


def run(folder, answer_folder, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("action", choices=["list", "init", "grade", "status", "reference", "verify"])
    parser.add_argument("identity", nargs="?")
    parser.add_argument("--submission", type=Path, help="Grade a trusted file without saving progress")
    args = parser.parse_args()
    base = ROOT / folder
    answers = ROOT / "work" / answer_folder
    manifest = json.loads((base / "cases.json").read_text(encoding="utf-8"))
    cases = {key: value["cases"] if isinstance(value, dict) else value for key, value in manifest.items()}
    if args.submission and args.action != "grade":
        parser.error("--submission is only available for grade")
    if args.identity and args.action in {"list", "status", "verify"}:
        parser.error(f"{args.action} covers the entire collection")
    if args.action == "list":
        for key, item in manifest.items():
            if isinstance(item, dict):
                print(f"{key}: {item['title']} ({len(cases[key])} scenarios)")
            else:
                name = (base / f"{key}.md").read_text(encoding="utf-8").splitlines()[0]
                print(f"{name.removeprefix('# ')} ({len(cases[key])} cases)")
        return
    if args.action == "status":
        show_status(answers, cases, f"{folder}/run.py")
        return
    if args.action == "verify":
        failed = sum(grade(key, base / "solutions" / f"{key}.py", checks)
                     for key, checks in cases.items())
        if failed:
            sys.exit(1)
        return
    identity = args.identity
    if identity not in cases:
        parser.error(f"Choose an ID from python {folder}/run.py list")
    filename = f"{identity}.py"
    personal = answers / filename
    if args.action == "init":
        answers.mkdir(parents=True, exist_ok=True)
        starter = (base / "starters" / filename).read_text(encoding="utf-8")
        try:
            with personal.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(starter)
        except FileExistsError:
            parser.error(f"Existing answer preserved: {personal}")
        print(f"Created {personal}")
        return

    path = base / "solutions" / filename if args.action == "reference" else args.submission or personal
    if not path.is_file():
        parser.error(f"Missing {path}. Run init first or check the file path.")
    save = args.action == "grade" and args.submission is None
    if save:
        receipt = answers / f"{identity}.passed"
        receipt.unlink(missing_ok=True)
        version = fingerprint(path, cases[identity])
    if grade(identity, path, cases[identity]):
        sys.exit(1)
    if save:
        receipt.write_bytes(version.encode("ascii"))


if __name__ == "__main__":
    run("practice", "answers", __doc__)
