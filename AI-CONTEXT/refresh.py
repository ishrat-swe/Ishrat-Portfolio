#!/usr/bin/env python3
"""Staleness check for ONE project's AI-CONTEXT cache. Standard library only. Read-only unless --stamp.

The project is the folder that contains this AI-CONTEXT folder. Every source path in index.json must stay inside it:
a path that resolves outside is rejected, so one project's cache can never describe another project.

  python3 AI-CONTEXT/refresh.py                  # report which topics are stale
  python3 AI-CONTEXT/refresh.py --ref origin/main
  python3 AI-CONTEXT/refresh.py --stamp          # after re-verifying the files: record the current state (only write)

Works with git projects (commits since verified_sha, plus uncommitted changes) and plain folders (sha256).
Exit code: 0 all current, 1 something needs attention, 2 usage or setup error.
"""
import argparse, datetime, hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.realpath(os.path.dirname(HERE))
INDEX = os.path.join(HERE, "index.json")
NEVER_PARTS = {".git", "node_modules", "Security", "Backups", ".ssh", ".aws"}


def blocked(rel):
    parts = rel.replace("\\", "/").split("/")
    if any(p in NEVER_PARTS or p.startswith(".env") for p in parts):
        return "forbidden path"
    full = os.path.realpath(os.path.join(ROOT, rel))
    if os.path.isabs(rel) or (full != ROOT and not full.startswith(ROOT + os.sep)):
        return "outside this project (isolation rule)"
    return None


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)


def is_git_project():
    res = git("rev-parse", "--show-toplevel")
    return res.returncode == 0 and os.path.realpath(res.stdout.strip()) == ROOT


def sha_path(path):
    h = hashlib.sha256()
    if os.path.isfile(path):
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        return h.hexdigest()
    for base, dirs, files in os.walk(path):
        dirs[:] = sorted(d for d in dirs if d not in NEVER_PARTS and not d.startswith(".env"))
        for name in sorted(files):
            if name == ".DS_Store" or name.startswith(".env"):
                continue
            full = os.path.join(base, name)
            h.update(os.path.relpath(full, path).encode())
            h.update(sha_path(full).encode())
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Staleness report for this project's AI-CONTEXT cache.")
    ap.add_argument("--ref", help="git ref to compare with (default: index.json 'ref', else HEAD)")
    ap.add_argument("--stamp", action="store_true", help="record the current state after you re-verified the files")
    args = ap.parse_args()
    try:
        with open(INDEX, encoding="utf-8") as f:
            index = json.load(f)
    except (OSError, ValueError) as exc:
        print("cannot read index.json:", exc, file=sys.stderr)
        return 2

    use_git = is_git_project()
    ref, head = None, None
    if use_git:
        for candidate in (args.ref or index.get("ref") or "HEAD", "HEAD"):
            res = git("rev-parse", "--verify", "--quiet", candidate + "^{commit}")
            if res.returncode == 0:
                ref, head = candidate, res.stdout.strip()
                break
        use_git = head is not None

    print(f"# AI-CONTEXT staleness: {index.get('project')}  ({'git ' + ref + ' = ' + head[:7] if use_git else 'checksums'})")
    bad = 0
    for topic in index.get("topics", []):
        ctx = os.path.join(HERE, os.path.basename(topic["file"]))
        problems = []
        if not os.path.exists(ctx):
            problems.append("MISSING context file")
        elif not topic.get("context_sha256"):
            problems.append("NEVER STAMPED (verify it, then run --stamp)")
        elif sha_path(ctx) != topic["context_sha256"]:
            problems.append("EDITED since the last --stamp")
        hashes = topic.get("source_sha256") or {}
        for src in topic.get("sources", []):
            why = blocked(src)
            if why:
                problems.append(f"REJECTED {src}: {why}")
                continue
            full = os.path.join(ROOT, src)
            if use_git and topic.get("verified_sha"):
                res = git("log", "--format=%h", f"{topic['verified_sha']}..{ref}", "--", src)
                if res.returncode != 0:
                    problems.append(f"UNKNOWN {src}: recorded commit not found")
                elif res.stdout.split():
                    problems.append(f"STALE {src}: {len(res.stdout.split())} commit(s)")
                elif git("status", "--porcelain", "--", src).stdout.strip() and hashes.get(src) != sha_path(full):
                    problems.append(f"STALE {src}: uncommitted changes")
            elif not os.path.exists(full):
                problems.append(f"MISSING {src}")
            elif src in hashes and sha_path(full) != hashes[src]:
                problems.append(f"STALE {src}: content changed")
        bad += bool(problems)
        print(f"- {topic['file']}: {'; '.join(problems) if problems else 'current'}")
        if args.stamp and os.path.exists(ctx):
            ok = [s for s in topic.get("sources", []) if not blocked(s) and os.path.exists(os.path.join(ROOT, s))]
            topic["context_sha256"] = sha_path(ctx)
            topic["source_sha256"] = {s: sha_path(os.path.join(ROOT, s)) for s in ok}
            topic["verified_sha"] = head
            topic["verified_date"] = datetime.date.today().isoformat()

    print(f"{len(index.get('topics', []))} topics, {bad} need attention.")
    if args.stamp:
        index["generated"] = datetime.date.today().isoformat()
        with open(INDEX, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print("stamped index.json")
        return 0
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
