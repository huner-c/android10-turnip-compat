# Android 10 Turnip Compatibility

> **[Experimental driver pack v1.2.0-beta.1](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.2.0-beta.1)**
> TurnipZ 0.5.0, StevenMXZ R4 and R4 Unified for Android 10. All three packages
> are untested on hardware. [Download and test instructions](docs/DRIVER-PACK.md).

> **[Turnip 27 experimental beta](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.1.0-beta.1) — untested on any device.**
> No Android 10 load test, Winlator or DroidDeck run, or FPS comparison has
> been performed with this package. Keep your working driver available.
> See [testing and rollback instructions](docs/TURNIP27.md).
> All device results and installation steps below refer to **Turnip 26.3**.

A small C11-to-pthread compatibility layer that fixed an Android Turnip driver
load failure on an **LG G7 running Android 10, Snapdragon 845 / Adreno 630**.

On the tested phone, DroidDeck's black Steam screen became visible after using
this driver package. Serious Sam 2 later reached its main menu and Single Player
menus. **Level gameplay and playable frame rates were not verified.** The phone
still experienced severe memory pressure with 4 GB RAM.

This is a fix for a specific Android driver ABI mismatch. It does not add RAM
or establish support for every Snapdragon 845 phone or PC game.

## Download and install

1. Download **[LG-G7-Android10-Turnip-26.3.0-compat.zip](https://github.com/huner-c/android10-turnip-compat/releases/download/v1.0.0/LG-G7-Android10-Turnip-26.3.0-compat.zip)**
   from the [releases page](https://github.com/huner-c/android10-turnip-compat/releases).
   Download the driver ZIP asset, rather than GitHub's automatic source archive.
   A `SHA256SUMS.txt` file is provided beside it.
2. In DroidDeck, open **Components → GPU drivers → Mix and match**.
   Open the **Android/display driver** selection and import the ZIP. Labels may
   vary between builds.
3. Explicitly select **LG G7 Android 10 Turnip 26.3.0 compat** as the display
   driver. Importing the file alone does not activate it.
4. Keep the Linux runtime driver at its default. Fully stop the running session,
   close DroidDeck, and launch it again.
5. Keep the display driver selection in manual/Mix and match mode. Switching it
   back to Auto can replace the compatibility driver.

No root access, APK modification, ROM changes, or replacement of system `libc.so`
was used. This ZIP is an **Android display driver**, not an APK or Linux Vulkan ICD.

To undo the change, stop the session, select your previous display driver in the
same menu, and restart DroidDeck. You can then remove the imported package.

## What caused the black screen?

The observed failure was:

```text
cannot locate symbol "call_once"
```

The Turnip library imported C11 thread functions such as `call_once`, `mtx_*`,
`cnd_*`, and `thrd_*`. Bionic exports these functions from **Android 11 / API 30**.
Android 10 can perform the equivalent operations through pthreads, but its libc
does not export the symbols this driver expects.

When the driver failed to load, DroidDeck fell back to the phone's Qualcomm
system Vulkan driver. On this phone, that driver lacked
`VK_EXT_external_memory_dma_buf` and `VK_EXT_image_drm_format_modifier`.
The compositor could not import Steam's frames, even while a frame counter ran.

The failure chain was therefore **missing Android 10 libc exports → Turnip load
failure → system-driver fallback → failed frame imports**. Adreno 630 hardware
alone was not the demonstrated cause of this black screen.

The shim exports the required subset of C11 functions with the `LIBC_R` symbol
version and forwards their work to Android's pthread functions. A small wrapper,
`libdd_turnip_android10.so`, loads the **unchanged, checksum-pinned** Turnip
library as a dependency. The implementation follows AOSP's pre-API-30 inline
wrappers and Android's LP64 pthread ABI.

## Tested scope

| Item | Result |
| --- | --- |
| Device | LG G7 LM-G710; Snapdragon 845; Adreno 630 |
| OS | Android 10 / API 29; kernel 4.9.193-perf |
| Memory | 4 GB marketed RAM; about 3.6 GiB usable |
| Application | DroidDeck 0.7.1, installed build `d8b3c66`; runtime `ubuntu-r1-rc5` |
| Android driver | Banners Turnip 26.3.0-devel, Mesa commit `a0ff50acf0` |
| C11 self-test and independent driver load | Passed on the phone |
| Real DroidDeck compositor | Turnip loaded; earlier DMA-BUF errors absent in the verified Steam session |
| Steam | Login screen visible; user subsequently signed in |
| Serious Sam 2 | Intro/main menu visible; Single Player menus responded |
| Serious Sam 2 level gameplay / game FPS | **Not verified** |
| How to Fish | Attempted; playable gameplay was not established |
| Other phones / Android versions / drivers | **Not tested** |

Testing took place on 2026-11-15. The owner later removed DroidDeck because the
overall memory pressure made the setup impractical for them. The test does not
prove that every game fails on every 4 GB device, or that this fix makes such
devices practical gaming machines.

The release preserves the two runtime binaries used in the successful driver
test. Documentation and license packaging were refreshed for publication; the
published ZIP itself was not reinstalled on the phone after the app was removed.
See [the test report](docs/TESTING.md) for evidence and limits.

## Other compatibility issues

- Other LG G7 variants and Android 10 / Adreno 6xx phones are candidates for
  testing, **not confirmed supported devices**. Record the exact model, OS,
  driver selection, and error before reporting a result.
- Android 11 and newer normally provide the C11 exports involved here. A black
  screen there may have a different cause.
- DXVK is separate from this Android display-driver load failure. DroidDeck's
  [Adreno 6xx support change](https://github.com/Droid-Deck/DroidDeck/pull/320)
  discusses DXVK 3's `storageBuffer8BitAccess` requirement and a DXVK 2.7.1
  fallback. DXVK 2.7.1-linux was selected during this phone's testing.
- Menu/compositor FPS counters do not establish actual game performance.

## Source, builds, and verification

The release includes the compatibility source, build tools, tests, provenance,
and license notices. To generate the importable ZIP using the included tested
wrapper and the pinned upstream driver:

```sh
python tools/build_driver.py --download-upstream --output dist/LG-G7-Android10-Turnip-26.3.0-compat.zip
python tools/verify_package.py dist/LG-G7-Android10-Turnip-26.3.0-compat.zip
```

Only the pinned upstream release is downloaded; no phone files or credentials
are needed for this packaging command. Python 3.10 or newer is required.

See [BUILDING.md](docs/BUILDING.md) to compile the wrapper from source and run the
Android self-test. The phone's libc is a **local linker reference only** and is
never included in the package. CI checks artifact integrity and ELF metadata;
it does not run Android or test a game.

## Upstream and licenses

- [Bionic C11 declarations, Android 11](https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/threads.h)
- [AOSP pre-API-30 thread wrappers](https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/bits/threads_inlines.h)
- [AOSP pthread ABI types](https://android.googlesource.com/platform/bionic/+/android-11.0.0_r1/libc/include/bits/pthread_types.h)
- [Pinned Banners-Turnip release](https://github.com/The412Banner/Banners-Turnip/releases/tag/v26.3.0-20261012-r2)
- [Pinned Mesa source](https://gitlab.freedesktop.org/mesa/mesa/-/tree/a0ff50acf0e1d152f54949490fa41558d2e0f7a4)
- [DroidDeck](https://github.com/Droid-Deck/DroidDeck)

The compatibility implementation retains AOSP's BSD 2-Clause license. Original
project tooling and documentation use BSD 2-Clause. Upstream driver components
retain their own terms; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
This is an unofficial compatibility experiment, unaffiliated with DroidDeck,
LG, Qualcomm, Mesa, or the upstream driver distributor.
