# References that are not the app prefix

## apt sources shipped inside the bootstrap
```
# The main termux repository, with cloudflare cache
deb https://packages-cf.termux.dev/apt/termux-main/ stable main
# The main termux repository, without cloudflare cache
# deb https://packages.termux.dev/apt/termux-main/ stable main
```

## bootstrap files that mention packages.termux.dev
```
etc/apt/sources.list
```

## termux.dev / termux.com counts in the new bootstrap
```
{
  "zip": "dist/bootstrap-aarch64.zip",
  "zip_size_bytes": 36743204,
  "entries": 3688,
  "elf_files": 342,
  "text_files": 1726,
  "binary_nonelf_files": 1619,
  "file_types": {
    "text": 1727,
    "elf": 342,
    "binary": 1619
  },
  "symlink_lines": 1218,
  "needles": [
    "packages.termux.dev",
    "termux.dev",
    "termux.com"
  ],
  "totals_by_bucket": {
    "text": 65,
    "binary_nonelf": 9
  },
  "totals_per_needle": {
    "packages.termux.dev": {
      "text": 13
    },
    "termux.dev": {
      "text": 50,
      "binary_nonelf": 9
    },
    "termux.com": {
      "text": 2
    }
  },
  "total_occurrences": 74,
  "files_affected_by_bucket": {
    "text": 16,
    "binary_nonelf": 7
  },
  "files_affected_total": 23,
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
