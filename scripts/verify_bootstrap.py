#!/usr/bin/env python3
"""Measure where a Termux bootstrap zip still references an old app prefix.

Buckets every occurrence of each needle (default: com.termux) by where it lives:
  - ELF .dynstr sections
  - ELF .rodata sections
  - other ELF sections (named)
  - text files (non-ELF, NUL-free, utf-8 decodable)
  - binary non-ELF files
  - SYMLINKS.txt link targets and link names

Usage:
  python3 verify_bootstrap.py ZIP [--needle com.termux] [--json OUT.json] [--md OUT.md]
"""
import argparse
import json
import struct
import sys
import zipfile
from collections import Counter, defaultdict


def parse_elf_sections(data):
    """Return list of (name, offset, size) for a little-endian ELF32/ELF64 image."""
    if len(data) < 52 or data[:4] != b"\x7fELF":
        return None
    ei_class = data[4]
    ei_data = data[5]
    if ei_data != 1:  # only little-endian targets are relevant here
        return None
    try:
        if ei_class == 2:  # ELF64
            e_shoff, = struct.unpack_from("<Q", data, 0x28)
            e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x3A)
            sh_fmt, sh_size = "<IIQQQQIIQQ", 64
        elif ei_class == 1:  # ELF32
            e_shoff, = struct.unpack_from("<I", data, 0x20)
            e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x2E)
            sh_fmt, sh_size = "<IIIIIIIIII", 40
        else:
            return None
        if e_shoff == 0 or e_shnum == 0:
            return None
        headers = []
        for i in range(e_shnum):
            off = e_shoff + i * e_shentsize
            if off + sh_size > len(data):
                return None
            headers.append(struct.unpack_from(sh_fmt, data, off))
        # sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, ...
        strtab = headers[e_shstrndx]
        stroff, strsize = strtab[4], strtab[5]
        strdata = data[stroff:stroff + strsize]
        out = []
        for h in headers:
            name_off, sh_offset, sh_sz = h[0], h[4], h[5]
            end = strdata.find(b"\x00", name_off)
            name = strdata[name_off:end].decode("utf-8", "replace") if end > 0 else ""
            out.append((name, sh_offset, sh_sz))
        return out
    except struct.error:
        return None


