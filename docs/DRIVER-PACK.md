# Android 10 Turnip Driver Pack (`v1.2.0`)

These unofficial ARM64 packages pair unmodified upstream Turnip drivers with the
Android 10 C11-to-pthread wrapper (`libdd_turnip_android10.so`) so loaders that
support Adrenotools metadata and multiple libraries can run them on **Android 10 (API 29)**.

## Choose a driver

Download from the **[v1.2.0 release assets](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.2.0)**.
Verify checksums against `SHA256SUMS.txt` and keep a backup of your working driver.

| Driver | File | Best for | Status |
| --- | --- | --- | --- |
| **StevenMXZ R4 Unified** | `Turnip_v27.0.0-R4-Unified-Android10.zip` | **Recommended — Quality, Compatibility & Balanced Performance** | Preferred across Winlator and console emulators on LG V40 ([Issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)); verified on LG G7 in a native Vulkan port of *Graveyard Keeper 2*. |
| **TurnipZ 0.5.0** | `TurnipZ-0.5.0-Android10.zip` | **Performance-Oriented** | Upstream tuning targets performance (focused on Adreno 650/740); community-tested on LG V40 (Adreno 630). |
| **StevenMXZ R4** | `Turnip_v27.0.0-R4-Android10.zip` | **Standard R4** | Non-unified StevenMXZ R4 build; community-tested on LG V40. |
| **Banners Turnip 26.3.0** | `Android10-Turnip-26.3.0-compat.zip` | **Classic Baseline** | Original Turnip 26.3.0 build verified on LG G7 (DroidDeck 0.7.1) and LG V40 (Winlator Ludashi). |

## Installation and rollback

1. Keep your working ZIP and settings. Use a separate test container if possible.
2. Import the ZIP as a custom Android GPU driver in an emulator, Adrenotools
   loader, or supported native port that honors `meta.json` (`libraryName`) and
   allows loading multiple shared libraries.
3. Select the imported driver and fully restart the session/container. If your
   loader would overwrite your working driver instead of keeping multiple entries,
   stop and back up first.
4. Check the active renderer and driver version in logs. Compare the same game,
   scene, resolution, and DXVK/graphics settings.
5. On 4 GB RAM devices (~3.6 GiB usable), memory headroom remains tight; this
   wrapper does not reduce memory usage or prevent out-of-memory kills.
6. If loading or rendering fails, reselect your previous driver and restart.

## Tested scope

- **LG V40 (Android 10, Snapdragon 845 / Adreno 630):** All three Turnip 27 / TurnipZ
  builds were tested by the community in Winlator and console emulators; **R4 Unified**
  was reported as the best overall choice ([Issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)).
- **LG G7 ThinQ (Android 10, Snapdragon 845 / Adreno 630, 4 GB RAM):** **R4 Unified**
  was verified in a native Vulkan port of *Graveyard Keeper 2* (replacing OpenGL ES 3
  and avoiding stock Qualcomm Vulkan deadlocks). See [TESTING.md](TESTING.md) for metrics.

## What changed in each ZIP

Each ZIP retains its unmodified upstream `libvulkan_freedreno.so` binary and adds
the separate C11 wrapper (`libdd_turnip_android10.so`) plus updated loader
metadata (`minApi: 29`, `libraryName: libdd_turnip_android10.so`). Static checks
verify the original archive SHA-256 hashes and all 14 required C11 exports with
the `LIBC_R` version. This is an Android GPU/display driver only; the wrapper
does not modify or replace the system `libc.so`.

## Credits, licenses, and source

- [TurnipZ v0.5.0 by AlexSanz0902](https://github.com/AlexSanz0902/turnip-sd865-z/releases/tag/v0.5.0).
  MIT license, copyright 2026 Charlie Sánz. Upstream tuning focuses on
  Adreno 650 and 740.
- [StevenMXZ v27-r4](https://github.com/StevenMXZ/Adreno-Tools-Drivers/releases/tag/v27-r4).
  The release includes both source archives for R4 and R4 Unified:
  - `Mesa-da3f9ea9b1.tar.gz` contains [Mesa source](https://github.com/chaotic-cx/mesa-mirror/tree/da3f9ea9b11fc3cf1967a4893a6a78d284652d52).
  - `R4-build-bd4d551b3b.tar.gz` contains the [GPLv3 scripts and patches](https://github.com/StevenMXZ/Adreno-Tools-Drivers/tree/bd4d551b3bc41a97efe6f54c8314678f3ed32540).
  Use the tagged build workflow with that Mesa revision for the `a7xx` and `unified` variants.
- [Banners-Turnip v26.3.0-20261012-r2](https://github.com/The412Banner/Banners-Turnip/releases/tag/v26.3.0-20261012-r2)
  for `Android10-Turnip-26.3.0-compat.zip`.
- See `LICENSES/` in each ZIP for third-party terms. The
  [wrapper project](https://github.com/huner-c/android10-turnip-compat)
  includes the BSD-licensed wrapper source and build instructions. To reproduce
  the three v1.2.0 pack ZIPs, place the three original upstream ZIPs in one
  directory and run `python tools/build_driver_pack.py INPUT_DIRECTORY` from the
  repository root. Only the `.zip` assets (not `.tar.gz` source archives) are for import.
