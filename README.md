# soundness-bootstrap

Builds the Termux bootstrap archive that the Soundness app
(`ym2632600/soundness-termux`, package id `dev.soundness.harness`) needs, and
measures it.

Status: build pipeline in place, first run pending. Results land in
`dist/` (`dist/bootstrap-aarch64.zip`, `dist/evidence/`).

## The problem

The app embeds a Termux bootstrap zip (`app/src/main/cpp/bootstrap-<abi>.zip`,
compiled into `libtermux-bootstrap.so` with `.incbin`) and unpacks it into its
own data directory. Every binary in that zip was built by the Termux project
with `TERMUX_PREFIX=/data/data/com.termux/files/usr` compiled into it: the
prefix is in ELF `.dynstr`/`.rodata`, in shell scripts, in dpkg's file lists and
in symlink targets.

The fork's package id is `dev.soundness.harness`, so its prefix is
`/data/data/dev.soundness.harness/files/usr`, which is 11 bytes longer. A
longer string cannot be rewritten in place, so patching the upstream zip
byte-for-byte leaves the old prefix inside binaries, and things that resolve
paths at run time (`dpkg`, `apt`, `am`) break.

Measured on the upstream zip the fork consumes today
(`bootstrap-2026.02.12-r1+apt.android-7`, aarch64, sha256
`ea2aeba8819e517db711f8c32369e89e7c52cee73e07930ff91185e1ab93f4f3`):

| where `com.termux` lives | occurrences | files |
|---|---|---|
| ELF `.rodata` | 443 | 122 |
| ELF `.dynstr` | 355 | 325 |
| text files (scripts, dpkg lists, configs) | 9190 | 344 |
| `SYMLINKS.txt` targets | 20 | 1 |
| ELF `.debug_line` | 10 | 6 |
| **total** | **10018** | **670** |

326 ELF files in that zip, all with `.interp` = `/system/bin/linker64`, so the
loader is not the problem: the compiled-in prefix is.

## Alternatives considered

1. **Rewrite the prefix in place in the upstream zip.** Rejected on measurement:
   the new prefix is longer, `.rodata` and `.dynstr` entries have no slack, and
   670 files carry the old string. Truncating or moving string table entries
   breaks offsets; there is no safe in-place patch for a longer path.
2. **`patchelf` the ELF files and sed the text files.** This can fix `.dynstr`
   (RPATH/RUNPATH) and could in principle add a new DT_RPATH, but it cannot
   change the prefix the program was configured with (`--prefix`, `PREFIX` in
   scripts baked into `configure`-time constants, `$PREFIX` defaults inside
   shell functions, dpkg's own recorded paths). Packages also compute paths at
   build time from `TERMUX_PREFIX`, and the result must agree with what
   `apt`/`dpkg` believe, so post-processing only moves the breakage.
3. **Run the app under a bind mount / symlink from the old path.** Rejected:
   the old path belongs to a different package (`com.termux`), which may also be
   installed, and an app cannot create `/data/data/com.termux` for another
   package id.
4. **Rebuild the bootstrap from source with the new prefix.** Chosen. This is
   the path the Termux project documents for forks
   (`scripts/build-bootstraps.sh`: "It allows bootstrap archives to be easily
   built for (forked) termux apps without having to publish an apt repo first").
   The prefix is a single build property, `TERMUX_APP__PACKAGE_NAME` in
   `scripts/properties.sh`, from which `TERMUX_APP__DATA_DIR`, `TERMUX__ROOTFS`
   and `TERMUX__PREFIX` are derived; every package then compiles against it.

## Sources

- App fork: <https://github.com/ym2632600/soundness-termux>
  (contract: `app/build.gradle` `downloadBootstraps` / `downloadBootstrap`,
  `app/src/main/cpp/Android.mk`, `app/src/main/java/com/termux/app/TermuxInstaller.java`)
- Package recipes and build scripts:
  <https://github.com/termux/termux-packages>, pinned to
  `17e86bdd15d120aa235e9dfe049ad57a95f9284b` (`TERMUX_PACKAGES_COMMIT` in the workflow)
- Builder image: `ghcr.io/termux/package-builder:latest` (the image Termux's own
  CI uses; digest is recorded in `dist/evidence/builder-image.txt`)

## How the build works

`.github/workflows/build-bootstrap-aarch64.yml`, on `ubuntu-latest`:

1. downloads the upstream zip and measures it (the "before" table);
2. clones termux-packages at the pinned commit;
3. changes one line of `scripts/properties.sh`:
   `TERMUX_APP__PACKAGE_NAME="com.termux"` -> `TERMUX_APP__PACKAGE_NAME="dev.soundness.harness"`;
4. pulls `ghcr.io/termux/package-builder:latest` and runs
   `./scripts/run-docker.sh ./scripts/build-bootstraps.sh --architectures aarch64`
   inside it, which builds the ~40 bootstrap packages from source and assembles
   the zip;
5. measures the new zip (`scripts/verify_bootstrap.py`), records what still
   points at the old world, and commits `dist/` back to the branch.

Nothing is published as a release or a tag. The zip is a file in the repo tree.

## Reproduce it

Locally, on any x86_64 Linux with Docker:

```bash
git clone https://github.com/termux/termux-packages
cd termux-packages
git checkout 17e86bdd15d120aa235e9dfe049ad57a95f9284b
sed -i 's|^TERMUX_APP__PACKAGE_NAME="com.termux"|TERMUX_APP__PACKAGE_NAME="dev.soundness.harness"|' scripts/properties.sh
./scripts/run-docker.sh ./scripts/build-bootstraps.sh --architectures aarch64
# result: ./bootstrap-aarch64.zip
python3 /path/to/scripts/verify_bootstrap.py bootstrap-aarch64.zip
```

On GitHub, push to `main` or run the `build-bootstrap-aarch64` workflow
manually. Expect roughly an hour on a hosted runner for aarch64 alone.

Other ABIs: add them to `--architectures` (`arm`, `i686`, `x86_64`). Each one is
a full rebuild of the same package set, so four ABIs is roughly four times the
compute and produces `bootstrap-{arm,i686,x86_64}.zip` as well. The phone is
aarch64; the other three are only needed if the APK is distributed beyond it.

## What this does not fix

The rebuilt bootstrap is still a Termux bootstrap. Its `apt` sources point at
`packages.termux.dev`, which serves packages built for
`/data/data/com.termux/files/usr`; installing from it would drop
wrong-prefix binaries into the new prefix. `dist/evidence/old-world.md` lists
what the build found. Fixing that means publishing an apt repository of these
packages (built the same way, with the same prefix) and pointing
`etc/apt/sources.list` at it, which needs a host and a signing key.
