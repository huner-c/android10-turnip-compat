**Untested on any device.** These unofficial ARM64 packages target Android 10.
No successful driver load, game launch or FPS improvement has been confirmed
with any of these three packages on the LG V40, LG G7 or other devices.

### Choose one ZIP to test

Download one of these files from the [release assets](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.2.0-beta.1).

| Driver | File |
| --- | --- |
| TurnipZ 0.5.0 | `TurnipZ-0.5.0-Android10-TEST.zip` |
| StevenMXZ R4 | `Turnip_v27.0.0-R4-Android10-TEST.zip` |
| StevenMXZ R4 Unified | `Turnip_v27.0.0-R4-Unified-Android10-TEST.zip` |

1. Keep your working ZIP and settings. Use a separate test container if possible.
2. Import the ZIP as a custom Android GPU driver in a loader that honors
   Adrenotools metadata and supports multiple libraries. Select it and restart
   the session. If the loader would overwrite your working driver, stop.
3. Check the active renderer and version. Compare the same game, scene,
   resolution and DXVK settings. If loading or rendering fails, reselect
   your previous driver and restart. [Earlier 26.3 package](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.0.0).

[Feedback on issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)
is welcome. Please include the ZIP name, phone, Android and emulator versions,
game, FPS comparison and any graphical issues. Omit private device identifiers.

### What changed

Each ZIP retains its upstream Vulkan binary and adds a separate C11 wrapper
and updated loader metadata. Static checks covered the original archive hashes
and all 14 required C11 exports with the LIBC_R version. This is an Android
display driver only. The wrapper does not replace the system libc.

### Credits, licenses and source

- [TurnipZ v0.5.0 by AlexSanz0902](https://github.com/AlexSanz0902/turnip-sd865-z/releases/tag/v0.5.0).
  MIT license, copyright 2026 Charlie Sánz. Upstream tuning focuses on
  Adreno 650 and 740. Performance on Adreno 630 is unknown.
- [StevenMXZ v27-r4](https://github.com/StevenMXZ/Adreno-Tools-Drivers/releases/tag/v27-r4).
  The release includes both source archives for R4 and R4 Unified.
  `Mesa-da3f9ea9b1.tar.gz` contains [Mesa source](https://github.com/chaotic-cx/mesa-mirror/tree/da3f9ea9b11fc3cf1967a4893a6a78d284652d52).
  `R4-build-bd4d551b3b.tar.gz` contains the [GPLv3 scripts and patches](https://github.com/StevenMXZ/Adreno-Tools-Drivers/tree/bd4d551b3bc41a97efe6f54c8314678f3ed32540).
  Use the tagged build workflow with that Mesa revision for the a7xx and unified variants.
- See LICENSES in each ZIP for third-party terms. The [wrapper project](https://github.com/huner-c/android10-turnip-compat/tree/v1.2.0-beta.1)
  includes the BSD-licensed wrapper source and build instructions.
  To reproduce these packages, put the three original upstream ZIPs in one
  directory and run `python tools/build_driver_pack.py INPUT_DIRECTORY`
  from the project root. Only the ZIPs listed in the table are for import.
