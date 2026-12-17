# soundness-bootstrap

Builds the Termux bootstrap archive that the Soundness app
(`ym2632600/soundness-termux`, package id `dev.soundness.harness`) needs, and the
apt repository that archive installs from.

Status: both are built and published as of 2026-12-17.

- Bootstrap: `dist/bootstrap-aarch64.zip`, 36,744,826 bytes, sha256
  `30c337704a02bd70e52b791418854302c615d01a564deaa343f8298e1b3c5ada`, 3689 entries, 342 ELF files, built from 288 `.deb` files
  compiled from termux-packages `17e86bdd`.
- Repository: <https://ym2632600.github.io/soundness-bootstrap/>, 288 packages
  indexed, index signed Thu, 17 Dec 2026 20:07:31 UTC, public key shipped inside the bootstrap.
- Every path in the archive points at
  `/data/data/dev.soundness.harness/files/usr`. What is left of `com.termux` in
  the archive is 5 occurrences in 4 files: four Java class
  names, which have to stay, and one comment in `etc/apt/sources.list` that says
  why the upstream Termux repositories are not listed.

Evidence for every claim here is committed under `dist/evidence/`, produced by
the build that made the artifact.

## Result

Measured on the produced zip against the upstream zip the app uses today:

| | upstream (`com.termux`) | rebuilt (`dev.soundness.harness`) |
|---|---|---|
| zip size | 30,542,758 B | 36,744,826 B |
| entries | 3,368 | 3689 |
| ELF files | 326 | 342 |
| `com.termux` in ELF `.rodata` | 443 (122 files) | 0 |
| `com.termux` in ELF `.dynstr` | 355 (325 files) | 0 |
| `com.termux` in symlink targets | 20 | 0 |
| `com.termux` in text files | 9,190 (344 files) | 5 (4 files) |
| packages installed | 79 | 84 |

The five remaining occurrences are not paths: `com.termux.app.TermuxActivity` and
`com.termux.app.TermuxService` in a termux-core test script, `com.termux.termuxam.Am`
in `bin/am` and `bin/termux-reset`, and the explanatory comment in
`etc/apt/sources.list`. The Java class names have to stay because the app keeps
its Java namespace at `com.termux` on purpose.

`bin/pkg`, `bin/login`, `bin/termux-change-repo`, `bin/termux-reset` and the rest
of `termux-tools` were the hard part: they do not take the prefix from
`@TERMUX_PREFIX@`. `termux-tools`' `configure.ac` reads `TERMUX_APP_PACKAGE`,
`TERMUX_BASE_DIR`, `TERMUX_CACHE_DIR` and `TERMUX_ANDROID_HOME` from the
environment and falls back to `com.termux`, and `properties.sh` defines those
variables without exporting them. `patches/0002` exports them; `patches/0001`
rewrites literal `/data/data/com.termux` strings in each package's extracted
source. Without those two patches a rebuild still leaves 101 occurrences in 21
files, `pkg` included, which is the half-broken shell this repo exists to avoid.

## The package repository

`pkg install` and `apt install` inside the app talk to a repository this repo
builds and publishes:

    deb https://ym2632600.github.io/soundness-bootstrap/ stable main

That line is in `etc/apt/sources.list` inside the zip, put there by
`patches/0004` rewriting `packages/apt/build.sh:77`. The upstream Termux
repositories are deliberately not listed: their packages are compiled for
`/data/data/com.termux/files/usr` and installing them into this prefix would
produce binaries looking in the other app's directory.

- What it serves: 288 packages, which is the bootstrap set plus the packages
  named in `packages.list` (git, openssh, rsync, wget, tree, htop, tmux, jq, vim). The runtime closure of those,
  79 packages, is verified to carry only the new prefix.
- Adding a package: one line in `packages.list`. The build compiles whatever is
  listed, indexes every `.deb` it produced, and the next run serves it. Nothing
  else changes.
- Signing: one RSA-4096 key, no expiry, uid `Soundness Archive Signing Key`. The
  `Release` and `InRelease` files are signed with it. Its public half is
  `keys/soundness-archive-keyring.asc`, installed into the bootstrap by
  `patches/0003` at the same place the Termux keys live, and symlinked into
  `etc/apt/trusted.gpg.d` by the keyring recipe's own loop, so apt trusts the
  repository with no step on the device. The private key is a repository secret
  and appears nowhere in the tree or the archive.
