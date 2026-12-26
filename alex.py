"""Build, verify and search a local catalog of reviewed Markdown skills."""
import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "catalog.json"


def catalog(root=ROOT):
    source = root / "skills"
    if source.is_symlink() or not source.is_dir():
        raise ValueError("Expected a local skills directory")
    rows = {}
    for name in (root / "include.txt").read_text(encoding="utf8").splitlines():
        if not re.fullmatch("[a-z][a-z0-9-]{0,63}", name) or name in rows:
            raise ValueError("Invalid or duplicate skill name")
        folder = source / name
        path = folder / "SKILL.md"
        if folder.is_symlink() or path.is_symlink() or not path.is_file():
            raise ValueError("Missing skill or symbolic link")
        data = path.read_bytes()
        header = re.fullmatch(
            r"---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n(.+)",
            data.decode().replace("\r\n", "\n"), re.S)
        if not header or header[1] != name or not all(s.strip() for s in header.groups()):
            raise ValueError(f"Invalid skill format in {name}")
        rows[name] = dict(description=header[2], sha256=hashlib.sha256(data).hexdigest())
    if not rows:
        raise ValueError("Empty include list")
    return rows


def search(rows, query):
    def terms(text):
        return set(re.findall(r"\w+", text.casefold()))

    wanted = terms(query)
    scores = {name: 2 * len(wanted & terms(name)) +
              len(wanted & terms(row["description"])) for name, row in rows.items()}
    return sorted((n for n in scores if scores[n]), key=lambda n: (-scores[n], n))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["sync", "check", "find"])
    parser.add_argument("query", nargs="*")
    args = parser.parse_args()
    if bool(args.query) != (args.action == "find"):
        parser.error("Only find takes a required search phrase")
    try:
        rows = catalog()
        expected = (json.dumps(rows, indent=2, sort_keys=True) + "\n").encode()
        if args.action == "sync":
            with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                staged = Path(tmp) / "index"
                staged.write_bytes(expected)
                staged.replace(INDEX)
        elif INDEX.is_symlink() or not INDEX.is_file() or INDEX.read_bytes() != expected:
            parser.error("Catalog missing or stale. Review changes and run sync.")
        if args.action == "find":
            for name in search(rows, " ".join(args.query)):
                print(f"skills/{name}/SKILL.md  {rows[name]['description']}")
        else:
            print(f"{len(rows)} skills verified")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
