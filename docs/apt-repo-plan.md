# Scoped plan: an apt repository for the Soundness prefix

Status: shipped 2026-12-17. Option 1 below is what was built. This file keeps the
planning that got there, with the measured numbers filled in.

## What shipped

- Repository: <https://ym2632600.github.io/soundness-bootstrap/>, served from the
  `gh-pages` branch of this repo by GitHub Pages. No credentials, no cost.
- Index: 288 packages, `dists/stable/main/binary-aarch64/Packages`, signed
  `Release` and `InRelease`. One RSA-4096 key, no expiry, uid
  `Soundness Archive Signing Key`, public half shipped in the bootstrap at
  `share/termux-keyring/soundness-archive-keyring.gpg` and symlinked into
  `etc/apt/trusted.gpg.d` by the keyring recipe itself.
- Package set: the bootstrap set plus the packages named in `packages.list`
  (tranche 1: git, openssh, rsync, wget, tree, htop, tmux, jq, vim). The runtime
  closure of `termux-tools` plus those, 79 packages, is verified to carry only
  `/data/data/dev.soundness.harness/files/usr` and to match the index by sha256.
- The bootstrap points at it: `etc/apt/sources.list` inside the zip is one line,
  `deb https://ym2632600.github.io/soundness-bootstrap/ stable main`, and the
  upstream Termux repositories are not listed.
- Measured cost, on `ubuntu-latest`: a cold build of the repository and the zip is
  1h 32m 18s, of which compiling is 1h 24m. A rebuild with nothing changed is
  7m 06s, because the built packages and the vendored sources come from cache and
  nothing is compiled. Both were verified the same way and both passed.
- Growth: the published site is about 175 MB. Pages allows 1 GB published and
  100 GB a month of bandwidth, so tranche 2 fits and a full mirror does not.

The rest of this file is the original plan, kept because the reasoning and the
alternatives still apply to any next tranche.

## What is wrong today

The bootstrap zip carries an apt configuration that points at the Termux
repositories. That is generated at build time by the `apt` package itself:

- `packages/apt/build.sh:77`, inside `termux_step_post_make_install()`:

  ```sh
  echo "deb https://packages-cf.termux.dev/apt/termux-main/ stable main"
  ```

  which lands in the bootstrap as `etc/apt/sources.list` (measured: the file in
  the zip is exactly those two `deb` lines, one active and one commented out).

- The same pattern in `packages/root-repo/build.sh:17`,
  `packages/x11-repo/build.sh:17`, `packages/glibc-repo/build.sh:14`, and
  `scripts/generate-bootstraps.sh:27` (which is only used when bootstraps are
  assembled from published debs rather than built from source).
- `etc/termux/mirrors/**` inside the zip lists the same hosts, and
  `bin/termux-change-repo` lets the user pick among them.

Every package in those repositories is compiled with
`TERMUX_PREFIX=/data/data/com.termux/files/usr`. So `pkg install <anything>`
in this app would unpack binaries whose compiled-in prefix belongs to the other
Termux app: `apt` would report success and the shell would then have programs
looking in `/data/data/com.termux/files/usr` for their data, libraries and
subprocesses. That is worse than an error, so the source must not point there.

Trust: `packages/termux-keyring/build.sh` installs eight public keys into
`share/termux-keyring/` and symlinks each into `etc/apt/trusted.gpg.d/`. Any
repository we publish needs its own key in that set, otherwise `apt update`
fails with `NO_PUBKEY`.

## Options

1. **Publish our own apt repository.** Rebuild packages with the new prefix,
   publish `Packages`/`Release` signed with our key, ship that key in the
   bootstrap, and rewrite `packages/apt/build.sh:77` to point at it. This is the
   only option where `pkg install` works. Cost below.
2. **Ship apt with no usable source.** Rewrite the `sources.list` line to a
   comment and say so in the terminal. `pkg install` then fails immediately with
   a clear error instead of corrupting the prefix. Cheap (one line, already
   reproducible in this workflow), but the app then has only the ~40 packages in
   the bootstrap.
3. **Vendor packages into the bootstrap instead of using apt.** Add whatever the
   app needs to `--add` when building the zip, and leave apt unused. Works
   offline, no hosting, no signing, but every added package is a full rebuild of
   the zip and the user cannot install anything themselves.

Recommendation: 2 now (it is honest and costs nothing), 1 when a curated package
set is worth hosting. 3 is only for a fixed appliance image.