- Hosting: GitHub Pages on the `gh-pages` branch, no cost, no credentials. The
  published site is about 175 MB of `.deb` files today. Pages limits that matter:
  1 GB published site, 100 GB a month of bandwidth, 100 MB per file. A second
  tranche of packages will fit, a full mirror will not.

"Private mirror" here means ours, not access controlled. Anyone with the URL can
read the repository, and that is deliberate: apt has to refresh on every `pkg`
command, and a credential on the device would be a secret inside the app that
could leak. Making it access controlled would need a token minted per device and
a server in front of the repository to check it, which means a server that can
be down, a secret in the artifact, and a way to revoke it. The repository holds
only packages built from public sources, so there is nothing to protect beyond
the URL.

## Consuming it

The app's `downloadBootstrap` keeps a local zip whose sha256 matches the expected
checksum and only downloads when it does not, so consuming this artifact is two
changes in `app/build.gradle`:

1. commit the zip at `app/src/main/cpp/bootstrap-aarch64.zip`;
2. replace the aarch64 checksum on the `downloadBootstrap("aarch64", ...)` line
   with `30c337704a02bd70e52b791418854302c615d01a564deaa343f8298e1b3c5ada`.

`reprefixBootstraps` can stay: `tools/reprefix_bootstrap.py` only rewrites a
`DT_RUNPATH` entry that starts with the old prefix and text that contains it, so
on this zip it finds nothing and changes nothing. It is not a fix for anything in
this artifact.

The app must also stay restricted to `arm64-v8a`, because only aarch64 is built
here. Adding an ABI is the same run with a different `--architectures` value and a
matching `Packages` index for that architecture.

## What is not verified yet

Everything above is measured on files: the archive, the debs, the index, the
signature. What has not happened is a run on the phone. Until the app ships this
zip and someone runs `pkg update && pkg install` in it, these are unverified:

- that the app's unpack of the archive into its data directory produces a working
  `dpkg` database on Android, and that the `postinst` scripts run there;
- that `apt` on the device accepts the `Release` signature with the keyring this
  archive ships (verified here with the same key and the same client, on x86_64
  with the aarch64 architecture forced);
- that a package installed from the repository at run time has every path it
  needs in the new prefix, which is checked statically for the closure but only
  exercised for real once something is installed.

The first two are the ones worth watching on the first run: `pkg update` prints
`NO_PUBKEY` if the keyring did not land, and `dpkg` complains immediately if the
database did not.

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
5. **Point the bootstrap at the upstream Termux repositories.** Rejected: every
   package there is compiled for the old prefix, so `pkg install` would report
   success and leave binaries looking in the other app's directory.

## Sources

- App fork: <https://github.com/ym2632600/soundness-termux>
  (contract: `app/build.gradle` `downloadBootstraps` / `downloadBootstrap`,
  `app/src/main/cpp/Android.mk`,
  `app/src/main/java/com/termux/app/TermuxInstaller.java`)
- Package recipes and build scripts:
  <https://github.com/termux/termux-packages>, pinned to
  `17e86bdd15d120aa235e9dfe049ad57a95f9284b` (`TERMUX_PACKAGES_COMMIT` in the
  workflow)
- Builder image: `ghcr.io/termux/package-builder:latest` (the image Termux's own
  CI uses; digest is recorded in `dist/evidence/builder-image.txt`)
- Vendored source tarballs: <https://github.com/ym2632600/soundness-bootstrap/releases/tag/sources-v1>

## How the build works

`.github/workflows/build-bootstrap-aarch64.yml`, on `ubuntu-latest`:

1. downloads the upstream zip and measures it (the "before" table);
2. clones termux-packages at the pinned commit;
3. puts the vendored source tarballs in place from the `sources-v1` release, so
   the build does not depend on a mirror answering. Every tarball is checked
   against the sha256 its recipe pins; one that fails is discarded, never used;
4. changes one line of `scripts/properties.sh`:
   `TERMUX_APP__PACKAGE_NAME="com.termux"` -> `"dev.soundness.harness"`, applies
   the patches in `patches/`, and installs the repository public key into the
   keyring recipe;
5. rewrites every hardcoded GNU mirror URL in the recipes to a placeholder.
   Each build attempt then picks a mirror that can actually deliver a file
   (`scripts/pick_gnu_mirror.sh`, which downloads a real tarball from eight
   mirrors in parallel) and points the placeholder at it. That only matters for
   a tarball that is not vendored yet;
