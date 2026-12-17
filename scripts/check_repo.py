#!/usr/bin/env python3
"""Check the Soundness apt repository against the prefix it claims to serve.

Reads the Packages index of the repository tree, resolves the dependency closure of
the packages named on the command line, checks that every package in the closure is
present with the sha256 the index records, and opens each .deb to look for the old
upstream prefix in the files it installs.

Usage:
  check_repo.py REPO_DIR PACKAGE [PACKAGE...]
"""
import hashlib
import io
import os
import subprocess
import sys
import tarfile

OLD_PREFIX = b"/data/data/com.termux"
NEW_PREFIX = b"/data/data/dev.soundness.harness"
PACKAGES = os.path.join("dists", "stable", "main", "binary-aarch64", "Packages")


def parse_packages(path):
    entries = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        stanza = {}
        key = None
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                if stanza.get("Package"):
                    entries[stanza["Package"]] = stanza
                stanza, key = {}, None
                continue
            if line[0] in " \t" and key:
                stanza[key] += " " + line.strip()
                continue
            if ":" in line:
                key, value = line.split(":", 1)
                stanza[key.strip()] = value.strip()
        if stanza.get("Package"):
            entries[stanza["Package"]] = stanza
    return entries


def dep_names(depends_field):
    """Package names from a Depends field, first alternative of each group."""
    names = []
    for group in depends_field.split(","):
        group = group.strip()
        if not group:
            continue
        first = group.split("|")[0].strip()
        name = first.split("(")[0].strip()
        name = name.split("[")[0].strip()
        if name:
            names.append(name)
    return names


def resolve(entries, targets):
    closure, missing, queue = {}, [], list(targets)
    while queue:
        name = queue.pop()
        if name in closure:
            continue
        if name not in entries:
            missing.append(name)
            continue
        entry = entries[name]
        closure[name] = entry
        queue.extend(dep_names(entry.get("Depends", "")))
    return closure, missing


def check_deb(path):
    """Return (sha256, old_prefix_hits, file_count, sample_paths).

    The payload is read through dpkg-deb --fsys-tarfile so every compression dpkg
    supports (xz, gzip, zstd) works without a Python zstd module.
    """
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()

    proc = subprocess.run(
        ["dpkg-deb", "--fsys-tarfile", path],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        return digest, -1, 0, []

    hits = 0
    files = 0
    samples = []
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as tf:
        for member in tf:
            if not member.isfile():
                continue
            files += 1
            content = tf.extractfile(member)
            if content is None:
                continue
            blob = content.read()
            count = blob.count(OLD_PREFIX)
            if count:
                hits += count
                if len(samples) < 3:
                    at = blob.find(OLD_PREFIX)
                    snippet = blob[max(0, at - 40):at + 60].decode("latin-1")
                    snippet = " ".join(snippet.split())
                    samples.append(f"{member.name} -> ...{snippet}...")
    return digest, hits, files, samples


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    repo = sys.argv[1]
    targets = sys.argv[2:]

    index = os.path.join(repo, PACKAGES)
    entries = parse_packages(index)
    print(f"packages in index: {len(entries)}")

    closure, missing = resolve(entries, targets)
    print(f"requested: {' '.join(targets)}")
    print(f"dependency closure: {len(closure)} packages")
    if missing:
        print(f"MISSING from the repository: {' '.join(sorted(missing))}")
    else:
        print("every dependency in the closure is present in the index")

    problems = 0
    total_old = 0
    for name in sorted(closure):
        entry = closure[name]
        rel = entry.get("Filename", "")
        path = os.path.join(repo, rel)
        if not os.path.isfile(path):
            print(f"  {name}: MISSING FILE {rel}")
            problems += 1
            continue
        sha, old_hits, files, samples = check_deb(path)
        if entry.get("SHA256") and sha != entry["SHA256"]:
            print(f"  {name}: SHA256 MISMATCH (index {entry['SHA256'][:12]}, file {sha[:12]})")
            problems += 1
        if old_hits:
            total_old += old_hits
            print(f"  {name}: {old_hits} old-prefix occurrences in {files} files, e.g. {samples}")
        elif old_hits < 0:
            print(f"  {name}: could not read data.tar")
            problems += 1

    print(f"old-prefix occurrences across the closure: {total_old}")
    print(f"problems: {problems}")
    failed = bool(problems or missing or total_old)
    if failed:
        print("RESULT: FAIL - the closure is incomplete, a package does not match the"
              " index, or a package in the closure still carries the old prefix")
    else:
        print("RESULT: PASS - every package in the closure matches the index and carries"
              " only the new prefix")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
