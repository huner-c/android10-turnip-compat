# Device test report

This document records hardware checks performed on physical **Android 10 (API 29)**
ARM64 devices. Only directly observed results are listed; private device paths,
account identifiers, game binaries, and signing keys are omitted.

## Tested devices overview

| Device | SoC / GPU | OS / RAM | Source |
| --- | --- | --- | --- |
| **LG G7 ThinQ (LM-G710)** | Snapdragon 845 / Adreno 630 | Android 10 (API 29), kernel `4.9.193-perf`, 4 GB RAM (~3.6 GiB usable) | Author hardware tests |
| **LG V40** | Snapdragon 845 / Adreno 630 | Android 10 (API 29) | Community report ([Issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)) |

---

## 2026-12-14 — Native Vulkan port (*Graveyard Keeper 2*, Turnip v27.0.0 R4 Unified on LG G7)

Recompiled / native Android ports (for example, Unity ports such as *Graveyard
Keeper 2* or *Blasphemous 2*) that support custom Adrenotools Vulkan drivers can
use this compatibility wrapper on Android 10 when the stock Qualcomm Vulkan
driver deadlocks or fails to render.

### Baseline issue with stock Qualcomm Vulkan

On the LG G7, running the native ARM64 port of *Graveyard Keeper 2* (`1.013.4-rc85`)
with the stock Qualcomm Android 10 Vulkan driver opened the Vulkan path and then
failed in two separate trials with GPU command errors (`errno 35 Resource deadlock would occur`),
`dequeueBuffer` errors, and `SIGKILL`. Even on low settings, available swap
dropped to zero (driver defect, memory pressure, or an interaction of both).

### With Turnip v27.0.0 R4 Unified + Android 10 C11 wrapper

