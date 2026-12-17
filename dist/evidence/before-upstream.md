# Bootstrap prefix measurement

- zip: `upstream-bootstrap-aarch64.zip` (30542758 bytes)
- entries: 3368 (ELF 326, text 1530, other binary 1511)
- SYMLINKS.txt lines: 1160
- needles: com.termux

| bucket | occurrences | files |
|---|---|---|
| text | 9190 | 344 |
| elf_rodata | 443 | 122 |
| elf_dynstr | 355 | 325 |
| symlink_target | 20 | 1 |
| elf_other_section:.debug_line | 10 | 6 |

Total occurrences: 10018 across 670 files

ELF .interp values: `/system/bin/linker64` x206

## Top offenders

| count | bucket | file |
|---|---|---|
| 1034 | text | `var/lib/dpkg/info/ncurses.list` |
| 554 | text | `var/lib/dpkg/info/libcurl.list` |
| 539 | text | `var/lib/dpkg/info/libcurl.md5sums` |
| 245 | text | `var/lib/dpkg/info/util-linux.list` |
| 238 | text | `var/lib/dpkg/info/pcre2.list` |
| 229 | text | `var/lib/dpkg/info/util-linux.md5sums` |
| 224 | text | `var/lib/dpkg/info/pcre2.md5sums` |
| 217 | text | `var/lib/dpkg/info/coreutils.list` |
| 203 | text | `var/lib/dpkg/info/libssh2.list` |
| 192 | text | `var/lib/dpkg/info/libssh2.md5sums` |
| 183 | text | `var/lib/dpkg/info/ncurses.md5sums` |
| 172 | text | `var/lib/dpkg/info/openssl.list` |
| 153 | text | `var/lib/dpkg/info/openssl.md5sums` |
| 140 | text | `var/lib/dpkg/info/bash.list` |
| 128 | text | `var/lib/dpkg/info/termux-tools.list` |
