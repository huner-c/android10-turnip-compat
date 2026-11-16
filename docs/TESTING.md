# Device test report

Test date: 2026-11-15. One physical LG G7 LM-G710 was tested.

## Environment

- Snapdragon 845 / Adreno 630; Android 10 / API 29; kernel 4.9.193-perf.
- 4 GB nominal RAM; approximately 3.6 GiB available to the OS.
- DroidDeck 0.7.1, installed build `d8b3c66b9579c33050462647b054801f7be7a970`.
- Ubuntu runtime `ubuntu-r1-rc5`.
- The separately inspected DroidDeck 0.7.1 source archive is not asserted to be
  an exact match for the installed build's commit.

## Before the compatibility layer

Driver-loading probes reported a missing `call_once` symbol. The same failure
was reproduced with bundled Turnip 25.1.0. The original compositor log contained
these exact lines, with timestamps omitted:

```text
present: driver MISSING VK_EXT_external_memory_dma_buf (dmabuf import will fail)
present: driver MISSING VK_EXT_image_drm_format_modifier (dmabuf import will fail)
display driver loaded: Adreno (TM) 630: Qualcomm Technologies Inc. Adreno Vulkan Driver Driver Build: 70c9a83, I637d6e1561, 1585914623
```

Subsequent frame-import errors and the visible black Steam screen were
consistent with this fallback driver lacking the required DMA-BUF path.

## After the compatibility layer

The native self-test passed on Android 10. It covered once-only initialization,
plain and recursive mutexes, invalid mutex flags, condition timeout and
signal/broadcast calls, thread creation/join including a negative return value,
thread identity, sleep, and yield. The test is a small smoke test, not a complete
C11 conformance or concurrency stress suite; worker timing does not guarantee
that its condition wait blocks on every run.

Recorded probe results, with device-specific paths omitted:

```text
DROIDDECK_C11_SELFTEST_OK
LOAD_OK .../libdd_c11_test.so
LOAD_OK .../libdd_turnip_android10.so
```

The wrapper also loaded in a fresh probe without first loading the self-test
library. The real DroidDeck compositor subsequently reported:

```text
display driver loaded: Turnip Adreno (TM) 630: turnip Mesa driver Mesa 26.3.0-devel (git-a0ff50acf0) (driver id 18, Vulkan 1.3.363)
```

The verified Steam session reached its ready state, showed the Steam login
screen, and had none of the earlier DMA-BUF import errors or system-driver
fallback messages in its compositor log. The owner subsequently signed in.

Initial display settings were 1560 x 720, HDR/scaling effects off, the custom
Android display driver selected manually, default Linux runtime driver, and
DXVK 2.7.1-linux. Later game experiments used lower compositor resolutions too;
these are test conditions, not a universal recommended configuration.

## Game checks and memory limits

Serious Sam 2 (Steam app 204340) reached its intro and main menu. The owner
confirmed that the game/menu was visible on the physical phone and that Single
Player menus opened. No level gameplay or in-game FPS result was established
before the test was stopped. Some remote screenshots were black while the owner
could see the game; those captures cannot independently establish a rendering
failure or success.

How to Fish was also attempted. Playable gameplay was not established. During
testing, memory samples approached 3.6 GiB in use, with about 1.8 GiB of zRAM
swap full and available RAM sometimes below 100 MiB. Steam was observed exiting
with SIGKILL/137 during the earlier trial, consistent with the measured severe
memory pressure; an Android low-memory-killer attribution was not independently
established for every exit.

The owner chose to remove DroidDeck after these trials. This report establishes
a driver-load/display fix and menu visibility, not a claim that the full gaming
setup became practical on this 4 GB device.

## Published artifact

The original locally tested archive had SHA-256:

```text
b9cc3acd5de99c030819fe9b28b9b9865cd97d506b34424f1dd32ba2fb876fe5
```

The public archive has refreshed documentation, provenance, and license notices,
so its ZIP checksum differs. Its two runtime binaries are unchanged:

| File | SHA-256 |
| --- | --- |
| `libvulkan_freedreno.so` | `9a991d9817e3abd3dbf5a4ee065615c0be62d34f13c1c5b0a74c86438673f1a1` |
| `libdd_turnip_android10.so` | `acf40270b9cee37838f9fc2bf39fc4d44bdab3fabb41f0836b4c3ccf01a544e4` |

The C implementation is also unchanged from the phone-tested source. The public
archive was checked offline and its runtime binaries were compared by checksum;
the refreshed archive was not reinstalled after DroidDeck had been removed.
Full private logs, account information, and phone storage inventories are not
part of this repository.
