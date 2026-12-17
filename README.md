# soundness-bootstrap

Builds the Termux bootstrap archive that the Soundness app
(`ym2632600/soundness-termux`, package id `dev.soundness.harness`) needs, and
measures it.

Status: done. `dist/bootstrap-aarch64.zip` is the artifact: 36,743,191 bytes,
sha256 `851971dc15ad9872d0841de304afa3f554a0debe5ad5fb6946fa9887ad8bb5e7`,
built 2026-12-17 from termux-packages `17e86bdd`. Every path in it points at
`/data/data/dev.soundness.harness/files/usr`; the only `com.termux` left in the
whole archive is four Java class names, which must stay as they are. Evidence
and logs are in `dist/evidence/`.

## Result

Measured on the produced zip against the upstream zip the app uses today:

| | upstream (`com.termux`) | rebuilt (`dev.soundness.harness`) |
|---|---|---|
| zip size | 30,542,758 B | 36,743,191 B |
| entries | 3,368 | 3,688 |
| ELF files | 326 | 342 |
| `com.termux` in ELF `.rodata` | 443 (122 files) | 0 |
| `com.termux` in ELF `.dynstr` | 355 (325 files) | 0 |
| `com.termux` in symlink targets | 20 | 0 |
| `com.termux` in text files | 9,190 (344 files) | 4 (3 files) |
| packages installed | 79 | 84 |

The four remaining occurrences are not paths: `com.termux.app.TermuxActivity` and
`com.termux.app.TermuxService` in a termux-core test script, and
`com.termux.termuxam.Am` in `bin/am` and `bin/termux-reset`. Those are Java class
names inside the APK, and the identity branch keeps the Java namespace at
`com.termux` on purpose, so they are correct.

`bin/pkg`, `bin/login`, `bin/termux-change-repo`, `bin/termux-reset` and the rest
of `termux-tools` were the hard part: they do not take the prefix from
`@TERMUX_PREFIX@`. `termux-tools`' `configure.ac` reads `TERMUX_APP_PACKAGE`,
`TERMUX_BASE_DIR`, `TERMUX_CACHE_DIR` and `TERMUX_ANDROID_HOME` from the
environment and falls back to `com.termux`, and `properties.sh` defines those
variables without exporting them. `patches/0002` exports them; `patches/0001`
rewrites literal `/data/data/com.termux` strings in each package's extracted
source. Without those two patches a rebuild still leaves 101 occurrences in 21
files, `pkg` included, which is the half-broken shell this repo exists to avoid.

## Consuming it

The app's `downloadBootstrap` keeps a local zip whose sha256 matches the expected
checksum and only downloads when it does not, so consuming this artifact is two
changes in `app/build.gradle`:

1. commit the zip at `app/src/main/cpp/bootstrap-aarch64.zip`;
2. replace the aarch64 checksum on the `downloadBootstrap("aarch64", ...)` line
   with `851971dc15ad9872d0841de304afa3f554a0debe5ad5fb6946fa9887ad8bb5e7`.

`reprefixBootstraps` can stay: `tools/reprefix_bootstrap.py` only rewrites a
`DT_RUNPATH` entry that starts with the old prefix and text that contains it, so
on this zip it finds nothing and changes nothing. It is not a fix for anything in
this artifact.

The app must also stay restricted to `arm64-v8a`, because only aarch64 is built
here. Adding an ABI is the same run with a different `--architectures` value and a
matching `Packages` index for that architecture.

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
   `TERMUX_APP__PACKAGE_NAME="com.termux"` -> `TERMUX_APP__PACKAGE_NAME="dev.soundness.harness"`,
   and redirects `mirrors.kernel.org/gnu` downloads to `ftp.gnu.org` (that host
   stopped answering on 2026-12-17; same files, same checksums);
4. pulls `ghcr.io/termux/package-builder:latest` and runs
   `./scripts/run-docker.sh ./scripts/build-bootstraps.sh --architectures aarch64
   --add curl --add xz-utils --add bzip2` inside it, which builds the bootstrap
   packages and their build dependencies from source and leaves the `.deb` files
   in `termux-packages/output/`;
5. builds a local apt repository from those debs with `apt-ftparchive`, then runs
   the script Termux uses for its own published archives,
   `./scripts/generate-bootstraps.sh --architectures aarch64 --repository
   file://$PWD/repo`. That resolves the runtime dependency closure from the
   `Packages` index, so the zip carries the same package set the upstream zip
   does, not the build-only dependencies;
6. measures the new zip (`scripts/verify_bootstrap.py`), records what still
   points at the old world, and commits `dist/` back to the branch.

Step 4's own zip is deliberately discarded: `build-bootstraps.sh` unpacks every
`.deb` in `output/`, build-only dependencies included, and that came out at
111 MB (over GitHub's 100 MB file limit) in the first successful run.

Only aarch64 is built, because that is the phone. Adding another ABI is the same
run with a different `--architectures` value plus a matching `--repository`
layout (`dists/stable/main/binary-<arch>/Packages`); each ABI is a full rebuild
of the same package set, so four ABIs is roughly four times the runner time and
four artifacts.

Nothing is published as a release or a tag. The zip is a file in the repo tree.

## Reproduce it

Locally, on any x86_64 Linux with Docker and `apt-ftparchive`:

```bash
git clone https://github.com/termux/termux-packages
cd termux-packages
git checkout 17e86bdd15d120aa235e9dfe049ad57a95f9284b
sed -i 's|^TERMUX_APP__PACKAGE_NAME="com.termux"|TERMUX_APP__PACKAGE_NAME="dev.soundness.harness"|' scripts/properties.sh
grep -rl 'mirrors\.kernel\.org/gnu/' packages/ root-packages/ x11-packages/ \
  | xargs sed -i 's|https://mirrors\.kernel\.org/gnu/|https://ftp.gnu.org/gnu/|g'
./scripts/run-docker.sh ./scripts/build-bootstraps.sh --architectures aarch64 \
  --add curl --add xz-utils --add bzip2

# local apt repository from the built debs
mkdir -p ../repo/dists/stable/main/binary-aarch64
cp output/*.deb ../repo/
(cd ../repo && apt-ftparchive packages . > dists/stable/main/binary-aarch64/Packages)

# the zip, assembled from that repository
./scripts/generate-bootstraps.sh --architectures aarch64 --repository "file://$(cd ../repo && pwd)"
# result: ./bootstrap-aarch64.zip
python3 /path/to/scripts/verify_bootstrap.py bootstrap-aarch64.zip
```

On GitHub, push to `main` or run the `build-bootstrap-aarch64` workflow
manually. Expect roughly an hour on a hosted runner for aarch64 alone.

Other ABIs: see the note under "How the build works". The phone is aarch64, and
the app is restricted to arm64-v8a, so the other three are not built.

## What this does not fix

The rebuilt bootstrap is still a Termux bootstrap. Its `apt` sources point at
`packages.termux.dev`, which serves packages built for
`/data/data/com.termux/files/usr`; installing from it would drop
wrong-prefix binaries into the new prefix. `dist/evidence/old-world.md` lists
what the build found. Fixing that means publishing an apt repository of these
packages (built the same way, with the same prefix) and pointing
`etc/apt/sources.list` at it, which needs a host and a signing key.