def classify(data):
    if data[:4] == b"\x7fELF":
        return "elf"
    if b"\x00" in data:
        return "binary"
    try:
        data.decode("utf-8")
        return "text"
    except UnicodeDecodeError:
        return "binary"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_path")
    ap.add_argument("--needle", action="append", default=None)
    ap.add_argument("--json")
    ap.add_argument("--md")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    needles = [n.encode() for n in (args.needle or ["com.termux"])]

    zf = zipfile.ZipFile(args.zip_path)
    infos = zf.infolist()

    totals = Counter()                 # bucket -> count
    per_needle = defaultdict(Counter)  # needle -> bucket -> count
    offenders = []                     # (count, name, bucket, needle)
    symlink_hits = Counter()
    symlink_lines = 0
    elf_files = 0
    text_files = 0
    binary_files = 0
    file_types = Counter()
    pt_interp = Counter()

    for info in infos:
        name = info.filename
        if name.endswith("/"):
            continue
        data = zf.read(info)
        kind = classify(data)
        file_types[kind] += 1

        if kind == "text" and name.endswith("SYMLINKS.txt"):
            for line in data.decode("utf-8", "replace").splitlines():
                if not line.strip():
                    continue
                symlink_lines += 1
                parts = line.split("\u2190")
                for pos, part in enumerate(parts):
                    for needle in needles:
                        c = part.encode().count(needle)
                        if c:
                            bucket = "symlink_link" if pos == 1 else "symlink_target"
                            totals[bucket] += c
                            per_needle[needle.decode()][bucket] += c
                            offenders.append((c, name, bucket, needle.decode()))
            continue

        if kind == "elf":
            elf_files += 1
            sections = parse_elf_sections(data)
            if sections is None:
                for needle in needles:
                    c = data.count(needle)
                    if c:
                        totals["elf_unparsed"] += c
                        per_needle[needle.decode()]["elf_unparsed"] += c
                        offenders.append((c, name, "elf_unparsed", needle.decode()))
                continue
            seen_sections = set()
            for sec_name, sec_off, sec_sz in sections:
                if sec_name in seen_sections or sec_sz == 0:
                    continue
                blob = data[sec_off:sec_off + sec_sz]
                for needle in needles:
                    c = blob.count(needle)
                    if not c:
                        continue
                    if sec_name == ".dynstr":
                        bucket = "elf_dynstr"
                    elif sec_name == ".rodata":
                        bucket = "elf_rodata"
                    elif sec_name == ".data" or sec_name == ".data.rel.ro":
                        bucket = "elf_data"
                    else:
                        bucket = "elf_other_section:" + sec_name
                    totals[bucket] += c
                    per_needle[needle.decode()][bucket] += c
                    offenders.append((c, name, bucket, needle.decode()))
                    seen_sections.add(sec_name)
            # record the ELF interpreter for evidence
            try:
                for sec_name, sec_off, sec_sz in sections:
                    if sec_name == ".interp":
                        pt_interp[data[sec_off:sec_off + sec_sz].rstrip(b"\x00").decode()] += 1
            except Exception:
                pass
            continue

        if kind == "text":
            text_files += 1
            for needle in needles:
                c = data.count(needle)
                if c:
                    totals["text"] += c
                    per_needle[needle.decode()]["text"] += c
                    offenders.append((c, name, "text", needle.decode()))
            continue

        binary_files += 1
        for needle in needles:
            c = data.count(needle)
            if c:
                totals["binary_nonelf"] += c
                per_needle[needle.decode()]["binary_nonelf"] += c
                offenders.append((c, name, "binary_nonelf", needle.decode()))

    offenders.sort(reverse=True)
    by_bucket_files = defaultdict(set)
    for c, name, bucket, needle in offenders:
        by_bucket_files[bucket].add(name)

    summary = {
        "zip": args.zip_path,
        "zip_size_bytes": None,
        "entries": len([i for i in infos if not i.filename.endswith("/")]),
        "elf_files": elf_files,
        "text_files": text_files,
        "binary_nonelf_files": binary_files,
        "file_types": dict(file_types),
        "symlink_lines": symlink_lines,
        "needles": [n.decode() for n in needles],
        "totals_by_bucket": dict(totals),
        "totals_per_needle": {k: dict(v) for k, v in per_needle.items()},
        "total_occurrences": sum(totals.values()),
        "files_affected_by_bucket": {k: len(v) for k, v in by_bucket_files.items()},
        "files_affected_total": len({o[1] for o in offenders}),
        "elf_interp_values": dict(pt_interp),
        "top_offenders": [
            {"count": c, "file": n, "bucket": b, "needle": nd} for c, n, b, nd in offenders[:args.top]
        ],
    }
    import os
    summary["zip_size_bytes"] = os.path.getsize(args.zip_path)

    print(json.dumps({k: v for k, v in summary.items() if k != "top_offenders"}, indent=2))
    print("\ntop offenders:")
    for row in summary["top_offenders"]:
        print(f"  {row['count']:5d}  {row['bucket']:24s} {row['file']}")

    if args.json:
        with open(args.json, "w") as fh:
            json.dump(summary, fh, indent=2)
    if args.md:
        with open(args.md, "w") as fh:
            fh.write(f"# Bootstrap prefix measurement\n\n")
            fh.write(f"- zip: `{summary['zip']}` ({summary['zip_size_bytes']} bytes)\n")
            fh.write(f"- entries: {summary['entries']} (ELF {elf_files}, text {text_files}, other binary {binary_files})\n")
            fh.write(f"- SYMLINKS.txt lines: {symlink_lines}\n")
            fh.write(f"- needles: {', '.join(summary['needles'])}\n\n")
            fh.write("| bucket | occurrences | files |\n|---|---|---|\n")
            for bucket, count in sorted(totals.items(), key=lambda kv: -kv[1]):
                fh.write(f"| {bucket} | {count} | {summary['files_affected_by_bucket'].get(bucket, 0)} |\n")
            fh.write(f"\nTotal occurrences: {summary['total_occurrences']} across {summary['files_affected_total']} files\n")
            if pt_interp:
                fh.write("\nELF .interp values: " + ", ".join(f"`{k}` x{v}" for k, v in pt_interp.items()) + "\n")
            fh.write("\n## Top offenders\n\n| count | bucket | file |\n|---|---|---|\n")
            for row in summary["top_offenders"]:
                fh.write(f"| {row['count']} | {row['bucket']} | `{row['file']}` |\n")


if __name__ == "__main__":
    main()
