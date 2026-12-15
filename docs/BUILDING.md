# Building and checking the compatibility package

Python 3.10+ and its standard library are sufficient to package the existing
tested wrapper. Native compilation additionally requires Zig and LLD.

## Package the exact tested runtime binaries

From the repository root:

```sh
python tools/build_driver.py --download-upstream --output dist/Android10-Turnip-26.3.0-compat.zip
python tools/verify_package.py dist/Android10-Turnip-26.3.0-compat.zip --require-tested-binaries
```

The downloader accepts only the release pinned in `driver.json`, verifies its
archive and driver SHA-256, and combines it with the included tested wrapper.
Alternatively, supply a previously downloaded upstream ZIP with
`--upstream-archive PATH` in place of `--download-upstream`.

`SHA256SUMS.txt` is written beside the ZIP. The archive includes the compatibility
source, package tools, documentation, provenance, and upstream license notices.
ZIP member order, timestamps, and permissions are fixed; compressed ZIP bytes
can still vary between Python/zlib versions. Runtime payload checksums remain
the authoritative comparison with the phone-tested binaries.

The verifier checks the pinned driver and source hashes, optional exact wrapper
hash, AArch64 shared-library format, wrapper dependencies, C11 import coverage,
`LIBC_R` symbol versions, metadata, license/source inclusion, and absence of
extra shared libraries such as a device libc. It does not emulate Android.

## Package the Turnip 27 / TurnipZ driver pack (`v1.2.0`)

Download the three pinned upstream ZIPs (`TurnipZ-0.5.0.zip`, `Turnip_v27.0.0-R4.zip`,
`Turnip_v27.0.0-R4-Unified.zip`) into a single input directory, then run:

```sh
python tools/build_driver_pack.py INPUT_DIRECTORY --output dist/v1.2.0
```

This verifies the upstream archive SHA-256 hashes, confirms the 14 `LIBC_R` C11
imports match `prebuilt/libdd_turnip_android10.so`, and writes the three
Android 10 ZIPs plus `SHA256SUMS.txt`.

## Compile the wrapper from source

The phone-tested build used **Zig 0.13.0** and Android SDK **build-tools 34.0.0**
`lld-bin/lld` (`lld.exe` on Windows). It did not rebuild Mesa.

Obtain the unmodified AArch64 Android 10 Bionic `libc.so` from your own device or
matching system image as a local link-time ABI reference. With an authorized ADB
connection, an Android 10 device commonly permits:

```sh
adb pull /apex/com.android.runtime/lib64/bionic/libc.so .build/android10-libc.so
```

Create `.build` first if needed. Some ROMs use a different path. The reference
must be Android/Bionic AArch64, not a desktop Linux glibc library. Do not replace
the phone's system libc. The builder never adds this file to the ZIP.

Pass the three native build arguments together:

```sh
python tools/build_driver.py --download-upstream --zig PATH_TO_ZIG --lld PATH_TO_LLD --android-libc PATH_TO_ANDROID10_LIBC --output dist/source-build.zip
python tools/verify_package.py dist/source-build.zip
```

Compilation is freestanding and uses Android LP64 types defined in the source.
The linker retains the original Turnip and `libc.so` as dependencies and exports
only the shim's C11 functions under `LIBC_R`. Output objects and caches are kept
under `.build/`, which is ignored by Git.

Provenance records whether the compiled wrapper matches the phone-tested binary.
A different compiler/linker or ABI reference can change binary bytes. A source
build passing the static verifier still needs a fresh Android loader/device test.
The publication-time rebuild with the original toolchain produced identical
`.text` bytes to the phone-tested wrapper; debug information and symbol-table
offsets differed because it was compiled from a different local directory.
The implementation intentionally covers this pinned driver's imports, not the
entire C11 threads API or every possible Mesa driver.

## Android smoke test

`compat/threads_test.c` includes the production implementation and executes its
checks in a shared-library constructor. It aborts on failure and prints
`DROIDDECK_C11_SELFTEST_OK` on success. Compile it separately from the driver:

```sh
zig cc -target aarch64-linux-android -ffreestanding -nostdinc -fPIC -O2 -Wall -Wextra -Werror -c compat/threads_test.c -o .build/threads_test.o
lld -flavor gnu -shared -soname libdd_c11_test.so -z max-page-size=16384 --hash-style=both --no-as-needed PATH_TO_ANDROID10_LIBC .build/threads_test.o -o .build/libdd_c11_test.so
```

Use your explicit Zig/LLD executable paths as above if they are not on `PATH`.
Compile `compat/DroidDeckCompatProbe.java` with a JDK and convert the class to
DEX with Android SDK `d8`:

```sh
javac --release 8 -d .build compat/DroidDeckCompatProbe.java
d8 --min-api 29 --output .build .build/DroidDeckCompatProbe.class
```

On a test phone with USB debugging authorized, copy the DEX, test library,
wrapper, and pinned upstream driver to a dedicated writable directory such as
`/data/local/tmp/dd-turnip-compat`. Set `CLASSPATH` and `LD_LIBRARY_PATH` to that
directory and invoke:

```sh
dalvikvm DroidDeckCompatProbe /data/local/tmp/dd-turnip-compat/libdd_c11_test.so /data/local/tmp/dd-turnip-compat/libdd_turnip_android10.so
```

Run a **separate new process** loading only the wrapper to check that the test
library was not supplying its symbols. `LOAD_OK` proves loading only; Vulkan
device creation and actual DroidDeck frame imports need application testing.
No root access or DroidDeck debugging-tools setting was required in the original
loader test. The project does not install anything onto a phone automatically.

## CI scope

GitHub Actions downloads the pinned upstream release, packages it with the tested
wrapper, and checks the resulting ELF metadata and integrity. This is an artifact
check on a Linux runner. It is not a phone test, graphics conformance test, or
game-performance benchmark.
