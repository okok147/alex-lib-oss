# Alex Lib OSS

Find a Markdown skill before loading its instructions. This small offline
CLI gives maintainers a reviewable index and detects changes to skill
bodies even when the descriptions stay the same.

## Try it

With Python 3.10+ in the repository root, run

    python3 alex.py check
    python3 alex.py find bug
    python3 -B -m unittest

The second command returns the path and description of triage-bug. Open
that SKILL.md to read the procedure. Search matches whole words, with
two points per matching name word and one per description word. Ties
sort alphabetically. No network, model, installation or API key is needed.

## Add a skill

1. Create skills/your-name/SKILL.md using either example as a template.
   Keep the exact two-field header order and a single-line description.
   Use a lowercase ASCII name starting with a letter, up to 64 characters
   including digits and hyphens. The folder and name must match.
2. Add your-name on its own line in include.txt. Review the entire file
   and any adjacent files before sharing them.
3. Run `python3 alex.py sync` to atomically replace the local catalog.
   Inspect the diff and run check again. Use check in CI to reject drift.

Both check and find reread the listed files. The catalog contains only
names, descriptions and SHA-256 digests. Byte changes including line
endings affect digests. Use LF for reproducibility. This is a strict
subset of skill metadata, without general YAML parsing.

## Scope

Use a trusted working directory. The allowlist limits indexing only.
Git can still publish other tracked files. Review staged content separately.
Hashes detect drift relative to an index you trust. They do not establish
authorship. The CLI never runs a skill or publishes files.

Contributions should include a minimal synthetic example and a regression
test. Run the three commands above before opening a pull request.

MIT licensed.
