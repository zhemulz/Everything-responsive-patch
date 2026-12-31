#!/usr/bin/env python3
"""Apply the unofficial Everything 1.7.1 responsive UI delta (Tengye)."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PATCH = json.loads((HERE / "patch.json").read_text(encoding="utf-8"))
NAMES = ("main-04f076ca.js", "main-legacy-30a8c99c.js")
BACKUP = ".tengye-responsive-1.7.1-backup"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def within(path, parent):
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        raise ValueError("Path is outside the selected extension: " + str(path))
    return path


def replace_atomic(path, data):
    """Write a temporary sibling and atomically replace the intended file."""
    fd, tmp = tempfile.mkstemp(prefix=".tengye-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if path.exists():
            shutil.copymode(path, tmp)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def apply_delta(original, item, name):
    if digest(original) != item["original_sha256"]:
        raise ValueError(name + ": unexpected original SHA-256")
    data = original
    for start, end, insert in item["edits"]:
        if not 0 <= start <= end <= len(data):
            raise ValueError(name + ": patch offset out of range")
        data = data[:start] + insert.encode("utf-8") + data[end:]
    if digest(data) != item["patched_sha256"]:
        raise ValueError(name + ": patched SHA-256 verification failed")
    return data


def commit(changes, expected):
    completed = []
    try:
        for path, new in changes.items():
            before = path.read_bytes()
            if before != expected[path]:
                raise ValueError("File changed during patch operation: " + str(path))
            replace_atomic(path, new)
            completed.append((path, before))
            if path.read_bytes() != new:
                raise ValueError("Post-write verification failed: " + str(path))
    except Exception:
        for path, before in reversed(completed):
            try:
                if path.read_bytes() == changes[path]:
                    replace_atomic(path, before)
            except Exception as e:
                print("Rollback failed for %s: %s" % (path, e), file=sys.stderr)
        raise


def run(action, root):
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Extension directory not found: " + str(root))
    assets = within(root / "assets", root)
    backup = within(root / BACKUP, root)
    if not assets.is_dir():
        raise ValueError("No assets directory inside the selected extension.")
    current, state, original, patched = {}, {}, {}, {}

    # Verify both files before any write. Refuse unknown builds.
    for name in NAMES:
        path = within(assets / name, root)
        if not path.is_file():
            raise ValueError("Expected Everything 1.7.1 file not found: " + str(path))
        item = PATCH["files"][name]
        data = path.read_bytes()
        h = digest(data)
        current[path] = data
        if h == item["original_sha256"]:
            state[path] = "original"
            original[path] = data
            patched[path] = apply_delta(data, item, name)
        elif h == item["patched_sha256"]:
            state[path] = "patched"
            patched[path] = data
        else:
            raise ValueError(name + ": unsupported or modified build; no file changed (SHA-256 " + h + ")")
        print("%s: %s" % (name, state[path]))

    if action == "check":
        return

    if action == "apply":
        if all(s == "patched" for s in state.values()):
            print("Everything is already patched. No file changed.")
            return
        for path in state:
            old = within(backup / path.name, root)
            if old.exists() and digest(old.read_bytes()) != PATCH["files"][path.name]["original_sha256"]:
                raise ValueError("Existing backup has unexpected hash: " + str(old))
        backup.mkdir(exist_ok=True)
        for path, before in original.items():
            old = within(backup / path.name, root)
            if not old.exists():
                with old.open("xb") as f:
                    f.write(before)
                    f.flush()
                    os.fsync(f.fileno())
            if digest(old.read_bytes()) != PATCH["files"][path.name]["original_sha256"]:
                raise ValueError("Backup verification failed: " + str(old))
        changes = {p: patched[p] for p in state if state[p] == "original"}
        commit(changes, current)
        print("Patch applied and both file hashes verified. Backup: " + str(backup))
    else:
        changes = {}
        for path, s in state.items():
            if s != "patched":
                continue
            old = within(backup / path.name, root)
            if not old.is_file():
                raise ValueError("Original backup not found; reinstall legitimate Everything 1.7.1 instead: " + str(old))
            before = old.read_bytes()
            if digest(before) != PATCH["files"][path.name]["original_sha256"]:
                raise ValueError("Original backup hash does not match: " + str(old))
            changes[path] = before
        if not changes:
            print("Everything is already original. No file changed.")
            return
        commit(changes, current)
        print("Original file hashes restored and verified. Backups retained.")


def main():
    default = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Common Files" / "Adobe" / "CEP" / "extensions" / "com.everything"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "apply", "restore"))
    parser.add_argument("--root", type=Path, default=default, help="Everything extension directory containing assets/")
    args = parser.parse_args()
    try:
        run(args.action, args.root)
        return 0
    except (OSError, ValueError) as e:
        print("Stopped: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