Using an Adrenotools loader inside the port to load **StevenMXZ Turnip 27 R4 Unified**
paired with `libdd_turnip_android10.so` (without modifying the phone's system drivers):

- Unity reported **`Turnip Adreno (TM) 630`**, **Vulkan 1.1.0**, driver `26.99.99`,
  confirming Turnip loaded instead of falling back to the system Qualcomm driver.
- Rendering succeeded across *RuinedTemple*, *NorthRuinedTemple*, and *Prison*.
- An initial 3-minute session completed without crashes (minor `ProBuilderDefault`
  shader warnings appeared for `Obstacle` and `Sector_1`; long-term multi-hour
  stability was not measured).

### Single-scene comparison: Turnip Vulkan vs Qualcomm OpenGL ES 3

Measured in *RuinedTemple* at high graphics settings over ~30-second windows on
the LG G7 (SurfaceFlinger presentation timestamps deduplicated on the game's
SurfaceView layer):

| Metric | Turnip 27 R4 Unified (Vulkan) | Qualcomm (OpenGL ES 3) |
| --- | ---: | ---: |
| Average FPS | 35.70 | 26.45 |
| Frame time P95 | 33.6 ms | 50.3 ms |
| App PSS memory | 2,308 MiB | 2,448 MiB |
| Graphics memory | 794 MiB | 875 MiB |
| Average GPU temperature | 84.1 °C | 79.6 °C |
| Average battery temperature | 38.8 °C | 38.9 °C |

**Caveats and limits:**
- In this single-scene comparison, Turnip Vulkan was roughly 35% faster than
  stock OpenGL ES 3, with noticeably lower P95 frame time and slightly lower PSS.
  Because both the graphics API and driver changed, this ratio should not be
  generalized to the entire game.
- **4 GB RAM constraint:** App PSS (~2.3–2.4 GiB) still leaves very little
  headroom on a 4 GB RAM device (~3.6 GiB OS-visible).
- **Thermal behavior on LG G7:** Under sustained load with battery temperature
  above 38 °C, big-core time-weighted frequency was observed around 1.84 GHz as
  Android cooling states adjusted (not locked to 1.3 GHz in that measurement).
  Thermal controls were left stock.
- **Applicability:** This result demonstrates that the C11 wrapper enables
  Turnip 27 R4 Unified in a native Adrenotools-enabled Android Vulkan port; it
  does not guarantee every emulator or recompiled port will behave identically.

---

## 2026-12-14 — Community results on LG V40 (Winlator & console emulators)

Reported by `@Premium97` in [Issue #1](https://github.com/huner-c/android10-turnip-compat/issues/1)
on an **LG V40 (Android 10, Snapdragon 845 / Adreno 630)**:

- **Turnip 26.3.0 (`v1.0.0`) on Winlator Ludashi:** 2000s-era PC titles such as
  *GTA III*, *GTA: Vice City*, and *PES* ran at **60 FPS**; heavier PS3-era titles
  ran at lower FPS.
- **`v1.2.0` driver pack (`TurnipZ 0.5.0`, `StevenMXZ R4`, `StevenMXZ R4 Unified`):**
  All three Android 10 packages were tested across Winlator and console
  emulators. **`Turnip_v27.0.0-R4-Unified`** was reported as the best overall
  option across both Winlator and console emulators.
- The tester also noted aggressive OEM thermal throttling on LG firmware once
  battery temperatures reach ~37–38 °C.

---

## 2026-12 — DroidDeck 0.8.0085 upstream fix

On the same LG G7, **DroidDeck 0.8.0085** displayed Steam and ran *SteamWorld
Dig 2* without requiring this custom Android display-driver package. Logs showed
rendering into Android Gralloc buffers before DroidDeck's compositor presented
to the screen (the exact upstream commit that changed this was not audited).

Accordingly, DroidDeck 0.8.0085+ no longer relies on this compatibility layer
for its black-screen fix, whereas emulators (Winlator, console emulators) and
native Android ports using Adrenotools on Android 10 still benefit from it.

---

## 2026-11-15 — Initial Android 10 C11 wrapper verification (Turnip 26.3.0, DroidDeck 0.7.1)

First verification on the physical **LG G7 LM-G710** (Android 10 / API 29,
kernel `4.9.193-perf`, DroidDeck 0.7.1 build `d8b3c66b9579c33050462647b054801f7be7a970`,
Ubuntu runtime `ubuntu-r1-rc5`).

### Before the compatibility layer

Driver-loading probes reported a missing `call_once` symbol (also reproduced
with bundled Turnip 25.1.0). The compositor log fell back to the Qualcomm driver:

```text
present: driver MISSING VK_EXT_external_memory_dma_buf (dmabuf import will fail)
present: driver MISSING VK_EXT_image_drm_format_modifier (dmabuf import will fail)
display driver loaded: Adreno (TM) 630: Qualcomm Technologies Inc. Adreno Vulkan Driver Driver Build: 70c9a83, I637d6e1561, 1585914623
```

### After the compatibility layer

The native smoke test passed on Android 10 (covering `call_once`, plain and
recursive mutexes, invalid mutex flags, condition timeout/signal/broadcast,
thread creation/join with negative return value, thread identity, sleep, and
yield):

```text
DROIDDECK_C11_SELFTEST_OK
LOAD_OK .../libdd_c11_test.so
LOAD_OK .../libdd_turnip_android10.so
```

A separate fresh process without the test library also loaded
`libdd_turnip_android10.so`, and the DroidDeck 0.7.1 compositor reported:

```text
display driver loaded: Turnip Adreno (TM) 630: turnip Mesa driver Mesa 26.3.0-devel (git-a0ff50acf0) (driver id 18, Vulkan 1.3.363)
```

Steam reached its login screen with no DMA-BUF import errors, and *Serious Sam 2*
(Steam app `204340`) reached its intro, main menu, and Single Player menus.
*How to Fish* was attempted without establishing playable gameplay; memory usage
approached 3.6 GiB with ~1.8 GiB zRAM swap full and <100 MiB available RAM,
confirming severe 4 GB RAM pressure.

### Verified baseline runtime binaries (`v1.0.0` / `Android10-Turnip-26.3.0-compat.zip`)

| File | SHA-256 |
| --- | --- |
| `libvulkan_freedreno.so` (Turnip 26.3.0) | `9a991d9817e3abd3dbf5a4ee065615c0be62d34f13c1c5b0a74c86438673f1a1` |
| `libdd_turnip_android10.so` (C11 wrapper) | `acf40270b9cee37838f9fc2bf39fc4d44bdab3fabb41f0836b4c3ccf01a544e4` |

The prebuilt wrapper `libdd_turnip_android10.so` (`acf40270b9cee37838f9fc2bf39fc4d44bdab3fabb41f0836b4c3ccf01a544e4`)
is shared unchanged across `Android10-Turnip-26.3.0-compat.zip` and all
`v1.2.0` Turnip 27 / TurnipZ driver pack ZIPs.
