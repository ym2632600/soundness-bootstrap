# Built-package cache

Hit. Key: debs-c9d14558bb94218886a813621269284b7635de8838657beb2a4a1a1a62f0c408

- debs restored into termux-packages/output: 288
- build markers restored: 213
- every restored deb matched the sha256 recorded when it was built

The build scripts treat a package as done when its marker holds the current
version, so a package restored here is skipped instead of compiled.
