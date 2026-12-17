# Verification

## sources.list inside the bootstrap
```
# The Soundness package repository: the Termux packages rebuilt for
# /data/data/dev.soundness.harness/files/usr. Public and readable without
# credentials, which is what apt needs on every refresh.
deb https://ym2632600.github.io/soundness-bootstrap/ stable main
# The upstream Termux repositories are deliberately not listed: their packages
# are built for /data/data/com.termux/files/usr and would break this prefix.
```

## repository key inside the bootstrap
```
share/termux-keyring/soundness-archive-keyring.gpg
/data/data/dev.soundness.harness/files/usr/share/termux-keyring/soundness-archive-keyring.gpg←./share/pacman/keyrings/soundness-archive-keyring.gpg
/data/data/dev.soundness.harness/files/usr/share/termux-keyring/soundness-archive-keyring.gpg←./etc/apt/trusted.gpg.d/soundness-archive-keyring.gpg
```

## Release signature
```
gpg: Signature made Thu Dec 17 20:07:31 2026 UTC
gpg:                using RSA key D20C1E96877F4CF30D294E33ED5CEA55707B1E9B
gpg: Good signature from "Soundness Archive Signing Key <ym2632600@users.noreply.github.com>" [unknown]
gpg: WARNING: This key is not certified with a trusted signature!
gpg:          There is no indication that the signature belongs to the owner.
```

## build mode
```
- cache was: hit (packages restored, not compiled)
```

## dependency resolution and payload check
```
packages in index: 288
requested: termux-tools git openssh rsync wget tree htop tmux jq vim
dependency closure: 79 packages
every dependency in the closure is present in the index
old-prefix occurrences across the closure: 0
problems: 0
RESULT: PASS - every package in the closure matches the index and carries only the new prefix
```
