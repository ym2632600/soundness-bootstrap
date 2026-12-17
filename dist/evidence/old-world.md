# References that are not the app prefix

## apt sources shipped inside the bootstrap
```
# The Soundness package repository: the Termux packages rebuilt for
# /data/data/dev.soundness.harness/files/usr. Public and readable without
# credentials, which is what apt needs on every refresh.
deb https://ym2632600.github.io/soundness-bootstrap/ stable main
# The upstream Termux repositories are deliberately not listed: their packages
# are built for /data/data/com.termux/files/usr and would break this prefix.
```

## bootstrap files that mention packages.termux.dev
```
```

## termux.dev / termux.com counts in the new bootstrap
```
{
  "zip": "dist/bootstrap-aarch64.zip",
  "zip_size_bytes": 36744986,
  "entries": 3689,
  "elf_files": 342,
  "text_files": 1726,
  "binary_nonelf_files": 1620,
  "file_types": {
    "text": 1727,
    "elf": 342,
    "binary": 1620
  },
  "symlink_lines": 1220,
  "needles": [
    "packages.termux.dev",
    "termux.dev",
    "termux.com"
  ],
  "totals_by_bucket": {
    "text": 62,
    "binary_nonelf": 9
  },
  "totals_per_needle": {
    "packages.termux.dev": {
      "text": 12
    },
    "termux.dev": {
      "text": 48,
      "binary_nonelf": 9
    },
    "termux.com": {
      "text": 2
    }
  },
  "total_occurrences": 71,
  "files_affected_by_bucket": {
    "text": 15,
    "binary_nonelf": 7
  },
  "files_affected_total": 22,
  "elf_interp_values": {
    "/system/bin/linker64": 212
  }
}

top offenders:
      7  text                     var/lib/dpkg/status
      7  text                     etc/motd.sh
      4  text                     etc/termux/mirrors/default
      4  text                     etc/motd
      4  text                     bin/termux-change-repo
      4  text                     bin/termux-change-repo
      3  text                     var/lib/dpkg/info/termux-tools.md5sums
      3  text                     var/lib/dpkg/info/termux-tools.list
      3  text                     var/lib/dpkg/info/termux-tools.conffiles
      3  text                     etc/termux/mirrors/north_america/mirrors.utermux.dev
```
