# Bootstrap prefix measurement

- zip: `dist/bootstrap-aarch64.zip` (36743204 bytes)
- entries: 3688 (ELF 342, text 1726, other binary 1619)
- SYMLINKS.txt lines: 1218
- needles: com.termux

| bucket | occurrences | files |
|---|---|---|
| text | 107 | 24 |

Total occurrences: 107 across 24 files

ELF .interp values: `/system/bin/linker64` x212

## Top offenders

| count | bucket | file |
|---|---|---|
| 22 | text | `bin/pkg` |
| 14 | text | `bin/login` |
| 11 | text | `bin/termux-reset` |
| 9 | text | `bin/termux-change-repo` |
| 6 | text | `bin/termux-info` |
| 5 | text | `etc/profile.d/init-termux-properties.sh` |
| 4 | text | `include/termux-exec/termux/termux_exec__nos__c/v1/termux/api/termux_exec/service/ld_preload/direct/exec/ExecIntercept.h` |
| 4 | text | `bin/termux-setup-storage` |
| 3 | text | `var/lib/dpkg/info/termux-tools.preinst` |
| 3 | text | `bin/termux-wake-unlock` |
| 3 | text | `bin/termux-wake-lock` |
| 3 | text | `bin/termux-restore` |
| 3 | text | `bin/termux-backup` |
| 2 | text | `libexec/installed-tests/termux-core/app/main/termux-core-tests` |
| 2 | text | `bin/termux-reload-settings` |
