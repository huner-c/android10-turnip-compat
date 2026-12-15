# Android 10 Turnip Compatibility

A lightweight C11-to-pthread compatibility layer (`libdd_turnip_android10.so`)
that allows modern ARM64 Mesa Turnip Vulkan drivers built for **Android 11+ (API 30+)**
to load and run on **Android 10 (API 29)** devices via Adrenotools-compatible
loaders.

Originally created to fix a Turnip driver-load failure on an LG G7 ThinQ, this
compatibility layer is **device-agnostic** for Android 10 ARM64 / Adreno 6xx
phones and has been tested across both **LG G7** and **LG V40** hardware in
emulators and recompiled/native Android Vulkan game ports.

---

## Driver Pack (`v1.2.0`) — Which ZIP should I download?

Download the driver ZIP assets from the **[v1.2.0 Release](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.2.0)**
(do not import GitHub's automatic source-code archives). Keep a backup of your
working driver and compare `SHA256SUMS.txt` after downloading.

| Driver ZIP | Role / Focus | Tested Status & Notes |
| --- | --- | --- |
| [`Turnip_v27.0.0-R4-Unified-Android10.zip`](https://github.com/huner-c/android10-turnip-compat/releases/download/v1.2.0/Turnip_v27.0.0-R4-Unified-Android10.zip) | **Recommended — Balanced Quality & Compatibility** | StevenMXZ Turnip 27.0.0 R4 Unified. Preferred overall across Winlator and console emulators on LG V40 ([Issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)) and verified on LG G7 running a native Vulkan port of *Graveyard Keeper 2*. |
| [`TurnipZ-0.5.0-Android10.zip`](https://github.com/huner-c/android10-turnip-compat/releases/download/v1.2.0/TurnipZ-0.5.0-Android10.zip) | **Performance-Oriented** | AlexSanz0902 TurnipZ 0.5.0. Upstream tuning targets performance (primarily Adreno 650/740); community-tested on LG V40 (Adreno 630). |
| [`Turnip_v27.0.0-R4-Android10.zip`](https://github.com/huner-c/android10-turnip-compat/releases/download/v1.2.0/Turnip_v27.0.0-R4-Android10.zip) | **Standard R4** | Non-unified StevenMXZ Turnip 27.0.0 R4 build; community-tested on LG V40 as an alternative to R4 Unified. |
| [`Android10-Turnip-26.3.0-compat.zip`](https://github.com/huner-c/android10-turnip-compat/releases/download/v1.2.0/Android10-Turnip-26.3.0-compat.zip) | **Classic Baseline (Turnip 26.3.0)** | Banners Turnip 26.3.0. Original verified build on LG G7 (DroidDeck 0.7.1) and LG V40 (Winlator Ludashi, 60 FPS in 2000s titles). |

> **Experimental DD-Turnip build:** [`v1.1.0-beta.1`](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.1.0-beta.1)
> (DD-Turnip Emu 27.0.0-devel) remains untested on physical hardware; see [TURNIP27.md](docs/TURNIP27.md).

---

## Where this layer is useful today

### DroidDeck 0.8.0085 upstream fix
On older DroidDeck builds (such as 0.7.1), Turnip failed to load on Android 10
and the fallback Qualcomm system driver could not import Steam's DMA-BUF frames,
resulting in a black screen. **Newer DroidDeck builds (verified on DroidDeck 0.8.0085)**
resolved that black-screen / frame-presentation issue upstream via a different
rendering path (rendering through Android Gralloc buffers without needing this
custom display-driver package — Steam and *SteamWorld Dig 2* displayed cleanly
without any custom wrapper).

### Other emulators & recompiled / native Android Vulkan ports
Even though newer DroidDeck builds no longer need this workaround for their own
compositor, Android 10 itself still lacks the API 30 C11 thread exports in
`libc.so`. This compatibility layer remains directly useful for:

- **PC and console emulators on Android 10** that load custom Adrenotools GPU
  drivers (such as **Winlator / Winlator Ludashi** and console emulators).
- **Recompiled or native Android game ports** (such as Unity/recompiled ports)
  that support loading custom Adrenotools Vulkan drivers instead of the stock
  Qualcomm Android 10 Vulkan driver — including *Graveyard Keeper 2* (verified
  working on Vulkan instead of OpenGL ES 3) and similar ports such as
  *Blasphemous 2*.

---

## Hardware limits: 4 GB RAM phones remain on the edge

This wrapper only fixes a missing Android 10 dynamic-linker ABI (`call_once`,
`mtx_*`, `cnd_*`, `thrd_*`). **It does not add memory or turn a 4 GB RAM device
into an unrestricted PC gaming handheld.**

- On 4 GB marketed RAM phones (~3.6 GiB usable by Android), PC emulation and
  heavy native ports still operate right at the memory ceiling and can hit
  severe memory pressure, swap exhaustion, or `SIGKILL` / OOM exits.
- Stock OEM thermal throttling policies can also limit sustained clocks under
  load depending on the device firmware.

---

## Tested devices & benchmark highlights

### Verified devices

| Device | SoC / GPU | OS / RAM | Verified Scenarios |
| --- | --- | --- | --- |
| **LG G7 ThinQ (LM-G710)** | Snapdragon 845 / Adreno 630 | Android 10 (API 29), 4 GB RAM | **Author reference device:** DroidDeck 0.7.1 + Turnip 26.3.0 (Steam login, Serious Sam 2 menu); native Vulkan port of *Graveyard Keeper 2* + **Turnip 27 R4 Unified**. |
| **LG V40** | Snapdragon 845 / Adreno 630 | Android 10 (API 29) | **Community report ([Issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)):** Winlator Ludashi + Turnip 26.3.0 (60 FPS in 2000s titles like GTA III, Vice City, PES); all three v1.2.0 builds tested across Winlator and console emulators, with **R4 Unified** preferred overall. |

Other Android 10 ARM64 / Adreno 6xx phones are compatible candidates as long as
the host application uses an Adrenotools-style loader that supports multiple
shared libraries (`libraryName` in `meta.json`).

### Native Vulkan port highlight: *Graveyard Keeper 2* (LG G7, 2026-12-14)

On the LG G7, the stock Qualcomm Android 10 Vulkan driver failed in *Graveyard
Keeper 2* with `errno 35 Resource deadlock would occur`, `dequeueBuffer` errors,
and `SIGKILL`. Using **Turnip v27.0.0 R4 Unified** paired with
`libdd_turnip_android10.so` allowed the game to run via **Vulkan** instead of
falling back to OpenGL ES 3 (Unity reported `Turnip Adreno (TM) 630`, Vulkan 1.1.0;
*RuinedTemple*, *NorthRuinedTemple*, and *Prison* scenes verified in an initial
3-minute crash-free run).

Single-scene ~30-second high-settings comparison in *RuinedTemple*:

| Metric | Turnip 27 R4 Unified (Vulkan) | Qualcomm (OpenGL ES 3) |
| --- | ---: | ---: |
| Average FPS | 35.70 | 26.45 |
| Frame time P95 | 33.6 ms | 50.3 ms |
| App memory (PSS) | 2,308 MiB | 2,448 MiB |
| Graphics memory | 794 MiB | 875 MiB |
| Average GPU temp | 84.1 °C | 79.6 °C |
| Average battery temp | 38.8 °C | 38.9 °C |

*Note: In that single comparison Vulkan + Turnip was roughly 35% faster than
stock OpenGL ES 3, though both driver and API changed so it should not be
generalized to the entire game. App PSS (~2.3 GiB) remains tight on 4 GB RAM.*

See [docs/TESTING.md](docs/TESTING.md) for full test details, logs, caveats,
and the earlier DroidDeck 0.7.1 / Serious Sam 2 verification record.

---

## Download and install

1. Download one of the driver ZIPs (recommended starting point:
   **`Turnip_v27.0.0-R4-Unified-Android10.zip`**) from the
   [releases page](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.2.0).
   Keep your current working driver ZIP available as a backup.
2. Open your emulator, Adrenotools loader, or supported game port's custom GPU
   driver menu (for example, in **Winlator / Ludashi**, **console emulators**,
   or **DroidDeck → Components → GPU drivers → Mix and match**).
3. Import the ZIP and **explicitly select it** as the active Vulkan / display
   driver, then fully restart the container or application session.
4. Confirm in the game/emulator log that **Turnip** is active rather than the
   stock Qualcomm driver.
5. To roll back, stop the session, reselect your previous driver, and restart.

No root access, ROM changes, or replacement of system `libc.so` is required.
Each ZIP is an **Android Vulkan / display driver package**, not an APK or Linux
glibc ICD.

---

## How it works

Modern Turnip builds import C11 thread symbols (`call_once`, `mtx_*`, `cnd_*`,
`thrd_*`) versioned against `LIBC_R` (exported by Bionic starting in **Android 11 / API 30**):

```text
cannot locate symbol "call_once"
```

When loading fails on Android 10, apps either crash or fall back to the stock
Qualcomm Vulkan driver. This project provides a small wrapper library,
`libdd_turnip_android10.so`, that exports those 14 C11 symbols under `LIBC_R`,
forwards them to Android 10's existing LP64 `pthread` functions (following AOSP's
pre-API-30 `threads_inlines.h` behavior), and declares the **unmodified,
checksum-pinned** `libvulkan_freedreno.so` as a `DT_NEEDED` dependency.

---

## Source, builds, and verification

The repository includes the C11 compatibility source, packaging scripts, smoke
tests, and third-party license notices. To reproduce the `26.3.0` package locally
using the included tested wrapper and pinned upstream driver:

```sh
python tools/build_driver.py --download-upstream --output dist/Android10-Turnip-26.3.0-compat.zip
python tools/verify_package.py dist/Android10-Turnip-26.3.0-compat.zip --require-tested-binaries
```

To reproduce the `v1.2.0` Turnip 27 / TurnipZ driver pack, place the three
original upstream ZIPs in one folder and run:

```sh
python tools/build_driver_pack.py INPUT_DIRECTORY --output dist/v1.2.0
```

Python 3.10+ is required; no phone files or credentials are needed for
repackaging. See [docs/BUILDING.md](docs/BUILDING.md) to compile the wrapper
from source with Zig/LLD and run the Android smoke test, and
[docs/DRIVER-PACK.md](docs/DRIVER-PACK.md) for driver-pack notes. CI verifies
artifact integrity and ELF metadata on Linux; it does not run Android.

---

## Upstream and licenses

- [Bionic C11 declarations, Android 11](https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/threads.h)
- [AOSP pre-API-30 thread wrappers](https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/bits/threads_inlines.h)
- [AOSP pthread ABI types](https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/bits/pthread_types.h)
- [StevenMXZ Adreno-Tools-Drivers (`v27-r4`)](https://github.com/StevenMXZ/Adreno-Tools-Drivers/releases/tag/v27-r4)
- [AlexSanz0902 TurnipZ (`v0.5.0`)](https://github.com/AlexSanz0902/turnip-sd865-z/releases/tag/v0.5.0)
- [Pinned Banners-Turnip release (`v26.3.0-20261012-r2`)](https://github.com/The412Banner/Banners-Turnip/releases/tag/v26.3.0-20261012-r2)
- [DroidDeck](https://github.com/Droid-Deck/DroidDeck)

The compatibility implementation retains AOSP's BSD 2-Clause license. Original
project tooling and documentation use BSD 2-Clause. Upstream driver components
retain their own terms (MIT / GPL-3.0 / Mesa licenses); see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This is an unofficial
compatibility project, unaffiliated with DroidDeck, LG, Qualcomm, Mesa, or any
upstream driver distributor.
