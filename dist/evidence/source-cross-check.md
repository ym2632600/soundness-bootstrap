# Where the vendored checksums come from

The manifest `dist/evidence/source-manifest.tsv` lists 193 sources, each with the
sha256 its recipe pins in termux-packages at commit `17e86bdd`. That value is
enforced twice on every build: by `termux_download` when the file is fetched, and
again by the vendoring step before anything is uploaded.

An independent check means comparing against something the upstream project
publishes itself. What was actually done:

- The 24 GNU tarballs in the manifest do not have a published `.sha256` file in
  the GNU tree; GNU publishes a GPG `.sig` next to each tarball instead
  (`https://ftp.gnu.org/gnu/mpfr/mpfr-4.2.2.tar.xz.sig` and so on). Verified
  against `https://ftp.gnu.org/gnu/gnu-keyring.gpg` (619 keys).
- Six of the 24 were verified end to end on 2026-12-17: the tarball downloaded
  from ftp.gnu.org, its `.sig` checked with the GNU keyring, and its sha256
  compared with the manifest. All six passed both checks:

      mpfr-4.2.2.tar.xz     b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01
      gmp-6.3.0.tar.xz      a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898
      sed-4.10.tar.xz       b8e72182b2ec96a3574e2998c47b7aaa64cc20ce000d8e9ac313cc07cecf28c7
      patch-2.8.1.tar.xz    3240c7959c5347c8ed347e3c4201c0337bf4240d5cf09d68889e58eeaba30e17
      tar-1.35.tar.xz       4d62ff37342ec7aed748535323930c7cf94acf71c3591882b26a7ea50f3edc16
      coreutils-9.12.tar.xz a480198559733e9b3da999e90543ac6f888a2caa544d8d664c5a1f17e528e210

- The other 18 GNU tarballs, and every non-GNU source in the manifest, carry the
  termux-packages pinned sha256 only. That is the value the Termux project
  maintains for each recipe and the one this build enforces; it is not an
  independent publication by the upstream project, and this file does not claim
  it is.
- Five sources were not vendored at all because their recipe pins no checksum:
  doxygen, libfmt10, libspdlog1.15, libtasn1-bin and libxapian30, all Ubuntu
  host tools the build installs to run doxygen. They are listed in
  `source-unverified.md` and still come from the network on a cold build. They
  are build-time tools and are not in the artifact.
