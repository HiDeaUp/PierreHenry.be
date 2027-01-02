#!/usr/bin/env python3
"""Reject private paths and unapproved Markdown in Git's publication inputs."""

import argparse
import os
import subprocess
import sys
from pathlib import PurePosixPath

PUBLIC_MARKDOWN = {"README.md", "engineering-assets.md", "profile.md"}
MARKDOWN_SUFFIXES = {".md", ".markdown", ".mdx", ".mkd", ".mkdn", ".mdown"}
PRIVATE_DIRECTORIES = {
    ".ph7me-work", ".outreach", "docs", "internal", "private",
    "strategy", "marketing", "outputs",
}


def git(*args):
    return subprocess.check_output(["git", *args])


def paths_from_git(*args):
    return [os.fsdecode(path) for path in git(*args).split(b"\0") if path]


def check_paths(paths):
    problems = []
    for path in paths:
        parts = PurePosixPath(path).parts
        if any(part.casefold() in PRIVATE_DIRECTORIES for part in parts[:-1]):
            problems.append((path, "private directory"))
        elif PurePosixPath(path).suffix.casefold() in MARKDOWN_SUFFIXES and path not in PUBLIC_MARKDOWN:
            problems.append((path, "Markdown is not on the public allowlist"))
    return problems


def check_commit(commit):
    return check_paths(paths_from_git("ls-tree", "-r", "--name-only", "-z", commit))


def check_range(revisions):
    commits = git("rev-list", *revisions).decode().splitlines()
    return [(commit, check_commit(commit)) for commit in commits]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--range", nargs=2, metavar=("BASE", "HEAD"))
    modes.add_argument("--pre-push", metavar="REMOTE")
    args = parser.parse_args()
    if args.pre_push:
        results = []
        for line in sys.stdin:
            local_ref, local_oid, remote_ref, remote_oid = line.split()
            if set(local_oid) == {"0"}:
                continue
            # Ignore tags that do not resolve to commits.
            try:
                head = git("rev-parse", "--verify", local_oid + "^{commit}").decode().strip()
            except subprocess.CalledProcessError:
                print(f"Cannot verify {local_ref}; refusing push.", file=sys.stderr)
                return 1
            if set(remote_oid) == {"0"}:
                revisions = [head, "--not", "--remotes=" + args.pre_push]
            else:
                revisions = [head, "^" + remote_oid]
            results.extend(check_range(revisions))
    elif args.range:
        base, head = args.range
        results = check_range([head, "^" + base])
    else:
        results = [("index", check_paths(paths_from_git("ls-files", "--cached", "-z")))]

    failed = False
    for revision, problems in results:
        for path, reason in problems:
            failed = True
            print(f"Blocked {revision[:12]}: {path} ({reason})", file=sys.stderr)
    if failed:
        print("Keep internal material local. Review the paths before committing or pushing.", file=sys.stderr)
        return 1
    print("Publication boundary check passed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (subprocess.CalledProcessError, ValueError) as error:
        print(f"Publication check could not complete: {error}", file=sys.stderr)
        sys.exit(1)
