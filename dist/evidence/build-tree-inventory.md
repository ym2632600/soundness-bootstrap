# com.termux references in the termux-packages build tree

## scripts/properties.sh
```
465:# Default value: `com.termux`
467:TERMUX_APP__PACKAGE_NAME="com.termux"
486:# Default value: `/data/data/com.termux`
534:# Default value: `/data/data/com.termux/termux`
558:# Default value: `/data/data/com.termux/termux/core`
585:# Default value: `/data/data/com.termux/termux/app`
624:# Default value: `/data/data/com.termux/termux/app/i`
671:# Default value: `/data/data/com.termux/termux/app/u`
784:# Default value: `/data/data/com.termux/files`
835:# Default value: `/data/data/com.termux/files/home`
846:# Default value: `/data/data/com.termux/files/home/.termux`
945:# Default value: `/data/data/com.termux/files/usr`
966:# Default value: `/data/data/com.termux/files/usr`
988:# Default value: `/data/data/com.termux/files/usr/glibc`
1093:# Default value: `/data/data/com.termux/files/usr/bin`
1109:# Default value: `/data/data/com.termux/files/usr/etc`
1125:# Default value: `/data/data/com.termux/files/usr/include`
1140:# Default value: `/data/data/com.termux/files/usr/include32`
1155:# Default value: `/data/data/com.termux/files/usr/include` (`$TERMUX__PREFIX__BASE_INCLUDE_DIR`)
1171:# Default value: `/data/data/com.termux/files/usr/lib`
1186:# Default value: `/data/data/com.termux/files/usr/lib32`
1203:# Default value: `/data/data/com.termux/files/usr/lib` (`$TERMUX__PREFIX__BASE_LIB_DIR`)
1219:# Default value: `/data/data/com.termux/files/usr/libexec`
1235:# Default value: `/data/data/com.termux/files/usr/opt`
1251:# Default value: `/data/data/com.termux/files/usr/share`
1267:# Default value: `/data/data/com.termux/files/usr/var`
1296:# Default value: `/data/data/com.termux/files/usr/tmp`
1316:# Default value: `/data/data/com.termux/files/usr/etc/profile.d`
1324:# Default value: `/data/data/com.termux/files/usr/etc/termux`
1372:# Default value: `/data/data/com.termux/cache`
1390:# Default value: `/data/data/com.termux/files/usr/etc/termux/termux-bootstrap`
1405:# Default value: `/data/data/com.termux/files/usr/etc/termux/termux-bootstrap/second-stage`
1849:# Default value: `com.termux`
1851:TERMUX_APP__NAMESPACE="com.termux"
1860:# Default value: `/data/data/com.termux/termux/app/i/termux`
1874:# Default value: `com.termux.app.TermuxActivity`
1887:# Default value: `com.termux.app.TermuxService`
1901:# Default value: `com.termux.app.RunCommandService`
1916:# Default value: `com.termux.app.TermuxOpenReceiver`
1927:# Default value: `/data/data/com.termux/termux/app/i/termux/termux-apps-info.env`
1935:# Default value: `/data/data/com.termux/termux/app/i/termux/termux-apps-info.json`
1943:# Default value: `/data/data/com.termux/termux/app/i/termux/termux-am`
1967:# Default value: `com.termux.api`
1969:TERMUX_API_APP__PACKAGE_NAME="com.termux.api"
2019:# Default value: `com.termux.api`
2021:TERMUX_API_APP__NAMESPACE="com.termux.api"
2030:# Default value: `/data/data/com.termux/termux/app/i/termuxapi`
2046:# Default value: `com.termux.api.TermuxApiReceiver`
2140:# Constant value: `com.termux.termuxam`
2142:TERMUX_AM_APP__NAMESPACE="com.termux.termuxam"
2156:# Default value: `com.termux.termuxam.Am`
2183:TERMUX_REPO_APP__PACKAGE_NAME="com.termux"
2184:TERMUX_REPO_APP__DATA_DIR="/data/data/com.termux"
2185:TERMUX_REPO__CORE_DIR="/data/data/com.termux/termux/core"
2186:TERMUX_REPO__APPS_DIR="/data/data/com.termux/termux/app"
2187:TERMUX_REPO__ROOTFS="/data/data/com.termux/files"
2188:TERMUX_REPO__HOME="/data/data/com.termux/files/home"
2189:TERMUX_REPO__PREFIX="/data/data/com.termux/files/usr"
2233:CGCT_DEFAULT_PREFIX="/data/data/com.termux/files/usr/glibc"
2236:export CGCT_DIR="/data/data/com.termux/cgct"
```

## files under scripts/ mentioning com.termux: 4
```
scripts/test-runner.sh
scripts/build/termux_step_setup_cgct_environment.sh
scripts/build-bootstraps.sh
scripts/properties.sh
```

## package recipes mentioning com.termux: 9
```
packages/alpine/build.sh:70:	echo "openssl req -x509 -newkey rsa:2048 -keyout \$HOME/.alpine-smime/.pwd/MasterPassword.key -out \$HOME/.alpine-smime/.pwd/MasterPassword.crt -days 10000 -nodes -subj '/C=US/ST=dont/L=use/O=this Name/OU=for/CN=anything.com.termux'" >> postinst
packages/cpptrace/build.sh:20:	# >>> referenced by /data/data/com.termux/files/usr/lib/libcpptrace.so.1.0.4
packages/faust/build.sh:79:	# "/data/data/com.termux/files/data/data/com.termux/files/usr"
packages/gst-plugins-good/build.sh:11:# /bin/bash: line 1: /data/data/com.termux/files/usr/lib/qt6/moc: cannot execute binary file: Exec format error
packages/libseat/build.sh:11:# Exec format error: '/data/data/com.termux/files/usr/bin/scdoc'
packages/nlohmann-json/build.sh:14:# /home/builder/.termux-build/_cache/android-r23b-api-24-v6/bin/clang++ --target=aarch64-none-linux-android --gcc-toolchain=/home/builder/.termux-build/_cache/android-r23b-api-24-v6 --sysroot=/home/builder/.termux-build/_cache/android-r23b-api-24-v6/sysroot  -I/home/builder/.termux-build/nlohmann-json/src/test/thirdparty/doctest -fstack-protector-strong -Oz --target=aarch64-linux-android24  -I/data/data/com.termux/files/usr/include -O3 -DNDEBUG -fPIC -MD -MT test/CMakeFiles/doctest_main.dir/src/unit.cpp.o -MF test/CMakeFiles/doctest_main.dir/src/unit.cpp.o.d -o test/CMakeFiles/doctest_main.dir/src/unit.cpp.o -c /home/builder/.termux-build/nlohmann-json/src/test/src/unit.cpp
packages/oma/build.sh:37:	# hardcoded upstream both /data/data/com.termux/files/usr and /data/data/com.termux/cache
packages/pinentry/build.sh:11:# /bin/bash: line 1: /data/data/com.termux/files/usr/lib/qt6/moc: cannot execute binary file: Exec format error
packages/rust/build.sh:93:	# string 'com.termux' throughout the repository
```
