# Third-party notices

## Android Open Source Project / Bionic

`compat/threads_compat.c` adapts Bionic's pre-API-30 C11 thread wrappers and LP64
pthread types. Its original 2019 AOSP copyright and BSD 2-Clause terms are
preserved in the file and in `licenses/AOSP-BSD-2-Clause.txt`.
The 2008 AOSP pthread-type header notice is additionally reproduced in
`licenses/AOSP-pthread-types-BSD-2-Clause.txt`.

Pinned sources:

- https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/bits/threads_inlines.h
- https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/bits/pthread_types.h
- https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/threads.h

## Turnip 27 / TurnipZ Driver Pack (`v1.2.0`)

The `v1.2.0` driver pack packages unmodified upstream Android binaries from two
upstream projects alongside `prebuilt/libdd_turnip_android10.so`:

- **StevenMXZ Turnip v27.0.0-R4 & R4 Unified** (`v27-r4`):
  - Release: https://github.com/StevenMXZ/Adreno-Tools-Drivers/releases/tag/v27-r4
  - Build scripts and patches license: GPL-3.0 (`docs/driver-licenses/StevenMXZ-GPL-3.0.txt`)
  - Upstream build scripts revision: `bd4d551b3bc41a97efe6f54c8314678f3ed32540`
  - Mesa source mirror revision: `da3f9ea9b11fc3cf1967a4893a6a78d284652d52`
  - Corresponding source archives (`Mesa-da3f9ea9b1.tar.gz` and `R4-build-bd4d551b3b.tar.gz`) are attached to the `v1.2.0` release.
- **AlexSanz0902 TurnipZ v0.5.0**:
  - Release: https://github.com/AlexSanz0902/turnip-sd865-z/releases/tag/v0.5.0
  - License: MIT, copyright 2026 Charlie Sánz (`docs/driver-licenses/TurnipZ-MIT.txt`)

## Turnip 27 experimental beta

The experimental ZIP includes the unchanged Android binary from
[DD-Turnip-Emu-v1.5.0](https://github.com/Droid-Deck/Drivers/releases/tag/DD-Turnip-v1.5.0).
The upstream NOTICE and LICENSES directory are included. DroidDeck distributes
the patched driver under GPLv3. Mesa retains its component licenses.
The beta release includes the corresponding upstream source archive
`DD-Turnip-v1.5.0-source.tar.xz`. See [the build notes](docs/TURNIP27.md).

## Mesa / Freedreno / Turnip 26.3

The generated driver ZIP includes an unmodified `libvulkan_freedreno.so` from:

- Distributor: The412Banner / Banners-Turnip
- Release: `v26.3.0-20261012-r2`
- Release page: https://github.com/The412Banner/Banners-Turnip/releases/tag/v26.3.0-20261012-r2
- Upstream archive SHA-256: `bb1b2c51e6446cf428d70255d037be169ac68108c00af33aa1ba7ece711f8336`
- Driver SHA-256: `9a991d9817e3abd3dbf5a4ee065615c0be62d34f13c1c5b0a74c86438673f1a1`
- Mesa source revision: `a0ff50acf0e1d152f54949490fa41558d2e0f7a4`
- Source: https://gitlab.freedesktop.org/mesa/mesa/-/tree/a0ff50acf0e1d152f54949490fa41558d2e0f7a4
- Upstream build repository: https://github.com/The412Banner/Banners-Turnip

Mesa contains components under several licenses. The pinned upstream license
overview and complete top-level `licenses/` text collection are reproduced in
`licenses/mesa/`. Individual source-file license identifiers and copyright
notices govern their respective components; including this collection does not
mean every Mesa component or license is present in this particular binary.
The compatibility project's BSD license does not relicense the Mesa driver.

Turnip's `src/freedreno/vulkan/tu_device.cc`, for example, retains MIT-licensed
copyrights for Red Hat (2016), Bas Nieuwenhuizen (2016), and Intel Corporation
(2015), and acknowledges its basis in the ANV driver. Additional upstream
copyright holders and notices are preserved in the pinned source tree.

## DroidDeck provenance

The driver was originally encountered in DroidDeck's bundled A6xx package.
DroidDeck itself is distributed separately under GPL-3.0; this repository does
not distribute its APK or application source. This compatibility wrapper is
separate from DroidDeck's Quest adapter. No `libquest_turnip.so` or Quest adapter
implementation is included in this package.

`SOURCE.txt` in generated packages records the direct Banners/Mesa provenance.
Android's device-specific `libc.so` is not distributed.