## Scope of option 1

### Packages

- Floor: the bootstrap set this repo already builds. The first complete run
  compiled 191 `.deb` files for aarch64, and the bootstrap itself installs 84
  packages. Measured on one `ubuntu-latest` runner, twice: 60 min 31 s and
  42 min 37 s for the package build, ~14 s for the local apt index, ~20 s to
  assemble the zip, and 46 to 64 minutes for the whole job including the image
  pull and the setup steps. Treat 45-65 minutes per ABI as the range.
- Curated set: adding a package is one word on the build list, and each package
  pulls its own dependency tree. A set like `git python nodejs ripgrep` is
  tens of packages, so tens of minutes per rebuild.
- Full mirror: `packages/` holds 2258 recipes, `x11-packages/` 983,
  `root-packages/` 74, and each recipe can produce several `.deb` files. That is
  not one job; it is a nightly matrix, and it is what upstream's own CI does.
  At the measured rate above (191 debs in 60 minutes, and those are small
  packages) a full mirror is a many-hour job per ABI, not a 64-minute one.

### Repository layout and metadata

`repo.json` upstream describes the shape we would copy:

```json
{"packages": {"name": "termux-main", "distribution": "stable", "component": "main"}}
```

A static Debian repo needs, per distribution: `Packages` (and `.gz`), `Release`
with checksums, and `InRelease` or `Release.gpg`. `apt-ftparchive` from the
`apt-utils` package generates all of it from a directory of `.deb` files, which
is enough for a single-component repo and avoids aptly's API server that
upstream uses (`scripts/aptly_api.sh`).

### Signing

- One dedicated RSA-4096 key, no expiry, generated once:
  `gpg --batch --gen-key` with `%no-protection` only inside CI; the private key
  and passphrase go in repository secrets (`APT_GPG_PRIVATE_KEY`,
  `APT_GPG_PASSPHRASE`).
- Sign `Release` with `gpg --batch --detach-sign --armor` (and optionally
  `--clearsign` for `InRelease`).
- Ship the public key in the bootstrap: add it to
  `packages/termux-keyring/` and one line in `termux_step_make_install()`
  (`install -Dm600 "$TERMUX_PKG_BUILDER_DIR/soundness.gpg" "$GPG_SHARE_DIR"`).
  The existing loop then symlinks it into `etc/apt/trusted.gpg.d/` by itself,
  and the symlink is recorded in the zip's `SYMLINKS.txt` like the others.
- Rotation caveat: the key is compiled into every installed app, so a key change
  needs an app update. Use one long-lived key, or a long-lived offline primary
  key with rotating signing subkeys.

### Hosting without spending money

- **GitHub Pages** on a public repo: free, no card, static files, HTTPS, custom
  domain optional. Limits that matter: 1 GB published site, 100 GB/month soft
  bandwidth, 100 MB per file. The bootstrap set is ~40 debs, tens of MB, well
  inside it. A full mirror would approach the 1 GB limit.
- **Cloudflare Pages** (his Cloudflare account exists): free, no card, unlimited
  bandwidth and requests, 20 000 files per deployment, 25 MB per file. Also
  fine for a curated repo, and better if bandwidth matters.
- Both are plain HTTPS with no range-request or auth requirements, which is what
  `apt` needs.

### Work to add to this repo

All four are done, in one workflow (`.github/workflows/build-bootstrap-aarch64.yml`):

1. The package set is built from `packages.list`, one recipe name per line, in
   the same run as the bootstrap. Adding a package is one line.
2. The publish job: `apt-ftparchive packages` over the debs, a `Release` with
   Origin/Label Soundness, signed `Release.gpg` and `InRelease`, force-pushed to
   `gh-pages` with a `.nojekyll` file.
3. `patches/0003` adds the public key to the keyring recipe, `patches/0004`
   rewrites the sources.list line in `packages/apt/build.sh:77`. Both are applied
   in the ephemeral clone; nothing upstream is touched.
4. The same run rebuilds the zip, so it carries the new sources and the key.

Next tranche, if it is wanted: add recipe names to `packages.list`. Cost is the
packages themselves plus their dependency trees, roughly the same per-package
rate the cold build shows (288 packages and their build dependencies in about
84 minutes of compiling on four cores). The first build after a change is a cold
one; every build after that with the same inputs is a 7-minute rebuild.

Money: zero. The only cost is CI minutes and the maintenance of a signing key.