6. pulls `ghcr.io/termux/package-builder:latest` and runs
   `./scripts/build-bootstraps.sh --architectures aarch64 --add libcurl
   --add liblzma` inside it, which builds the bootstrap packages and their build
   dependencies from source;
7. builds the packages named in `packages.list` the same way;
8. builds a signed apt repository from every `.deb` those two steps produced,
   and publishes it to the `gh-pages` branch;
9. runs `./scripts/generate-bootstraps.sh --architectures aarch64 --repository
   file://$PWD/repo`, which resolves the runtime dependency closure from the
   `Packages` index, so the zip carries the same package set the upstream zip
   does, not the build-only dependencies;
10. measures the new zip (`scripts/verify_bootstrap.py`), verifies the repository
    against it (`scripts/check_repo.py`), and commits `dist/` back to the branch.

Step 6's own zip is deliberately discarded: `build-bootstraps.sh` unpacks every
`.deb` in `output/`, build-only dependencies included, and that came out at
111 MB (over GitHub's 100 MB file limit) in the first successful run.

### Two caches keep a rebuild cheap

Compiling is 96% of a build: 1h 43m of a 1h 47m run, measured on the raw job log.
Both caches exist to stop paying that when nothing changed.

- **Sources.** Every tarball the build asks for is recorded, vendored to the
  `sources-v1` release as an asset named by its sha256, and listed in
  `dist/evidence/source-manifest.tsv`. Before a build the workflow downloads
  those assets with the runner token, checks each against its sha256, and puts
  them where the downloader looks, so it finds them and skips the network.
  `actions/cache` holds them too, keyed by the manifest, so a repeat build
  downloads nothing at all. Sources worth 5m 41s of a build, so this is a
  reliability fix more than a speed one: two builds were lost to a mirror that
  stopped answering mid-run.
- **Built packages.** The key is a file listing the termux-packages commit, the
  architecture, the `--add` flags, and the sha256 of `packages.list`, of
  `patches/`, of `keys/` and of this workflow, plus the builder image digest.
  Because termux-packages is pinned by commit, that commit already fixes every
  recipe, source URL and source checksum, so the key moves exactly when the
  output would. On a hit, the `.deb` files and the build markers go back into
  place and the build scripts skip every package instead of compiling it. A
  single `.deb` that fails its recorded sha256 rejects the whole cache and the
  build compiles from scratch, never a partial set.

The build state lives in host directories mounted into the container
(`build-state -> /data` for the built-package markers, `build-state/top ->
~/.termux-build` for the source cache). `~/.termux-build` has to stay where it
is: the AppArmor profile the build runs under only permits the toolchain's
fuse-overlayfs mount there.

Only aarch64 is built, because that is the phone. Adding another ABI is the same
run with a different `--architectures` value plus a matching `--repository`
layout (`dists/stable/main/binary-<arch>/Packages`); each ABI is a full rebuild
of the same package set, so four ABIs is roughly four times the runner time and
four artifacts.

Nothing is published as a release or a tag except the vendored third-party
source tarballs on `sources-v1`. The bootstrap zip is a file in the repo tree,
not a release asset.

## Reproduce it

Locally, on any x86_64 Linux with Docker and `apt-ftparchive`:

```bash
git clone https://github.com/termux/termux-packages
cd termux-packages
git checkout 17e86bdd15d120aa235e9dfe049ad57a95f9284b
sed -i 's|^TERMUX_APP__PACKAGE_NAME="com.termux"|TERMUX_APP__PACKAGE_NAME="dev.soundness.harness"|' scripts/properties.sh
for p in /path/to/soundness-bootstrap/patches/*.patch; do git apply "$p"; done
./scripts/run-docker.sh ./scripts/build-bootstraps.sh --architectures aarch64 \
  --add libcurl --add liblzma

# local apt repository from the built debs
mkdir -p ../repo/dists/stable/main/binary-aarch64
cp output/*.deb ../repo/
(cd ../repo && apt-ftparchive packages . > dists/stable/main/binary-aarch64/Packages)

# the zip, assembled from that repository
./scripts/generate-bootstraps.sh --architectures aarch64 --repository "file://$(cd ../repo && pwd)"
python3 /path/to/scripts/verify_bootstrap.py bootstrap-aarch64.zip
```

On GitHub, push to `main` or run the `build-bootstrap-aarch64` workflow
manually. A cold build takes about 1h 45m on a hosted runner; a build with both
caches warm takes minutes, because nothing is compiled.
